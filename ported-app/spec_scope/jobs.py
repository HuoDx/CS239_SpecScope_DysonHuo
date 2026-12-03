"""Job service: submission, coalescing and bounded stale retries.

Port of `jobs/*.ts`. One worker drains the queue after each Coder turn,
so K=1 here; the VS Code app runs up to K Annotators concurrently.
"""
import posixpath
import uuid
from pathlib import Path

from policy_port.adapter import observe_next_job, observe_retry, observe_submit

from .pairs import SPEC_SUFFIX, find_link, is_fresh, read_text, take_snapshot

MAX_AUTO_RETRIES = 2
LIVE = {"queued", "running", "current"}


class JobService:
    def __init__(self, root, store, trace):
        self.root, self.store, self.trace = Path(root), store, trace
        self.pending = {}
        self.retries = {}

    @observe_submit
    def submit(self, path, origin):
        """Snapshot a pair and enqueue it; no model work happens here."""
        source = self.to_source(path)
        snap = take_snapshot(self.root, source)
        pair = self.store.pair(source)
        desired = self.store.job(pair["desired_job"]) if pair else None
        if (desired and desired["state"] in LIVE and snap.revision == (
                desired["source_hash"], desired["spec_hash"],
                desired["ancestry_hash"])):
            return {"jobId": desired["id"], "state": "unchanged"}
        if origin != "auto":
            self.retries.pop(source, None)
        job_id = "job-" + uuid.uuid4().hex[:8]
        self.store.create_job(job_id, snap, origin)
        replaced = self.pending.pop(source, None)
        if replaced:
            self.store.set_state(replaced[0], "superseded")
        self.pending[source] = (job_id, snap)
        self.trace.add("service", "queued", {"job": job_id,
                                             "source": source})
        return {"jobId": job_id, "state": "queued"}

    def to_source(self, path):
        rel = posixpath.normpath(path)
        if rel.startswith(("/", "..")):
            raise ValueError(f"{path} is outside the workspace.")
        if not rel.endswith(SPEC_SUFFIX):
            return rel
        link = find_link(rel, read_text(self.root, rel), "source")
        if link:
            return link
        stem = posixpath.basename(rel)[:-len(SPEC_SUFFIX)]
        folder = self.root / posixpath.dirname(rel)
        found = [p.name for p in folder.iterdir() if p.is_file() and
                 not p.name.endswith(".md") and p.stem == stem]
        if len(found) != 1:
            raise ValueError(f"{rel} has no single source file.")
        return posixpath.join(posixpath.dirname(rel), found[0])

    @observe_next_job
    def next_job(self):
        """Start the oldest pending job, or return None when idle."""
        if not self.pending:
            return None
        source = next(iter(self.pending))
        job_id, snap = self.pending.pop(source)
        self.store.set_state(job_id, "running")
        return job_id, snap

    def finish(self, job_id, snap):
        """Publish a running job (idempotent) after a freshness check."""
        job = self.store.job(job_id)
        if job["state"] == "running":
            fresh = is_fresh(self.root, snap)
            state = self.store.publish(job_id, fresh)
            self.trace.add("service", "publish", {"job": job_id,
                                                  "state": state})
            if state == "stale":
                self.retry(snap.source_path)
        return {"state": self.store.job(job_id)["state"],
                "count": len(self.store.mappings(job_id))}

    @observe_retry
    def retry(self, source):
        count = self.retries.get(source, 0)
        if count < MAX_AUTO_RETRIES:
            self.retries[source] = count + 1
            self.submit(source, "auto")
