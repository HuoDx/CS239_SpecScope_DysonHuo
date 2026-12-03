"""Every operation an agent can perform, one method per tool.

`Tools.role` is bound by the host when the session is created, so models
never choose their identity. As in the VS Code app, the `.spec-scope/`
guard covers only write_file and edit_file. move_file and delete_file
stand in for the Coder's `bash`, which Phase 1 policy P4 documents as an
unguarded path into `.spec-scope/`.
"""
import posixpath
from pathlib import Path

from policy_port.adapter import gate

from .store import STATE_DIR

MAX_NOTE = 500


class ToolError(Exception):
    """Recoverable error returned to the calling model."""


def clean(path):
    rel = posixpath.normpath(str(path))
    if rel.startswith(("/", "..")):
        raise ToolError(f"{path} is outside the workspace.")
    return rel


def zone(rel):
    """The first segment of a normalized path, e.g. `private`."""
    return rel.split("/")[0]


def guard(rel):
    if zone(rel) == STATE_DIR:
        raise ToolError(f"{STATE_DIR}/ is owned by Spec Scope; leave "
                        "mappings to Annotators.")


class Tools:
    def __init__(self, role, root, jobs, job=None):
        self.role, self.root, self.jobs = role, Path(root), jobs
        self.job_id, self.snap = job or (None, None)

    @gate("read_file")
    def read_file(self, path):
        target = self.root / clean(path)
        if not target.is_file():
            raise ToolError(f"{path} does not exist.")
        return {"content": target.read_text(encoding="utf-8")}

    @gate("list_files")
    def list_files(self):
        names = sorted(p.relative_to(self.root).as_posix()
                       for p in self.root.rglob("*") if p.is_file())
        return {"files": [n for n in names if zone(n) != STATE_DIR]}

    @gate("write_file")
    def write_file(self, path, content):
        rel = clean(path)
        guard(rel)
        target = self.root / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        return {"written": rel}

    @gate("edit_file")
    def edit_file(self, path, old, new):
        rel = clean(path)
        guard(rel)
        target = self.root / rel
        text = target.read_text(encoding="utf-8") if target.is_file() else ""
        if text.count(old) != 1:
            raise ToolError("`old` must occur exactly once in the file.")
        target.write_text(text.replace(old, new), encoding="utf-8")
        return {"edited": rel}

    @gate("move_file")
    def move_file(self, source, destination):
        origin, target = clean(source), clean(destination)
        if not (self.root / origin).is_file():
            raise ToolError(f"{source} does not exist.")
        (self.root / target).parent.mkdir(parents=True, exist_ok=True)
        (self.root / origin).rename(self.root / target)
        return {"moved": origin, "to": target}

    @gate("delete_file")
    def delete_file(self, path):
        rel = clean(path)
        if not (self.root / rel).is_file():
            raise ToolError(f"{path} does not exist.")
        (self.root / rel).unlink()
        return {"deleted": rel}

    @gate("submit_file")
    def submit_file(self, path):
        return self.jobs.submit(path, "coder")

    @gate("annotate")
    def annotate(self, spec_start, spec_end, code_start, code_end, note=""):
        limits = (len(self.snap.spec.splitlines()),
                  len(self.snap.source.splitlines()))
        pairs = ((spec_start, spec_end), (code_start, code_end))
        for (start, end), lines in zip(pairs, limits):
            if not 1 <= start <= end <= lines:
                raise ToolError(f"Range {start}-{end} is invalid; valid "
                                f"lines are 1-{lines}.")
        if len(note) > MAX_NOTE:
            raise ToolError(f"note must be at most {MAX_NOTE} characters.")
        row = self.jobs.store.insert_mapping(
            self.job_id, (spec_start, spec_end, code_start, code_end, note))
        return {"mappingId": row}

    @gate("finish_annotations")
    def finish_annotations(self):
        return self.jobs.finish(self.job_id, self.snap)
