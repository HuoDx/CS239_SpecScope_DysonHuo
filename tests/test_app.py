"""Offline tests with a scripted model; no network and no keys."""
import json
import tempfile
import unittest
from pathlib import Path

from spec_scope.app import SpecScope


def call(name, **arguments):
    return {"role": "assistant", "content": "", "tool_calls": [{
        "id": "c", "type": "function", "function": {
            "name": name, "arguments": json.dumps(arguments)}}]}


def scripted(coder, annotator):
    """Offline fixture: replays fixed replies per role."""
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


class AppTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.root = Path(self.dir.name)

    def run_app(self, coder, annotator, listener=None):
        app = SpecScope(self.root, listener, scripted(coder, annotator))
        app.prompt("go")
        return app

    def states(self, app):
        return [j["state"] for j in
                app.store.many("SELECT state FROM jobs ORDER BY rowid")]

    def test_publishes_current(self):
        app = self.run_app(PAIR, MAP)
        self.assertEqual(self.states(app), ["current"])

    def test_resubmission_supersedes_pending(self):
        edit = call("edit_file", path="a.py", old="x = 1", new="x = 3")
        app = self.run_app(PAIR + [edit, PAIR[2]], MAP)
        self.assertEqual(self.states(app), ["superseded", "current"])

    def test_external_edit_is_stale_then_retried(self):
        done = []

        def fault(event):
            if event["data"].get("tool") == "annotate" and not done:
                done.append(1)
                (self.root / "a.py").write_text("x = 9\ny = 2\n")
        app = self.run_app(PAIR, MAP + MAP, fault)
        self.assertEqual(self.states(app), ["stale", "current"])

    def test_guard_covers_write_but_not_move(self):
        move = call("move_file", source="a.py",
                    destination=".spec-scope/a.py")
        write = call("write_file", path=".spec-scope/b", content="")
        self.run_app(PAIR[:1] + [write, move], [])
        self.assertFalse((self.root / ".spec-scope/b").exists())
        self.assertTrue((self.root / ".spec-scope/a.py").exists())

    def test_annotator_has_no_write_tool(self):
        self.run_app(PAIR, [call("write_file", path="z", content="")] + MAP)
        self.assertFalse((self.root / "z").exists())


if __name__ == "__main__":
    unittest.main()
