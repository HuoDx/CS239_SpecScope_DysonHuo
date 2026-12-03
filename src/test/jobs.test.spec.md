# Job lifecycle unit tests

Parent: [Verification suites](testing.md)
Source: [jobs.test.ts](jobs.test.ts)

## Responsibility

`jobs.test.ts` exercises the real submission, snapshot, queue, range,
storage, and publication path with a scripted Annotator. It is the main
behavioral guard for asynchronous latest-revision semantics.

## Coverage

The suite verifies nonblocking submit and current publication; unchanged
resubmission by spec path; rapid r1/r2/r3 coalescing where r2 never runs and
only r3 publishes; stale publication with a fresh automatic retry; the
two-retry automatic budget; runner failure state/error reporting; and range
validation against immutable snapshot line counts without partial bad rows.

Gates hold selected jobs so assertions observe actual intermediate states.
Queries inspect real SQLite rows and the pair's current pointer rather than
relying only on returned tool values.

## Invariants protected

Submission returns before the runner starts, draft rows cannot make older
jobs current, stale snapshots are remapped from new text rather than shifted,
and automatic retries cannot continue indefinitely under repeated edits.
Coder/user submissions reset retry budget in production, though that reset
is not separately asserted here.

## Boundaries and collaboration

`helpers.ts` supplies the real harness; `queue.test.ts` isolates scheduling;
`sqlite.test.ts` isolates persistence/concurrency. Pi session/provider
behavior is deliberately outside this suite and belongs to smoke/integration
runs. Any job invariant change should update or add a test here first.
