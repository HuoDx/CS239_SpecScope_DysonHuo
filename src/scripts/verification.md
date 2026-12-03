# Developer verification scripts

Parent: [Extension wiring](../src/extension.spec.md)

## Intent

Scripts are explicit developer entry points, not production runtime modules.
They preserve prompts, enforce structural limits, and launch real headless
or VS Code verification against compiled output.

## Script guide

- [Prompt sync](sync-prompts.spec.md): copy authoritative Coder instructions
  before compilation.
- [Structural limits](check-limits.spec.md): line/file/function limits across
  source, tests, assets, and scripts.
- [Headless smoke](smoke.spec.md): real Coder and K Annotators, SQLite rows,
  and JSONL export without VS Code.
- [VS Code integration launcher](itest.spec.md): isolated desktop profile,
  fixtures, extension-host suite, and native pair checks.

## Contracts and boundaries

`npm run compile` runs prompt sync and TypeScript; `npm test` then runs unit
suites. `npm run lint:limits` checks structure. Smoke requires real Pi
credentials and is not deterministic unit coverage. Integration requires a
desktop VS Code executable. Scripts may create temporary/runtime state but
never define production policy.

## Change protocol

Compiled import paths must follow production moves. After path or lifecycle
changes, run unit/structural checks and the applicable real harness. See
[test suites](../test/testing.md) for assertion ownership.
