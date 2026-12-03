# Headless real-agent smoke run

Parent: [Developer verification scripts](verification.md)
Source: [smoke.js](smoke.js)

## Responsibility

`scripts/smoke.js` runs the real Coder → submission → concurrent Annotator →
SQLite → JSONL pipeline without VS Code. It uses compiled production modules,
real Pi models/credentials, and a small generated workspace; it is not a fake
agent test.

## Contract

Usage requires an empty/workspace directory and trace output path. Optional
`SMOKE_CODER` and `SMOKE_ANNOTATOR` values are `provider/model`; omitted values
use Pi defaults. The script builds a job service with K=2, a persistent Coder,
and transient Annotators, then asks Coder to create app/stack/ring specs and
implementations and submit both source pairs.

After the Coder turn it disposes that session, polls until active and pending
queues are empty (10-minute deadline), records run end, prints job/mapping
outcomes, exports the run, and closes SQLite. Usage, timeout, or top-level
failure exits nonzero.

## Invariants

Actual tool calls insert mappings during execution; no mapping JSON is
synthesized by the script. Models receive their normal role prompts/tools.
The task forbids tests/memory writes only to keep the demo small. This is a
smoke harness, not deterministic unit coverage or a credential store.

## Collaboration and verification

Run `npm run compile` first. Inspect terminal states and exported JSONL for
handoffs, worker/model identities, direct writes, and publication. Provider
availability and model behavior are external variables; failures should not
be hidden by treating them as successful annotations.
