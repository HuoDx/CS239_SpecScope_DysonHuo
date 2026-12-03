# Registry read queries

Parent: [Registry module](../registry.md)
Source: [queries.ts](queries.ts)

## Responsibility

`queries.ts` provides read-side projections for the Annotations tab and
paired editor, plus restart recovery. Keeping these queries separate from
`store.ts` lets presentation queries change without altering publication.

## Contracts

- `countMappings` returns the number of rows currently stored for a job,
  including draft rows while that job runs.
- `mappingsOf` returns complete rows ordered by spec start/end and code
  start. This stable order feeds grouping and deterministic painting.
- `recentJobs(db, limit = 40)` returns newest jobs first with mapping counts
  and the message from each job's latest `error` event, if any. Creation
  time and SQLite row ID break timestamp ties.
- `JobSummary` extends the persisted job with `count` and nullable `error`.

## Restart contract

`markAbandoned` changes every `queued` or `running` row to `interrupted`
and returns its ID. The scheduler is process-local, so activation cannot
resume old work. Terminal and current rows are untouched; interrupted jobs
are retryable through the UI.

## Collaboration and verification

`extension.ts` invokes recovery before constructing services. UI modules
must not mutate rows returned here. `JobContext` uses live counts when
finishing, and `pairState.ts` selects mapping rows by published/draft job.
Recovery and read behavior are covered indirectly by `sqlite.test.ts` and
`jobs.test.ts`; complex new projections should add focused query fixtures.
