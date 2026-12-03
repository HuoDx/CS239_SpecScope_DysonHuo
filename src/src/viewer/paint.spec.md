# Mapping paint plans

Parent: [Paired viewer module](../viewer.md)
Source: [paint.ts](paint.ts)

## Responsibility

`paint.ts` converts semantic mappings into non-overlapping visual strokes
for one side of a pair. It is pure and independent of VS Code decoration
APIs, allowing nested mappings to remain legible without stacked opacity.

## Contract

`paintPlan(maps, side)` examines each mapped line. The innermost covering
mapping (shortest span, then later start, then lower ID) supplies at most
one fill. If another mapping also covers that line, the outermost supplies
at most one gutter bar. Consecutive lines with the same mapping/kind merge
into one inclusive `Stroke`; gaps split runs.

Each stroke carries mapping ID, color group, kind, and 1-based start/end.
Unmapped lines produce nothing. Input mappings are not modified, and output
is ordered by discovery along increasing lines.

## Invariants

A line never receives multiple fills or bars, even with arbitrary nesting
and one-to-many relationships. Colors represent correspondence groups, not
validity. Choosing inner/outer visuals does not change mapping selection for
scrolling or clicking, which remains `sync.ts`'s responsibility.

## Collaboration and verification

`pairedView.ts` computes spec/code plans and passes them to `EditorPane`.
`sync.span` defines side-specific ranges. `paint.test.ts` covers nested and
out-of-order real-world mappings, per-line uniqueness, run merging/splitting,
plain gaps, and innermost click interaction.
