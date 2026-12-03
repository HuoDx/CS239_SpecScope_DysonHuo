# Spec/source editor layout

Parent: [Paired viewer module](../viewer.md)
Source: [pairLayout.ts](pairLayout.ts)

## Responsibility

`pairLayout.ts` owns which single spec/source pair is on screen and the tabs
it opened. It places specs in column One and sources in column Two, responds
to spec activation, and cleans up replaced/closed pairs without editing text.

## Contracts

- `open(spec)` creates/reuses a `PairedView`, places its documents in explicit
  columns, closes obsolete layout-owned tabs and duplicate spec tabs, then
  paints. A busy guard ignores reentrant opens.
- Activating a workspace file-wise `.spec.md` automatically opens/repositions
  its pair. Module/root Markdown does not trigger auto-pairing.
- Closing the shown spec disposes the view and closes the source tab if the
  layout owned it.
- `dispose` removes editor/tab subscriptions and the current view, not user
  documents.

## Tab ownership invariants

Only tabs opened by this layout, plus duplicate spec tabs outside column One,
are candidates for automatic close. Dirty tabs are never closed. Existing
user source tabs are reused without becoming owned. Explicit columns avoid
unbounded `Beside` splits; a new pair replaces the previous one.

## Collaboration and verification

`pairedView.ts` resolves whether a source exists and owns decorations/events;
`specs.ts` supplies suffix classification. `integration/pairs.ts` verifies
initial columns, replacement after opening from the source column, closing
the pair, and byte-for-byte source non-mutation in real VS Code.
