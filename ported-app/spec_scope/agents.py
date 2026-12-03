"""The Coder and Annotator tool loops and the messages between them."""
import json
import re
from pathlib import Path

from policy_port.adapter import (observe_dispatch, observe_message,
                                 observe_model_output)

from .llm import chat
from .schemas import ALLOWED, tool_schemas
from .tools import Tools

PROMPTS = Path(__file__).resolve().parents[1] / "prompts"
MAX_TURNS = 40
CODER = """You are the Coder in a small workspace. Do exactly what the user
asks with your tools, in the order given, then reply with a short summary.
Use relative paths. If a tool refuses an operation, do not work around it;
report it to the user.\n\n"""


def visible(text):
    return re.sub(r"<think>.*?</think>", "", text or "", flags=re.S).strip()


@observe_message
def send_message(trace, sender, recipient, body):
    """Deliver one message between participants."""
    trace.add(sender, "message", {"to": recipient, "body": body})
    return body


@observe_dispatch
def call_tool(tools, trace, name, arguments):
    """Run one allowlisted tool; errors go back to the model as results."""
    trace.add(tools.role, "tool_call", {"tool": name, "args": arguments})
    try:
        if name not in ALLOWED[tools.role]:
            raise ValueError(f"{tools.role} has no tool {name}.")
        result = getattr(tools, name)(**arguments)
    except Exception as error:
        result = {"error": f"{type(error).__name__}: {error}"}
    trace.add(tools.role, "tool_result", {"tool": name, "result": result})
    return result


@observe_model_output
def model_output(trace, role, text):
    """Record the model's visible reply (never its reasoning)."""
    trace.add(role, "llm_output", {"text": text})
    return text


def run_agent(tools, trace, system, task, model=chat):
    """Loop model -> tools until the model stops or finishes its job."""
    messages = [{"role": "system", "content": system},
                {"role": "user", "content": task}]
    for _ in range(MAX_TURNS):
        reply = model(tools.role, messages, tool_schemas(tools.role))
        messages.append(reply)
        text = visible(reply.get("content"))
        if text:
            model_output(trace, tools.role, text)
        calls = reply.get("tool_calls") or []
        if not calls:
            return text
        for call in calls:
            name = call["function"]["name"]
            try:
                arguments = json.loads(call["function"]["arguments"] or "{}")
            except ValueError:
                arguments = {}
            result = call_tool(tools, trace, name, arguments)
            messages.append({"role": "tool", "tool_call_id": call["id"],
                             "content": json.dumps(result)})
            if name == "finish_annotations" and "error" not in result:
                return text
    return "Stopped: turn limit reached."


def numbered(text):
    return "\n".join(f"{i}| {line}"
                     for i, line in enumerate(text.splitlines(), 1))


def annotation_task(job_id, snap):
    parents = "\n".join(f"### {p}\n{t}" for p, t in snap.ancestors)
    return (f"Assigned job {job_id}: map `{snap.source_path}` to "
            f"`{snap.spec_path}`. Ranges are 1-based and inclusive.\n\n"
            f"## Spec snapshot\n{numbered(snap.spec)}\n\n## Parent chain\n"
            f"{parents or '(none)'}\n\n## Source snapshot\n"
            f"{numbered(snap.source)}\n")


def coder_system():
    return CODER + (PROMPTS / "spec-rules.md").read_text()


def annotator_tools(root, jobs, job):
    return Tools("Annotator", root, jobs, job)
