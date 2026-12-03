# Paint planning unit tests

Parent: [Verification suites](testing.md)
Source: [paint.test.ts](paint.test.ts)

## Responsibility

`paint.test.ts` protects readable decoration plans for nested and one-to-many
mappings. Its fixture reproduces eleven sentence-level spec mappings over
nested code ranges that previously made layered colors unreadable.

## Coverage

The suite checks at most one fill and one gutter bar per line on both sides;
innermost fills and outermost bars for nested code; unmapped gaps; distinct
per-line spec colors; consecutive stroke merging and gap splitting; and
innermost mapping selection when clicking nested code.

Assertions inspect stroke IDs/ranges/kinds and color groups directly. This
makes visual precedence deterministic without requiring VS Code decoration
objects or screenshots.

## Invariants protected

Overlapping mappings never stack arbitrary translucent fills, spec source
lines retain individual correspondences, and stroke merging does not bridge
unmapped lines. Scroll nearest-anchor and loop suppression are intentionally
covered in `viewer.test.ts`, not duplicated here.

## Boundaries and collaboration

`paint.ts` and `sync.ts` are pure production modules. `editorPane.ts` owns
actual native decoration appearance, provisional styles, and hover text;
those need real editor inspection. Update fixtures when paint precedence or
mapping shape changes, then run full unit and integration verification.
