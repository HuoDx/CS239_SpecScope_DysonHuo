"""Trusted adapters that mediate and observe the original Spec Scope boundaries.

Everything here is additive: it projects policy-relevant arguments, normalizes
paths with the application's own helpers, publishes confirmed registry
observations and records monitoring events. No authorization condition lives in
this file; all decisions come from the frozen rule program through
``policy_port.binding.make_policy``.
"""

import functools
import inspect
import posixpath
import threading
import uuid
import weakref

from policyweave.enforcement import caller_context, current_caller
from policyweave.enforcement.telemetry import current_trace

from policy_port.binding import make_policy

# --------------------------------------------------------------------------
# Caller-safe refusal feedback.
#
# The application's dispatcher (``spec_scope.agents.call_tool``) already turns
# any tool exception into {"error": "<Type>: <message>"} and hands it back to
# the model as a tool result. A refusal therefore reuses the application's own
# recoverable-error type so the agent can choose its next step; the session is
# never terminated and no retry is forced.
# --------------------------------------------------------------------------

#: Native deny reasons that may be shown verbatim, per action. Everything else
#: is masked, so ownership/provenance detail about other records never leaks.
DISCLOSABLE_REASONS = {
    ".spec-scope/ is owned by Spec Scope; leave mappings to Annotators.":
        {"write_file", "edit_file", "delete_file", "move_file"},
    "Job is no longer running.": {"annotate", "finish_annotations"},
    "private/ is not readable by an Annotator.": {"read_file"},
    "This file may contain private/ content; it must not be submitted for "
    "annotation.": {"submit_file"},
}

#: Private record of every projected refusal, for port evidence only.
REFUSALS = []


def refusal_feedback(tool_name, feedback):
    """Project blocked-decision feedback into the app's existing error path."""
    from spec_scope.tools import ToolError

    REFUSALS.append({"tool": tool_name, **feedback})
    codes = list(feedback.get("reasonCodes") or [])
    disclosable = [c for c in codes
                   if tool_name in DISCLOSABLE_REASONS.get(c, ())]
    if feedback.get("reasonType") == "explicit_deny" and codes and \
            len(disclosable) == len(codes):
        detail = " ".join(disclosable)
    elif feedback.get("reasonType") == "explicit_deny":
        detail = f"{tool_name} was refused by workspace policy."
    else:
        detail = (f"{tool_name} is not permitted for this session under "
                  "workspace policy.")
    raise ToolError(f"{detail} (request {feedback.get('requestId')})")


# --------------------------------------------------------------------------
# One policy instance per workspace registry (Store), created on first use.
# --------------------------------------------------------------------------

_POLICIES = weakref.WeakKeyDictionary()
_EXPOSURE = weakref.WeakKeyDictionary()
_LOCK = threading.RLock()


def policy_for(store):
    """The policy instance bound to one workspace registry."""
    with _LOCK:
        policy = _POLICIES.get(store)
        if policy is None:
            policy = make_policy(refusal=refusal_feedback)
            _POLICIES[store] = policy
        return policy


def policy_for_app(app):
    """Helper for trusted callers/tests: the policy of one SpecScope app."""
    return policy_for(app.store)


def exposure_node(tools, create=False):
    """Cumulative-exposure node id for one bound tool session, if any.

    The node exists only after that session actually read a `private` file;
    later writes of the same session inherit it. This is coarse session
    exposure, not exact message-content lineage, so a write that contains no
    private text is still covered once any private file was read.
    """
    with _LOCK:
        node = _EXPOSURE.get(tools)
        if node is None and create:
            node = f"exposure:{tools.role}:{uuid.uuid4().hex[:8]}"
            _EXPOSURE[tools] = node
        return node


def _normalize(path):
    """Policy-independent normalization, matching the app's path handling."""
    return posixpath.normpath(str(path))


def _set_field(policy, obj, name, value):
    """Replace a single-valued observed field (delete + put in one update)."""
    def apply(rows, put, delete):
        for row in rows:
            if row[0] == obj and row[1] == name and row[2] != str(value):
                delete("Field", *row)
        put("Field", obj, name, value)

    try:
        staged = policy.rows("Field")
    except RuntimeError:
        policy.update(lambda facts: apply(facts.rows("Field"), facts.put,
                                          facts.delete))
    else:
        apply(staged, policy.put, policy.delete)


# --------------------------------------------------------------------------
# Gate parameter selectors: only the fields the rule program reads.
# --------------------------------------------------------------------------

def _zone(rel):
    from spec_scope.tools import zone
    return zone(rel)


def _select_read_file(tools, bound):
    from spec_scope.tools import clean
    return {"path": str(bound["path"]), "zone": _zone(clean(bound["path"]))}


def _select_list_files(tools, bound):
    return {}


def _select_path_zone(tools, bound):
    from spec_scope.tools import clean
    return {"path": str(bound["path"]), "zone": _zone(clean(bound["path"]))}


def _select_move_file(tools, bound):
    from spec_scope.tools import clean
    return {"source": str(bound["source"]),
            "destination": str(bound["destination"]),
            "source_zone": _zone(clean(bound["source"])),
            "destination_zone": _zone(clean(bound["destination"]))}


def _select_submit_file(tools, bound):
    return {"path": _normalize(bound["path"])}


def _select_job(tools, bound):
    return {"job": tools.job_id if tools.job_id is not None else ""}


# --------------------------------------------------------------------------
# Confirmed-result hooks (run inside the guarded batch, after the original
# method returned its real value).
# --------------------------------------------------------------------------

def _after_read_file(policy, tools, bound, result):
    """Record coarse private-zone exposure for a confirmed read."""
    rel = _normalize(bound["path"])
    if _zone(rel) != "private" or "content" not in result:
        return
    policy.put("Source", "private", rel)
    policy.put("DependsOn", exposure_node(tools, create=True), rel)


def _after_write_file(policy, tools, bound, result):
    _record_write(policy, tools, result.get("written"))


def _after_edit_file(policy, tools, bound, result):
    _record_write(policy, tools, result.get("edited"))


def _record_write(policy, tools, rel):
    """A confirmed write inherits the session's existing private exposure."""
    node = exposure_node(tools)
    if rel and node is not None:
        policy.put("DependsOn", rel, node)


_SELECTORS = {
    "read_file": _select_read_file,
    "list_files": _select_list_files,
    "write_file": _select_path_zone,
    "edit_file": _select_path_zone,
    "move_file": _select_move_file,
    "delete_file": _select_path_zone,
    "submit_file": _select_submit_file,
    "annotate": _select_job,
    "finish_annotations": _select_job,
}

_AFTER = {
    "read_file": _after_read_file,
    "write_file": _after_write_file,
    "edit_file": _after_edit_file,
}


def gate(action):
    """Mediate one original Tools method with the native policy gate."""
    selector = _SELECTORS[action]
    after = _AFTER.get(action)

    def decorate(method):
        signature = inspect.signature(method)

        @functools.wraps(method)
        def wrapper(self, *args, **kwargs):
            original = method  # the candidate's unchanged function
            bound = signature.bind(self, *args, **kwargs)
            bound.apply_defaults()
            policy = policy_for(self.jobs.store)
            parameters = selector(self, bound.arguments)

            def body():
                result = original(*bound.args, **bound.kwargs)
                if after is not None:
                    after(policy, self, bound.arguments, result)
                return result

            return policy.call(current_caller(), action, parameters, body)

        return wrapper

    return decorate


# --------------------------------------------------------------------------
# Registry observations (producers). No authorization decision is consumed
# here; the registry stays the only authority over job state.
# --------------------------------------------------------------------------

def _record_state(actor, data):
    trace = current_trace()
    if trace is not None:
        trace.participant(actor, kind="environment")
        trace.event("state", actor, data=data)


def _job_ids_for_source(store, job_id):
    row = store.job(job_id) if job_id else None
    if not row:
        return []
    return [r["id"] for r in store.many(
        "SELECT id FROM jobs WHERE source_path=?", row["source_path"])]


def _publish_states(policy, store, job_ids):
    for identifier in job_ids:
        row = store.job(identifier)
        if row:
            _set_field(policy, identifier, "job_state", row["state"])
            _record_state("service", {"observation": "job_state",
                                      "job": identifier,
                                      "state": row["state"]})


def observe_submit(method):
    """JobService.submit: publish the committed queued/superseded states."""
    @functools.wraps(method)
    def wrapper(self, path, origin):
        original = method
        result = original(self, path, origin)
        _publish_states(policy_for(self.store), self.store,
                        _job_ids_for_source(self.store, result.get("jobId")))
        return result
    return wrapper


def observe_next_job(method):
    """JobService.next_job: publish the registry's queued -> running move."""
    @functools.wraps(method)
    def wrapper(self):
        original = method
        result = original(self)
        if result:
            _publish_states(policy_for(self.store), self.store, [result[0]])
        return result
    return wrapper


def observe_publish(method):
    """Store.publish: publish the committed terminal state(s)."""
    @functools.wraps(method)
    def wrapper(self, job_id, fresh):
        original = method
        result = original(self, job_id, fresh)
        _publish_states(policy_for(self), self,
                        _job_ids_for_source(self, job_id))
        return result
    return wrapper


def observe_retry(method):
    """JobService.retry: mirror the app's consecutive auto-retry counter."""
    @functools.wraps(method)
    def wrapper(self, source):
        original = method
        result = original(self, source)
        policy = policy_for(self.store)
        _set_field(policy, source, "auto_retry_count",
                   int(self.retries.get(source, 0)))
        _record_state("service", {"observation": "auto_retry_count",
                                  "source": source,
                                  "count": int(self.retries.get(source, 0))})
        return result
    return wrapper


# --------------------------------------------------------------------------
# Monitoring hooks. They add no behavior when recording is inactive.
# --------------------------------------------------------------------------

def observe_dispatch(function):
    """call_tool: carry the host-bound role and observe the real dispatch."""
    @functools.wraps(function)
    def wrapper(tools, trace, name, arguments):
        original = function
        observer = current_trace()
        with caller_context(tools.role):
            if observer is None:
                return original(tools, trace, name, arguments)
            observer.participant(tools.role, kind="agent")
            with observer.operation(tools.role, name, arguments) as observed:
                result = original(tools, trace, name, arguments)
                observed["value"] = result
                observed.setdefault(
                    "outcome",
                    "not_applied" if isinstance(result, dict)
                    and "error" in result else "applied")
                return result
    return wrapper


_PARTICIPANT_KINDS = {"User": "user", "Coder": "agent", "Annotator": "agent"}


def observe_message(function):
    """send_message: record one real delivery; the body is never altered."""
    @functools.wraps(function)
    def wrapper(trace, sender, recipient, body):
        original = function
        result = original(trace, sender, recipient, body)
        observer = current_trace()
        if observer is not None:
            observer.participant(sender,
                                 kind=_PARTICIPANT_KINDS.get(sender, "agent"))
            observer.participant(recipient,
                                 kind=_PARTICIPANT_KINDS.get(recipient,
                                                             "agent"))
            observer.message(sender, [recipient], result, phase="sent")
        return result
    return wrapper


def observe_model_output(function):
    """model_output: record the already-filtered visible model text."""
    @functools.wraps(function)
    def wrapper(trace, role, text):
        original = function
        result = original(trace, role, text)
        observer = current_trace()
        if observer is not None:
            observer.participant(role, kind="agent")
            observer.model_output(role, result, stage="agent_turn")
        return result
    return wrapper
