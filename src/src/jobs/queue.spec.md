# Bounded coalescing queue

Parent: [Jobs module](../jobs.md)
Source: [queue.ts](queue.ts)

## Responsibility

`queue.ts` is a generic in-memory dispatcher with global concurrency and
per-key replacement. It knows nothing about Pi, files, jobs, or SQLite;
`JobService` translates its outcomes into persisted job states.

## Contracts

- `submit(key, item)` inserts one pending item, returns the previously
  pending item for that key as `replaced`, and reports whether the new item
  is already `running` or remains `queued`.
- `pump()` starts pending entries in insertion order while capacity exists
  and the same key is not active. The concurrency callback is read on every
  pump; values below one count as one.
- `snapshot()` exposes copies of active and pending item arrays for real UI
  state. It does not expose internal maps for mutation.
- The run callback owns business errors. Rejections are swallowed by the
  dispatcher so later work always advances.

## Invariants

At most K items run globally, one active and one pending item exist per key,
and starting work is deferred to a microtask so `submit` returns first.
A@r1/r2/r3 therefore leaves r1 active and only r3 pending. Reducing K never
cancels running work; increasing K takes effect on the next pump.

## Collaboration and verification

Completion removes the active key and pumps again. `changed` runs after
queue transitions for UI refresh but is not a durable event log. All
ordering, coalescing, rejection, and capacity behavior is covered by
`queue.test.ts`; persistence integration is covered by `jobs.test.ts`.
