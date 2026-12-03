# Paired-view mapping state

Parent: [Paired viewer module](../viewer.md)
Source: [pairState.ts](pairState.ts)

## Responsibility

`pairState.ts` selects which mapping set a spec/source pair should display
and determines whether it is current, stale, draft, or absent. It is
editor-independent except for caller-supplied live unsaved text.

## Contracts

- `pairState(db, sourcePath, liveRevision)` prefers the published current
  job. Matching source/spec/ancestry hashes yield current; any mismatch
  yields stale while retaining that job ID for provisional rows.
- With no published job, a running desired job yields draft. Queued work
  alone and terminal jobs without a current publication yield none.
- A queued/running replacement is noted alongside an existing current/stale
  status so users know re-annotation is underway.
- `liveRevision` hashes supplied spec text and optional source text, reads
  source from disk when omitted, and always resolves ancestry from disk.
- `loadPair` resolves source, computes live state, loads that job's rows,
  and groups them for painting/sync. Pair errors and module specs produce
  explanatory none states rather than guessed sources.

## Invariants

Unsaved text counts for freshness. Deleted/unreadable source hashes as empty
and cannot accidentally match a real published snapshot. Stale line numbers
are never shifted. Draft rows are shown only from a running desired job.

## Collaboration and verification

`pairedView.ts` supplies open-document text and renders status; `queries.ts`
loads mappings; `sync.ts` groups rows. Freshness primitives come from
`snapshot.ts`/`specs.ts`. Changes require job tests plus native-editor checks
for unsaved and module-spec behavior.
