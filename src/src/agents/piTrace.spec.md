# Pi session trace adapter

Parent: [Agents module](../agents.md)
Source: [piTrace.ts](piTrace.ts)

## Responsibility

`piTrace.ts` translates selected Pi session events into observable trace
records. It captures prompts, visible assistant output, tool activity,
usage, retries, and settlement without inventing private reasoning.

## Contracts

- `describe(event)` returns a trace kind/payload or `undefined` for events
  that are not persisted. User/assistant message ends, tool start/end,
  automatic retry start, and agent settlement are included.
- Assistant records include model identity, visible text, tool-call count,
  stop/error fields, provider-reported usage, and the number of omitted
  thinking blocks. Thinking content itself is deliberately excluded.
- Tool results retain text content up to `MAX_RESULT_CHARS` (4000); clipped
  records include original length in `truncated`.
- `traceSession` subscribes to a session, attaches actor, optional job and
  worker, and returns the unsubscribe function.

## Invariants

Text extraction handles string or block content and ignores non-text blocks.
Trace payloads describe observed events only; no chain-of-thought is
synthesized. Credential redaction occurs later in `Trace.record`, before
SQLite insertion. Large result clipping also limits unrelated repository
content copied into traces.

## Collaboration and lifecycle

Both agent roles install this adapter when a session starts and detach on
disposal. `coderEvents.ts` independently maps a smaller UI stream; changing
trace verbosity must not change webview protocol. Verify exported traces
against real Pi events, especially optional usage and provider differences.
