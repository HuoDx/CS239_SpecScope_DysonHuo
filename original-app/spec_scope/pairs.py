"""Source <-> spec pairing, `Parent:` ancestry and revision snapshots.

Port of `specs/markdown.ts`, `specs/specs.ts` and `specs/snapshot.ts`.
Ambiguity and missing specs raise PairError; nothing is guessed.
"""
import hashlib
import posixpath
import re
from dataclasses import dataclass, field
from pathlib import Path

SPEC_SUFFIX = ".spec.md"
LEAD = re.compile(
    r"^\s*(?:[-*]\s+)?\**(Parent|Source)\**\s*:\**\s*"
    r"\[[^\]]*\]\(\s*<?([^)\s>]+)>?\s*\)", re.I)


class PairError(Exception):
    """A pairing problem shown to the agent, never guessed past."""


@dataclass
class Snapshot:
    source_path: str
    spec_path: str
    source: str
    spec: str
    ancestors: list = field(default_factory=list)
    problems: list = field(default_factory=list)

    @property
    def revision(self):
        chain = [f"{p}\0{text}" for p, text in self.ancestors]
        return (sha(self.source), sha(self.spec),
                sha("\0\0".join(chain + self.problems)))


def sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


def read_text(root, rel):
    return (Path(root) / rel).read_text(encoding="utf-8")


def find_link(from_path, text, kind):
    """First `Parent:`/`Source:` link target, workspace-relative."""
    for line in text.splitlines():
        match = LEAD.match(line)
        if match and match.group(1).lower() == kind:
            target = match.group(2).split("#")[0]
            base = posixpath.dirname(from_path)
            return posixpath.normpath(posixpath.join(base, target))
    return None


def spec_for_source(root, source):
    """The file-wise spec of a source file, or PairError."""
    directory, name = posixpath.split(source)
    stem = name.rsplit(".", 1)[0]
    folder = Path(root) / directory
    specs = sorted(
        posixpath.join(directory, p.name) for p in folder.glob("*")
        if p.name.endswith(SPEC_SUFFIX)) if folder.is_dir() else []
    linked = [s for s in specs
              if find_link(s, read_text(root, s), "source") == source]
    names = {posixpath.join(directory, n + SPEC_SUFFIX)
             for n in (stem, name)}
    found = linked or [s for s in specs if s in names]
    if len(found) == 1:
        return found[0]
    if found:
        raise PairError(f"Ambiguous specs for {source}: {found}.")
    raise PairError(f"No spec found for {source}. Create "
                    f"{posixpath.join(directory, stem + SPEC_SUFFIX)}.")


def ancestry(root, spec):
    """`Parent:` chain, nearest first, plus broken links and cycles."""
    chain, problems, seen, current = [], [], {spec}, spec
    text = read_text(root, spec)
    while parent := find_link(current, text, "parent"):
        if parent in seen or not (Path(root) / parent).is_file():
            problems.append(f"{current}: bad Parent link {parent}")
            break
        seen.add(parent)
        current, text = parent, read_text(root, parent)
        chain.append((current, text))
    return chain, problems


def take_snapshot(root, source):
    if not (Path(root) / source).is_file():
        raise PairError(f"{source} does not exist.")
    spec = spec_for_source(root, source)
    chain, problems = ancestry(root, spec)
    return Snapshot(source, spec, read_text(root, source),
                    read_text(root, spec), chain, problems)


def is_fresh(root, snap):
    """True when the pair on disk still hashes to the snapshot."""
    try:
        now = take_snapshot(root, snap.source_path)
    except (PairError, OSError):
        return False
    return now.spec_path == snap.spec_path and now.revision == snap.revision
