# Application-specific Pi tools

Parent: [Agents module](../agents.md)
Source: [tools.ts](tools.ts)

## Responsibility

`tools.ts` defines exactly three application tools with TypeBox parameters
and Pi-compatible results. It adapts model calls to `JobService` or a bound
`JobContext`; it does not implement their underlying business rules.

## Tool contracts

- `submit_file({path})` calls the nonblocking submission callback and
  returns `{jobId, state}` as queued, running, or unchanged. It is exposed
  only to the Coder by `coderSession.ts`.
- `annotate` accepts four positive inclusive range endpoints and an optional
  note, then calls `ctx.annotate` immediately. It returns `{mappingId}` and
  supports repeated spec ranges for one-to-many mappings.
- `finish_annotations({})` calls `ctx.finish`, returns state and mapping
  count, and requests Pi termination after successful finalization.

## Error and identity invariants

Handlers catch exceptions and return `isError` with recoverable text rather
than throwing through Pi. Job ID, paths, hashes, worker, and SQL are closure
or service concerns and are absent from model parameters. No JSON batch is
returned for later insertion: each annotate handler performs its write.

## Collaboration and verification

`pi.ts` and TypeBox load lazily together, matching the CommonJS/ESM boundary.
Tool descriptions are operational prompts and should remain consistent with
`spec-scope/tools.md`. Range and lifecycle behavior is tested through
`jobs.test.ts`/`sqlite.test.ts`; schema or result-shape changes also require
real-session smoke verification because Pi owns tool serialization.
