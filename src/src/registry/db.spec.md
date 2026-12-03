# SQLite connection and schema

Parent: [Registry module](../registry.md)
Source: [db.ts](db.ts)

## Responsibility

`db.ts` owns the workspace SQLite connection, schema creation, prepared
statement caching, timestamps, and short synchronous transactions. It does
not implement job policy; `store.ts` and `queries.ts` own writes and reads.

## Contracts

- `openDb(file)` creates the parent directory and returns a `DatabaseSync`
  with a 5-second busy timeout, WAL journaling, foreign keys, and all tables
  and indexes installed idempotently.
- `openWorkspaceDb(root)` stores state under `.spec-scope/`, creates a local
  `*` `.gitignore`, and opens `spec-scope.sqlite`.
- `stmt(db, sql)` caches one prepared statement per exact SQL string and
  connection. The `WeakMap` avoids retaining closed connections.
- `tx(db, fn)` wraps a synchronous callback in `BEGIN IMMEDIATE`, commits
  its return value, and rolls back on any exception.

## Invariants

SQLite contains pair identities, hashes, jobs, mappings, and events, never
authoritative source or spec text. A transaction callback must not `await`
or call an LLM. Synchronous handlers on one JavaScript thread cannot
interleave inside `tx`; WAL and the busy timeout coordinate other processes.

## Collaboration and lifecycle

`extension.ts` opens one host connection and closes it after agents and
tracing stop. Tests may open separate connections to prove cross-process
behavior. Schema or transaction changes require `sqlite.test.ts` and the
job lifecycle suite; publication changes belong in `store.ts`, not here.
