# VS Code extension integration suite

Parent: [Verification suites](../testing.md)
Source: [suite.ts](suite.ts)

## Responsibility

`test/integration/suite.ts` is the real extension-host entry point for
behaviors Node unit tests cannot cover: activation, contributed views,
runtime imports, configuration errors, SQLite creation, and pair layout.

## Coverage and flow

`run()` activates `spec-scope.spec-scope`, verifies the workspace database
and key commands exist, and opens all three secondary-sidebar containers.
It dynamically imports the ESM Pi SDK in Electron, then invokes annotation
with the fixture's nonexistent provider and polls the real events table
until an actionable unknown-provider error appears. No LLM call is expected.
Finally it delegates native editor checks to `checkPairLayout` and logs one
success marker.

A local polling helper bounds asynchronous event/layout waits at 15 seconds.
The database opened for inspection is closed before pair checks.

## Invariants protected

Activation works with Node's built-in SQLite and lazy ESM Pi loading, view
containers are independently contributed, model misconfiguration fails
clearly before agent work, and production commands/layout operate in actual
VS Code rather than mocks.

## Boundaries and collaboration

`itest.js` creates isolated VS Code state and intentional invalid settings;
`pairs.ts` owns detailed tab assertions. Real successful provider sessions
belong to `smoke.js`, not this deterministic integration suite. Any skipped
activation or error assertion would materially reduce verification coverage.
