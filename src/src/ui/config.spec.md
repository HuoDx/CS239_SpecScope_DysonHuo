# VS Code settings and model picker

Parent: [VS Code UI module](../ui.md)
Source: [config.ts](config.ts)

## Responsibility

`config.ts` reads `specScope.*` settings, resolves the workspace root, and
provides the shared Coder/Annotator model and thinking-level picker. It is
the UI boundary around Pi's credentialed model catalog.

## Contracts

- `readRole` trims independent provider/model/thinking strings for a role;
  validation and resolution are deferred to `pi.resolveRole`.
- `maxParallel` floors the configured number and clamps it to at least one,
  defaulting to two.
- `resolveRoot` uses configured `workspaceRoot`, the sole open folder, or a
  workspace-folder pick. A multi-folder choice is saved at workspace scope.
  Cancellation returns `undefined` and prevents activation.
- `pickModel` lists Pi-default plus currently credentialed models, then a
  thinking level, and writes provider/model/level to global or workspace
  scope according to existing workspace values.

## Invariants

Settings contain identifiers only, never API keys. Provider/model IDs come
from Pi, not hard-coded lists. Cancelling either picker step leaves settings
unchanged. Annotator settings are read when jobs start; Coder change policy
is implemented by `CoderAgent` and activation's configuration listener.

## Collaboration and verification

`extension.ts`, both agent factories, and Annotations view consume these
functions. `package.json` declares setting types/defaults. Invalid provider
behavior is checked in `integration/suite.ts`; picker scope and cancellation
need real VS Code verification when changed.
