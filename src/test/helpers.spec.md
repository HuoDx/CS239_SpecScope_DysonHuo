# Shared unit-test harness

Parent: [Verification suites](testing.md)
Source: [helpers.ts](helpers.ts)

## Responsibility

`test/helpers.ts` builds temporary workspaces, real SQLite/job services, a
scripted Annotator runner, and small async synchronization utilities. It
keeps tests deterministic without emulating SQLite or submission logic.

## Contracts

- `workspace(files)` creates a unique temporary directory and writes each
  workspace-relative UTF-8 fixture; `write` creates parents and overwrites.
- `gate()` exposes a promise and its resolver for holding fake workers.
- `until(condition, ms)` polls every 5 ms and throws on timeout.
- `harness(files, k, script)` opens the real workspace DB, trace, and
  `JobService`, recording each `JobContext` in start order. Its default
  script inserts one first-line mapping and finishes.
- `pair(name, code?)` returns a minimal conventional TypeScript/spec pair.

## Invariants and ownership

Only the Annotator session is replaced by a script; queue, snapshot, store,
validation, and publication remain production code. Tests own and should
close databases where needed; temporary directories are operating-system
cleanup. Gates must be opened to avoid timeouts. No real provider or network
credentials are used.

## Collaboration and verification

Queue, jobs, SQLite, and specs suites share these fixtures. Harness changes
can invalidate many behavioral guarantees, so run the full `npm test` rather
than only a single suite. Keep scripts deterministic and avoid embedding
semantic assertions in this helper.
