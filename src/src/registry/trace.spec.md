# Observable trace storage and export

Parent: [Registry module](../registry.md)
Source: [trace.ts](trace.ts)

## Responsibility

`trace.ts` appends observable run events to SQLite, redacts credential-like
material before persistence, lists runs, and exports ordered JSON Lines. It
does not subscribe to Pi itself; `piTrace.ts` translates session events.

## Contracts

- `newRunId()` returns a timestamped, random-suffixed ID; one extension
  activation owns one run.
- `Trace.record(actor, kind, payload, jobId?)` serializes and redacts the
  payload, then appends actor, kind, optional job, run, and ISO timestamp.
- `redact` replaces values of secret-looking environment variables (length
  at least eight) and common API-key/token formats with `[REDACTED]`.
- `listRuns` groups events by run, newest first, with first timestamp and
  event count.

## Export invariants

`exportRun` emits one versioned header followed by events ordered by event
ID, not timestamp. A run is complete only when `run_end` exists and no live
note is supplied. Active or unterminated exports state incompleteness in the
header. Stored payloads must be valid JSON after redaction; export parses
and re-emits them as JSON values.

## Privacy and verification

Only actual observations belong here; no hidden reasoning or synthetic
intermediate states. Tool result clipping belongs to `piTrace.ts`. Trace
schema changes require joint review of `commands.ts` export and real trace
consumers. Redaction is best-effort pattern protection, not a general data
classification or OS security boundary.
