# Native pair-layout integration checks

Parent: [Verification suites](../testing.md)
Source: [pairs.ts](pairs.ts)

## Responsibility

`test/integration/pairs.ts` checks real VS Code editor columns, tab cleanup,
and source non-mutation for the paired view. It is invoked by the extension
host suite, not by the ordinary Node unit-test runner.

## Coverage and flow

The check closes all editors, opens `a.spec.md` through Spec Scope, and waits
for exactly spec in column One/source in column Two. It confirms source view
column, clean document state, and byte-for-byte unchanged text. It then
focuses column Two and opens `b.spec.md` as an Explorer-like activation,
requiring the second pair to replace the first without another split.
Finally it closes the spec group and waits for the owned source tab to close.

`layout` snapshots basename arrays from real text tab groups; `settle` polls
with a 15-second timeout and reports actual/expected layout.

## Invariants protected

Pairing uses native editors, opening a new pair does not accumulate columns,
activation from the source column still normalizes layout, and source text
is never modified for alignment or decoration.

## Boundaries and collaboration

`PairLayout`, automatic activation, and tab ownership are under test.
Decorative colors, scroll sync, unsaved freshness, and module-spec behavior
need additional checks. `itest.js` supplies fixtures and launches this suite.
