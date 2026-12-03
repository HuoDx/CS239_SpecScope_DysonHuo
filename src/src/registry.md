# Registry module

Parent: [Extension wiring](extension.spec.md)

## Intent

The registry owns workspace-local SQLite state and observable run history.
It does not know Pi sessions, editor layout, Markdown parsing, or queueing.
Source and specification files remain authoritative outside SQLite.

## Entry points and file guide

- [Connection and schema](registry/db.spec.md): open the workspace database,
  apply pragmas/schema, prepare statements, and run short transactions.
- [Write invariants](registry/store.spec.md): create desired jobs, insert
  running-job mappings, and atomically publish current/stale/superseded.
- [Read projections](registry/queries.spec.md): job summaries, mapping rows,
  live counts, and restart recovery.
- [Trace persistence](registry/trace.spec.md): redacted event insertion,
  run listing, and ordered JSONL export.

## Boundary and dependency direction

`registry` may depend on the `specs` module's revision types, but `specs`
never imports registry. `jobs`, `agents`, `viewer`, and `ui` consume this
module through the files above; there is no barrel or repository framework.
Only `store` may publish a current mapping set. UI code uses `queries`
rather than duplicating SQL.

## Ownership and verification

One extension-host connection is closed after agents and tracing stop.
Transactions are synchronous and never span an LLM call. Cross-module
changes here require `test/jobs.test.ts` and `test/sqlite.test.ts`; export
changes also require a real trace inspection.
