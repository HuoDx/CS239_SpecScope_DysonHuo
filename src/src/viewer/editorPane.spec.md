# Native editor pane adapter

Parent: [Paired viewer module](../viewer.md)
Source: [editorPane.ts](editorPane.ts)

## Responsibility

`editorPane.ts` adapts one visible native VS Code TextEditor to the paired
view's reveal and decoration needs. It never edits, transforms, pads, or
re-renders document content.

## Contracts

- `EditorPane.editor()` finds the visible editor whose document URI exactly
  matches the pane URI; operations become no-ops when it is not visible.
- `reveal(start, end)` validates an inclusive 1-based range against the live
  document and calls native `revealRange(..., AtTop)`.
- `decorate(strokes, maps, provisional, focus?)` replaces all Spec Scope
  decoration sets, paints fill/bar strokes, attaches mapping hover text to
  fills, and optionally outlines one focused range.
- `disposeDecorations` releases shared decoration types at shutdown.

## Visual invariants

Color groups cycle through one shared RGB palette on both sides. Current
fills are translucent solid backgrounds; provisional rows are fainter with
dashed borders. Outer mappings use generated inline-SVG gutter bars. Focus
uses the theme focus border, and hover reports both ranges plus optional
Annotator note. Colors never encode quality.

## Ownership and collaboration

Decoration types are cached by color/kind/trust and shared across panes;
clearing every known type prevents stale ornaments. `paint.ts` chooses
strokes and `pairedView.ts` chooses provisional/focus state. Range validation
clamps to actual document bounds without altering text. Native behavior is
verified through `integration/pairs.ts` and manual mapping inspection.
