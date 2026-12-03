# Annotations tree view

Parent: [VS Code UI module](../ui.md)
Source: [annotationsView.ts](annotationsView.ts)

## Responsibility

`annotationsView.ts` presents the real in-memory queue and SQLite job
history as a native VS Code TreeView. It shows active capacity, queued work,
workers/models, mapping counts, failures, and retry affordances without
inventing progress percentages.

## Contracts

- `refresh()` coalesces bursts into one tree event after 150 ms.
- Root children contain an `active K/max` summary with queued count and next
  configured Annotator model, followed by Running, Queued, and Finished
  groups derived from the same recent-job query.
- Group children are job nodes; other nodes have no children. A long
  Finished group starts collapsed while active groups remain expanded.
- Job items display state, live worker/model when present, and mapping
  count. Running counts are queried live so direct annotate writes appear
  before publication.

## Interaction invariants

Every job click delegates to `openPairedForSource`. Failed, stale,
interrupted, and superseded jobs receive the retry context; other states do
not. Tooltips include job ID, creation timestamp, and latest recorded error.
`sourceOfNode` safely returns a source only for job nodes.

## Collaboration and verification

`JobService` owns queue/workers, `queries.ts` owns persistence reads, and
`config.ts` supplies display settings. `extension.ts` triggers refresh on
shared job changes and configuration changes. UI changes require real VS
Code inspection; underlying state correctness is covered by job/SQLite tests.
