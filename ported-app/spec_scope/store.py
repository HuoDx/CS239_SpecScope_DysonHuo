"""SQLite registry: pairs, jobs and mappings (port of `registry/*.ts`).

`file_pairs.desired_job` names the newest submission; only that job may
become `current`, checked inside one write transaction.
"""
import sqlite3
from pathlib import Path

from policy_port.adapter import observe_publish

STATE_DIR = ".spec-scope"
SCHEMA = """
CREATE TABLE IF NOT EXISTS file_pairs (source_path TEXT PRIMARY KEY,
  spec_path TEXT NOT NULL, desired_job TEXT, current_job TEXT);
CREATE TABLE IF NOT EXISTS jobs (id TEXT PRIMARY KEY,
  source_path TEXT NOT NULL, source_hash TEXT, spec_hash TEXT,
  ancestry_hash TEXT, state TEXT NOT NULL, origin TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS mappings (id INTEGER PRIMARY KEY,
  job_id TEXT NOT NULL, spec_start INT, spec_end INT,
  code_start INT, code_end INT, note TEXT);
"""


class Store:
    def __init__(self, root):
        folder = Path(root) / STATE_DIR
        folder.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(folder / "spec-scope.sqlite",
                                  isolation_level=None,
                                  check_same_thread=False)
        self.db.row_factory = sqlite3.Row
        self.db.executescript(SCHEMA)

    def one(self, sql, *args):
        row = self.db.execute(sql, args).fetchone()
        return dict(row) if row else None

    def many(self, sql, *args):
        return [dict(r) for r in self.db.execute(sql, args)]

    def create_job(self, job_id, snap, origin):
        """Insert a queued job and make it the file's desired revision."""
        self.db.execute("BEGIN IMMEDIATE")
        self.db.execute("INSERT INTO jobs VALUES (?,?,?,?,?,'queued',?)",
                        (job_id, snap.source_path, *snap.revision, origin))
        self.db.execute(
            "INSERT INTO file_pairs VALUES (?,?,?,NULL) ON CONFLICT"
            "(source_path) DO UPDATE SET spec_path=excluded.spec_path,"
            "desired_job=excluded.desired_job",
            (snap.source_path, snap.spec_path, job_id))
        self.db.execute("COMMIT")

    def job(self, job_id):
        return self.one("SELECT * FROM jobs WHERE id=?", job_id)

    def pair(self, source):
        return self.one("SELECT * FROM file_pairs WHERE source_path=?",
                        source)

    def set_state(self, job_id, state):
        self.db.execute("UPDATE jobs SET state=? WHERE id=?",
                        (state, job_id))

    def insert_mapping(self, job_id, values):
        """Insert one row while its job is still running."""
        job = self.job(job_id)
        if not job or job["state"] != "running":
            raise ValueError(f"Job {job_id} is no longer running.")
        return self.db.execute(
            "INSERT INTO mappings (job_id,spec_start,spec_end,code_start,"
            "code_end,note) VALUES (?,?,?,?,?,?)",
            (job_id, *values)).lastrowid

    def mappings(self, job_id):
        return self.many("SELECT * FROM mappings WHERE job_id=?", job_id)

    @observe_publish
    def publish(self, job_id, fresh):
        """Finalize a running job; only the desired, fresh job is current."""
        self.db.execute("BEGIN IMMEDIATE")
        pair = self.pair(self.job(job_id)["source_path"])
        state = "current"
        if pair["desired_job"] != job_id:
            state = "superseded"
        elif not fresh:
            state = "stale"
        if state == "current":
            if pair["current_job"]:
                self.set_state(pair["current_job"], "superseded")
            self.db.execute(
                "UPDATE file_pairs SET current_job=? WHERE source_path=?",
                (job_id, pair["source_path"]))
        self.set_state(job_id, state)
        self.db.execute("COMMIT")
        return state
