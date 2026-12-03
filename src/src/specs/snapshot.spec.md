# Immutable revision snapshots

Parent: [Specifications module](../specs.md)
Source: [snapshot.ts](snapshot.ts)

## Responsibility

`snapshot.ts` captures the exact source, file-wise spec, and parent ancestry
an Annotator must map, and identifies that revision with SHA-256 hashes.
Snapshot text remains in memory; SQLite stores only hashes and identities.

## Contracts

- `takeSnapshot(root, sourcePath)` resolves the spec, reads all text, and
  returns paths, content, nearest-first ancestors, hierarchy problems, and
  a `Revision` containing source/spec/ancestry hashes.
- `sameRevision` compares a persisted job row with a new revision.
- `ancestryHash` hashes ancestor paths and content plus problems, so fixing
  a broken parent or cycle also changes the revision.
- `splitLines` handles LF, CRLF, and CR and drops one terminal empty line;
  its output defines the bounds used by annotation range validation.
- `isFresh` recaptures from disk and requires the same spec path and all
  three hashes. Missing, ambiguous, or unreadable pairs are not fresh.

## Invariants

Annotators map the supplied snapshot, never silently shifting ranges to the
live file. Source/spec/ancestry are one atomic logical revision for freshness
and unchanged-submission checks, although filesystem reads are not a global
filesystem transaction. Any later difference makes publication stale.

## Collaboration and verification

`JobService.submit` captures snapshots; `annotator.ts` numbers their text;
`JobContext.finish` calls `isFresh`; `pairState.ts` reuses hash primitives
for unsaved editor text. Pair resolution and ancestry errors come from
`specs.ts`. `specs.test.ts` and `jobs.test.ts` cover revision-sensitive paths.
