"""Headless Spec Scope: user messages -> Coder -> queued Annotator jobs."""
from pathlib import Path

from .agents import (PROMPTS, annotation_task, annotator_tools, coder_system,
                     run_agent, send_message)
from .jobs import JobService
from .llm import chat
from .store import Store
from .tools import Tools
from .trace import Trace


class SpecScope:
    """One workspace. `listener` observes every trace event as it happens."""

    def __init__(self, root, listener=None, model=chat):
        self.root, self.model = Path(root), model
        self.trace = Trace(listener)
        self.store = Store(root)
        self.jobs = JobService(self.root, self.store, self.trace)
        self.coder = Tools("Coder", self.root, self.jobs)

    def prompt(self, text):
        """Send one user message, then drain the annotation queue."""
        task = send_message(self.trace, "User", "Coder", text)
        reply = run_agent(self.coder, self.trace, coder_system(), task,
                          self.model)
        send_message(self.trace, "Coder", "User", reply)
        self.drain()
        return reply

    def drain(self):
        system = (PROMPTS / "annotator.md").read_text()
        while job := self.jobs.next_job():
            job_id, snap = job
            tools = annotator_tools(self.root, self.jobs, job)
            task = send_message(self.trace, "Coder", "Annotator",
                                annotation_task(job_id, snap))
            try:
                run_agent(tools, self.trace, system, task, self.model)
                self.jobs.finish(job_id, snap)
            except Exception as error:
                self.store.set_state(job_id, "failed")
                self.trace.add("service", "error",
                               {"job": job_id, "message": str(error)})
