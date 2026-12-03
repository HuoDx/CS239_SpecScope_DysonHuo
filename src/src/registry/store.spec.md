# Job and mapping writes

Parent: [Registry module](../registry.md)
Source: [store.ts](store.ts)

## Responsibility

`store.ts` is the write-side registry API. It defines persisted row types,
creates desired revisions, inserts draft mappings, and atomically publishes
terminal job states. It contains no filesystem, queue, Pi, or UI logic.

## Contracts

- `createJob` inserts a `queued` job and upserts its pair's `desired_job` in
  one transaction. It preserves an existing `current_job` until replacement.
- `insertMapping` inserts one inclusive, 1-based correspondence only when
  its job is still `running`; otherwise it throws. Range validation is the
  caller's responsibility (`job.ts` uses `ranges.ts`).
- `publish(db, id, fresh)` returns `current`, `stale`, or `superseded` and
  is the only operation that advances `file_pairs.current_job`.
- `getJob`, `getPair`, and `setState` are small registry primitives; callers
  must use them in an order that preserves the invariants below.

## Publication invariants

Only the pair's desired job can publish. Even a desired job publishes stale
when `fresh` is false. A current publication supersedes the previous current
job and updates the pair pointer and job state in the same `BEGIN IMMEDIATE`
transaction. Superseded and stale jobs retain their rows for inspection but
cannot overwrite current mappings or accept new draft rows.

## Collaboration and verification

`JobService` creates jobs, `JobContext.annotate` inserts validated rows, and
`JobContext.finish` computes freshness before calling `publish`. UI reads go
through `queries.ts`. Verify changes with `jobs.test.ts` and `sqlite.test.ts`,
especially older-job publication, hash mismatch, and concurrent writers.
