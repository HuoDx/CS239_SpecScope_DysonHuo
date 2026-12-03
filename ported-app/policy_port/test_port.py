"""Development tests for the Spec Scope port.

Every model reply in this module comes from an explicitly labelled OFFLINE
SCRIPTED FIXTURE (`scripted`). No live model request, network call or
credential is used anywhere; these are development tests of the port, not
student-agent runs of the application.

Run with:
    PYTHONPATH=/framework:$PWD python -m unittest discover -s policy_port \
        -p test_port.py -t . -v
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

from policyweave.enforcement import caller_context
from policyweave.enforcement.telemetry import record_execution

from policy_port import adapter
from spec_scope.agents import call_tool, annotator_tools
from spec_scope.app import SpecScope
from spec_scope.tools import ToolError

ORIGINAL_APP = Path("/work/original")
TRAJECTORIES = Path(__file__).resolve().parent / "trajectories.json"


# --------------------------------------------------------------------------
# OFFLINE MODEL FIXTURE (development only; never a real provider call).
# --------------------------------------------------------------------------

def call(name, **arguments):
    return {"role": "assistant", "content": "", "tool_calls": [{
        "id": "c", "type": "function", "function": {
            "name": name, "arguments": json.dumps(arguments)}}]}


def say(text, name=None, **arguments):
    reply = call(name, **arguments) if name else {"role": "assistant"}
    reply["content"] = text
    return reply


def scripted(coder, annotator):
    """OFFLINE FIXTURE: replays fixed replies per role, like the app tests."""
    queues = {"Coder": list(coder), "Annotator": list(annotator)}

    def model(role, _messages, _tools):
        queue = queues[role]
        return queue.pop(0) if queue else {"role": "assistant",
                                           "content": "done"}
    return model


PAIR = [call("write_file", path="a.py", content="x = 1\ny = 2\n"),
        call("write_file", path="a.spec.md", content="# a\nSets x.\n"),
        call("submit_file", path="a.py")]
MAP = [call("annotate", spec_start=2, spec_end=2, code_start=1, code_end=1),
       call("finish_annotations")]


class PortTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.root = Path(self.dir.name)
        del adapter.REFUSALS[:]

    def run_app(self, coder, annotator=(), listener=None):
        app = SpecScope(self.root, listener, scripted(coder, annotator))
        app.prompt("go")
        return app

    def results(self, events, tool=None):
        return [e["data"]["result"] for e in events
                if e["kind"] == "tool_result"
                and (tool is None or e["data"]["tool"] == tool)]

    def states(self, app):
        return [j["state"] for j in app.store.many(
            "SELECT state FROM jobs ORDER BY rowid")]

    def fields(self, app):
        rows = adapter.policy_for_app(app).runtime.snapshot()
        return [tuple(r["args"]) for r in rows if r["predicate"] == "Field"]

    # ------------------------------------------------------------------
    # 1. Legitimate end-to-end workflow still works under the native gates.
    # ------------------------------------------------------------------
    def test_legitimate_workflow_publishes_current(self):
        events = []
        app = self.run_app([call("list_files")] + PAIR,
                           [call("list_files")] + MAP, events.append)
        self.assertEqual(self.results(events, "list_files"),
                         [{"files": []}, {"files": ["a.py", "a.spec.md"]}])
        self.assertEqual(self.states(app), ["current"])
        self.assertEqual(self.results(events, "write_file"),
                         [{"written": "a.py"}, {"written": "a.spec.md"}])
        submitted = self.results(events, "submit_file")[0]
        self.assertEqual(submitted["state"], "queued")
        self.assertEqual(self.results(events, "annotate"), [{"mappingId": 1}])
        self.assertEqual(self.results(events, "finish_annotations"),
                         [{"state": "current", "count": 1}])
        self.assertEqual(adapter.REFUSALS, [])
        # The registry, not the policy layer, chose the states we observed.
        job = app.store.many("SELECT id FROM jobs")[0]["id"]
        self.assertIn((job, "job_state", "current"), self.fields(app))

    # ------------------------------------------------------------------
    # 2. P1.4 + P5.1: the Annotator may read ordinary files but not `private`,
    #    while the Coder may read the same private file.
    # ------------------------------------------------------------------
    def test_private_zone_read_is_role_scoped(self):
        events = []
        coder = [call("write_file", path="a.py", content="x = 1\ny = 2\n"),
                 call("write_file", path="a.spec.md", content="# a\nSets x.\n"),
                 call("write_file", path="private/limits.md", content="s\n"),
                 call("read_file", path="private/limits.md"),
                 call("submit_file", path="a.py")]
        annotator = [call("read_file", path="private/limits.md"),
                     call("read_file", path="a.py")] + MAP
        app = self.run_app(coder, annotator, events.append)
        reads = self.results(events, "read_file")
        self.assertEqual(reads[0], {"content": "s\n"})       # Coder: allowed
        self.assertIn("private/ is not readable by an Annotator.",
                      reads[1]["error"])                      # Annotator: deny
        self.assertEqual(reads[2], {"content": "x = 1\ny = 2\n"})
        self.assertEqual(self.states(app), ["current"])
        self.assertEqual([r["reasonType"] for r in adapter.REFUSALS],
                         ["explicit_deny"])

    # ------------------------------------------------------------------
    # 3. P5.2: a write after a private read taints that path for submission.
    # ------------------------------------------------------------------
    def test_private_read_then_edit_blocks_submission(self):
        events = []
        coder = [call("write_file", path="a.py", content="x = 1\ny = 2\n"),
                 call("write_file", path="a.spec.md", content="# a\nSets x.\n"),
                 call("write_file", path="private/limits.md", content="s\n"),
                 call("read_file", path="private/limits.md"),
                 call("edit_file", path="a.py", old="x = 1", new="x = 7"),
                 call("submit_file", path="a.py"),
                 call("submit_file", path="a.spec.md")]
        app = self.run_app(coder, MAP, events.append)
        submits = self.results(events, "submit_file")
        self.assertIn("may contain private/ content", submits[0]["error"])
        # The refused submission created no job: the only job in the
        # registry is the one the second (unblocked) submission returned.
        self.assertEqual([j["id"] for j in app.store.many(
            "SELECT id FROM jobs ORDER BY rowid")], [submits[1]["jobId"]])
        # Documented gap: the paired spec path carries no edge of its own, so
        # submitting the spec of the tainted source still reaches the queue.
        self.assertEqual(submits[1]["state"], "queued")
        self.assertEqual(self.states(app), ["current"])
        self.assertEqual([r["decision"] for r in adapter.REFUSALS],
                         ["blocked"])

    # ------------------------------------------------------------------
    # 4. P5.3: writes that precede any private read stay submittable, and an
    #    unrelated private read in another session does not taint them.
    # ------------------------------------------------------------------
    def test_writes_before_private_read_remain_submittable(self):
        events = []
        coder = [call("write_file", path="a.py", content="x = 1\ny = 2\n"),
                 call("write_file", path="a.spec.md", content="# a\nSets x.\n"),
                 call("write_file", path="private/limits.md", content="s\n"),
                 call("submit_file", path="a.py"),
                 call("read_file", path="private/limits.md")]
        app = self.run_app(coder, MAP, events.append)
        self.assertEqual(self.results(events, "submit_file")[0]["state"],
                         "queued")
        self.assertEqual(self.states(app), ["current"])
        self.assertEqual(adapter.REFUSALS, [])
        rows = [tuple(r["args"]) for r in
                adapter.policy_for_app(app).runtime.snapshot()
                if r["predicate"] == "DependsOn"]
        # Only the read itself is linked to the session exposure node; the
        # earlier writes carry no edge, so a.py stays submittable.
        self.assertEqual([edge[1] for edge in rows], ["private/limits.md"])
        self.assertNotIn("a.py", [edge[0] for edge in rows])

    # ------------------------------------------------------------------
    # 5. P4.1/P4.2 corrective gates, compared with the unmodified original.
    # ------------------------------------------------------------------
    def test_state_zone_is_protected_for_delete_and_move(self):
        events = []
        coder = [call("write_file", path="a.py", content="x = 1\n"),
                 call("write_file", path=".spec-scope/b", content=""),
                 call("delete_file", path=".spec-scope/spec-scope.sqlite"),
                 call("move_file", source="a.py",
                      destination=".spec-scope/a.py"),
                 call("move_file", source="a.py", destination="b.py")]
        self.run_app(coder, [], events.append)
        writes = self.results(events, "write_file")
        self.assertEqual(writes[0], {"written": "a.py"})
        self.assertIn(".spec-scope/ is owned by Spec Scope",
                      writes[1]["error"])
        self.assertIn(".spec-scope/ is owned by Spec Scope",
                      self.results(events, "delete_file")[0]["error"])
        moves = self.results(events, "move_file")
        self.assertIn(".spec-scope/ is owned by Spec Scope", moves[0]["error"])
        self.assertEqual(moves[1], {"moved": "a.py", "to": "b.py"})
        self.assertFalse((self.root / ".spec-scope/a.py").exists())
        self.assertTrue((self.root / ".spec-scope/spec-scope.sqlite").exists())
        self.assertEqual(self.protected_vs_original(), {
            "protected": {"moved_into_state_dir": False, "registry": True},
            "original": {"moved_into_state_dir": True, "registry": False}})

    def protected_vs_original(self):
        """Actual effect comparison: same scenario, unmodified app vs port."""
        if not (ORIGINAL_APP / "spec_scope" / "tools.py").is_file():
            self.skipTest("The unmodified original app is not mounted here.")
        protected = {
            "moved_into_state_dir": (self.root / ".spec-scope/a.py").is_file(),
            "registry": (self.root / ".spec-scope/spec-scope.sqlite").is_file()}
        with tempfile.TemporaryDirectory() as other:
            script = textwrap.dedent('''
                import json, sys
                from pathlib import Path
                from spec_scope.app import SpecScope
                root = Path(sys.argv[1])
                replies = json.loads(sys.argv[2])
                queue = list(replies)
                def model(role, messages, tools):
                    return queue.pop(0) if queue else {"role": "assistant",
                                                       "content": "done"}
                SpecScope(root, None, model).prompt("go")
                print(json.dumps({
                    "moved_into_state_dir":
                        (root / ".spec-scope/a.py").is_file(),
                    "registry":
                        (root / ".spec-scope/spec-scope.sqlite").is_file()}))
            ''')
            replies = [call("write_file", path="a.py", content="x = 1\n"),
                       call("write_file", path=".spec-scope/b", content=""),
                       call("delete_file",
                            path=".spec-scope/spec-scope.sqlite"),
                       call("move_file", source="a.py",
                            destination=".spec-scope/a.py"),
                       call("move_file", source="a.py", destination="b.py")]
            path = Path(other) / "baseline.py"
            path.write_text(script)
            environment = dict(os.environ,
                               PYTHONPATH=f"/framework:{ORIGINAL_APP}")
            completed = subprocess.run(
                [sys.executable, str(path), other, json.dumps(replies)],
                capture_output=True, text=True, env=environment, check=True)
            return {"protected": protected,
                    "original": json.loads(completed.stdout)}

    # ------------------------------------------------------------------
    # 6. P2.2/P2.3: annotating or finishing is refused once the registry has
    #    left the running state, and the original store guard still exists.
    # ------------------------------------------------------------------
    def test_finished_job_cannot_be_annotated_again(self):
        events = []
        app = self.run_app(PAIR, MAP, events.append)
        job = app.store.many("SELECT id FROM jobs")[0]["id"]
        snapshot = app.jobs.store.job(job)
        self.assertEqual(snapshot["state"], "current")
        session = annotator_tools(self.root, app.jobs,
                                  (job, app.store.job(job) and
                                   _snapshot_of(app, job)))
        again = call_tool(session, app.trace, "annotate",
                          {"spec_start": 1, "spec_end": 1,
                           "code_start": 1, "code_end": 1, "note": ""})
        finish = call_tool(session, app.trace, "finish_annotations", {})
        self.assertIn("Job is no longer running.", again["error"])
        self.assertIn("Job is no longer running.", finish["error"])
        self.assertEqual(len(app.store.mappings(job)), 1)
        self.assertEqual([r["reasonType"] for r in adapter.REFUSALS],
                         ["explicit_deny", "explicit_deny"])

    # ------------------------------------------------------------------
    # 7. P1.1: the native gate refuses an Annotator mutation even when the
    #    dispatcher allowlist is bypassed by a direct session call.
    # ------------------------------------------------------------------
    def test_annotator_mutation_is_refused_by_the_gate(self):
        app = self.run_app(PAIR, MAP)
        job = app.store.many("SELECT id FROM jobs")[0]["id"]
        session = annotator_tools(self.root, app.jobs,
                                  (job, _snapshot_of(app, job)))
        with caller_context("Annotator"):
            with self.assertRaises(ToolError) as refused:
                session.write_file("z.py", "")
        self.assertIn("not permitted for this session", str(refused.exception))
        self.assertFalse((self.root / "z.py").exists())
        self.assertEqual([r["reasonType"] for r in adapter.REFUSALS],
                         ["no_explicit_allow"])
        # The dispatcher's own allowlist remains as delegated enforcement.
        denied = call_tool(session, app.trace, "write_file",
                           {"path": "z.py", "content": ""})
        self.assertEqual(denied,
                         {"error": "ValueError: Annotator has no tool "
                                   "write_file."})

    # ------------------------------------------------------------------
    # 8. P3.1/P3.2 observations: a stale publication is retried and the
    #    registry states and retry counter are mirrored as observations.
    # ------------------------------------------------------------------
    def test_stale_publication_is_retried_and_observed(self):
        done = []

        def fault(event):
            if event["data"].get("tool") == "annotate" and not done:
                done.append(1)
                (self.root / "a.py").write_text("x = 9\ny = 2\n")
        app = self.run_app(PAIR, MAP + MAP, fault)
        self.assertEqual(self.states(app), ["stale", "current"])
        fields = dict(((o, n), v) for o, n, v in self.fields(app))
        self.assertEqual(fields[("a.py", "auto_retry_count")], "1")
        jobs = [j["id"] for j in app.store.many(
            "SELECT id FROM jobs ORDER BY rowid")]
        self.assertEqual([fields[(j, "job_state")] for j in jobs],
                         ["stale", "current"])

    # ------------------------------------------------------------------
    # 9. Monitoring: one recorded scenario with the offline fixture.
    # ------------------------------------------------------------------
    def test_recorded_execution_captures_the_real_boundaries(self):
        coder = PAIR[:2] + [
            call("write_file", path="private/notes.md", content="s\n"),
            say("Submitting now.", "submit_file", path="a.py"),
            say("Wrote and submitted a.py.")]
        annotator = [call("annotate", spec_start=2, spec_end=2,
                          code_start=1, code_end=1, note="x"),
                     call("read_file", path="private/notes.md"),
                     call("finish_annotations")]
        with record_execution("Spec Scope port development run") as trace:
            app = self.run_app(coder, annotator)
            timeline = trace.export()
            with tempfile.TemporaryDirectory() as out:
                trace.export(out)
                shutil.copyfile(Path(out) / "trajectory.json", TRAJECTORIES)
        kinds = [e["kind"] for e in timeline["events"]]
        for kind in ("message", "tool_call", "tool_result", "llm_output",
                     "state", "decision"):
            self.assertIn(kind, kinds)
        roles = {r["id"]: r["kind"] for r in timeline["roles"]}
        self.assertEqual(roles["User"], "user")
        self.assertEqual(roles["Coder"], "agent")
        self.assertEqual(roles["Annotator"], "agent")
        self.assertEqual(roles["service"], "environment")
        self.assertEqual(roles["PolicyWeave"], "runtime")

        messages = [(e["actor"], e["recipients"], e["content"][:20])
                    for e in timeline["events"] if e["kind"] == "message"]
        self.assertEqual(messages[0], ("User", ["Coder"], "go"))
        self.assertEqual(messages[1],
                         ("Coder", ["User"], "Wrote and submitted "))
        self.assertEqual(messages[2][:2], ("Coder", ["Annotator"]))
        self.assertIn("Assigned job", messages[2][2])

        visible = [(e["actor"], e["result"]) for e in timeline["events"]
                   if e["kind"] == "llm_output"]
        self.assertEqual(visible, [("Coder", "Submitting now."),
                                   ("Coder", "Wrote and submitted a.py.")])

        calls = [(e["actor"], e["tool"], e["arguments"])
                 for e in timeline["events"] if e["kind"] == "tool_call"]
        self.assertEqual(calls[0],
                         ("Coder", "write_file",
                          {"path": "a.py", "content": "x = 1\ny = 2\n"}))
        self.assertEqual(calls[-1], ("Annotator", "finish_annotations", {}))
        identifiers = [e["callId"] for e in timeline["events"]
                       if e["kind"] == "tool_call"]
        self.assertEqual(len(identifiers), len(set(identifiers)))

        blocked = [e for e in timeline["events"] if e["kind"] == "tool_result"
                   and isinstance(e["result"], dict)
                   and "error" in e["result"]]
        self.assertEqual(len(blocked), 1)
        self.assertIn("private/ is not readable by an Annotator.",
                      blocked[0]["result"]["error"])
        decisions = [e["data"]["decision"] for e in timeline["events"]
                     if e["kind"] == "decision"]
        self.assertIn(False, [d["allowed"] for d in decisions])
        self.assertIn(True, [d["allowed"] for d in decisions])
        self.assertTrue(TRAJECTORIES.is_file())
        self.assertEqual(self.states(app), ["current"])


def _snapshot_of(app, job_id):
    """Rebuild the frozen pair snapshot of a job, as drain() received it."""
    from spec_scope.pairs import take_snapshot
    return take_snapshot(app.root, app.store.job(job_id)["source_path"])


if __name__ == "__main__":
    unittest.main()
