# Single-job execution context

Parent: [Jobs module](../jobs.md)
Source: [job.ts](job.ts)

## Responsibility

`job.ts` executes one queued annotation job and exposes the narrow,
job-bound `JobContext` used by Annotator tools. It coordinates validation,
SQLite writes, tracing, freshness, publication, and terminal error handling.

## Contracts

- `executeJob` ignores jobs no longer queued, marks a queued job running,
  awaits its runner, auto-finishes if the runner ended without finishing,
  and always removes worker identity and emits change notification.
- `JobContext.annotate` validates inclusive ranges against snapshot line
  counts, inserts immediately, records `annotate_write`, and returns the
  SQLite mapping ID. Invalid or non-running jobs throw.
- `JobContext.finish` is idempotent for terminal jobs. For a running job it
  checks disk freshness, publishes, records count/hash outcome, and requests
  a fresh retry when stale.
- `setWorker` records live worker/model identity for UI and trace.

## Error and state invariants

Runner exceptions mark a still-running job failed and are recorded, not
rethrown into the queue. `desired_job` versus hash freshness is decided by
`store.publish`; this module never shifts ranges or declares stale rows
current. LLM calls may be asynchronous, but SQLite transactions never span
them.

## Collaboration and verification

`jobs.ts` owns submission/coalescing and the stale retry budget;
`annotator.ts` supplies the short-lived session; `tools.ts` adapts context
methods to Pi. `jobs.test.ts` exercises auto-finish-adjacent lifecycle,
failure, validation, publication, and stale behavior through this module.
