# SQLite and publication tests

Parent: [Verification suites](testing.md)
Source: [sqlite.test.ts](sqlite.test.ts)

## Responsibility

`sqlite.test.ts` verifies real SQLite concurrency, direct draft writes,
publication guards, freshness outcomes, and restart recovery. It uses both
separate worker-thread connections and the production job harness.

## Coverage

Three worker threads each insert 200 mappings through separate connections,
proving WAL/busy-timeout behavior loses no rows. Two gated Annotator contexts
show rows are queryable while jobs remain running, before finish. Publication
tests prove an older job cannot replace a newer current set or gain rows
after supersession, and `fresh=false` yields stale. Recovery marks queued
and running jobs interrupted.

## Invariants protected

`annotate` writes are immediate rather than batched, partial rows remain
job-scoped drafts, and only desired/fresh publication changes current state.
Separate connections test database coordination beyond the extension host's
single synchronous JavaScript connection.

## Boundaries and collaboration

`db.ts`, `store.ts`, `queries.ts`, and real harness code are under test;
Pi/model behavior is not. Files are temporary except in-memory stores for
focused transitions. Schema, transaction, or publication changes require
this suite plus `jobs.test.ts`; do not replace worker-thread coverage with
sequential inserts and still claim concurrent-writer verification.
