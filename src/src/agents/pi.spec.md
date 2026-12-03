# Pi runtime and role resolution

Parent: [Agents module](../agents.md)
Source: [pi.ts](pi.ts)

## Responsibility

`pi.ts` is the only adapter for loading the ESM-only Pi SDK, sharing its
model runtime, resolving role configuration, and naming active models. It
contains no Coder/Annotator session policy or VS Code UI dependency.

## Contracts

- `loadPi` and `modelRuntime` lazily memoize one SDK import and one
  `ModelRuntime`, reusing Pi's provider catalog, custom endpoints, and
  credential resolution.
- `resolveRole(role, name)` validates an optional thinking level, resolves
  provider/model, checks current credential availability, and returns values
  suitable for `createAgentSession`.
- Empty provider and model together select Pi's default. Supplying only one
  is a `ConfigError`; unknown providers/models and unavailable credentials
  produce actionable messages with known identifiers where available.
- `modelLabel` formats `provider/id`, or `(no model)` when absent.

## Invariants

Provider/model IDs are never hard-coded. Secrets are neither accepted in
role settings nor logged here. Thinking levels are restricted to Pi's
supported list; Pi remains responsible for model-specific clamping. Failed
resolution prevents session construction rather than silently substituting
an arbitrary configured model.

## Collaboration and lifecycle

`config.ts` gathers settings, `coderSession.ts` and `annotator.ts` consume
resolved options, and `coder.ts` uses labels for status. The lazy dynamic
import is required because the extension is CommonJS. Runtime loading and
configuration errors are verified in `test/integration/suite.ts`.
