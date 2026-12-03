# Coalescing queue unit tests

Parent: [Verification suites](testing.md)
Source: [queue.test.ts](queue.test.ts)

## Responsibility

`queue.test.ts` isolates generic queue concurrency and replacement semantics
from files, jobs, SQLite, and Pi. A gated async fixture records running items
and maximum concurrency.

## Coverage

The suite proves K=2 starts two distinct keys and queues a third until a
slot opens; A@r1/r2/r3 leaves one active plus latest pending and never runs
two A items together; a pending key waits for its own active run even when
global capacity is free; limits below one still permit one item; and run
rejections do not stall subsequent work.

Snapshots and running arrays observe both returned submit states and actual
callback execution, including the microtask-deferred start.

## Invariants protected

Per-key exclusion is independent of global capacity, replacement returns the
old pending value for supersession bookkeeping, and completion always pumps.
Durable job state transitions and unchanged/hash behavior are outside this
generic suite and tested in `jobs.test.ts`.

## Collaboration and verification

`helpers.gate/until` control timing without real agents. Changes to insertion
order, dynamic K, shutdown, or error propagation need new cases here before
integration changes. No test should rely on wall-clock progress estimates;
use gates and bounded condition polling.
