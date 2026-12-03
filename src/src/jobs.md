# Jobs module

Parent: [Extension wiring](extension.spec.md)

## Intent

The jobs module turns a submission into bounded asynchronous annotation
work while preserving latest-revision publication. It coordinates snapshots
and registry transactions but does not construct Pi sessions or VS Code UI.

## Entry points and file guide

- [Job service](jobs/jobs.spec.md): public `JobService.submit`, unchanged
  detection, coalescing ownership, worker registry, and bounded stale retry.
- [Single-job execution](jobs/job.spec.md): running state, job-bound annotate
  and finish context, auto-finish, failure capture, and freshness checks.
- [Generic queue](jobs/queue.spec.md): global K limit, one active and latest
  pending item per source key, and microtask-deferred starts.
- [Range validation](jobs/ranges.spec.md): positive inclusive snapshot bounds
  and recoverable model-facing errors.

## Dependency direction and ownership

`jobs` depends on `registry` and `specs`; neither imports `jobs`. `agents`
supplies the `runAnnotator` callback through `JobDeps`, keeping Pi out of the
scheduler. `ui` reads queue snapshots and invokes submission/retry commands.
The in-memory queue is not durable orchestration; registry recovery marks
abandoned work interrupted on activation.

## Verification

Use `test/queue.test.ts` for dispatch mechanics, `test/jobs.test.ts` for the
real lifecycle, and `test/sqlite.test.ts` for direct writes/publication.
Changing stale or supersession behavior requires all three perspectives.
