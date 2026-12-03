# Annotation range validation

Parent: [Jobs module](../jobs.md)
Source: [ranges.ts](ranges.ts)

## Responsibility

`ranges.ts` validates Annotator-supplied ranges against immutable snapshot
line counts. It returns recoverable, model-facing error text and performs no
storage or tool protocol work.

## Contract

`validateRange(mapping, specLines, codeLines)` returns `undefined` only when:

- all four endpoints are positive integers (1-based);
- each start is no greater than its inclusive end;
- spec/code ends fit their respective snapshot lengths; and
- an optional note is a string no longer than `MAX_NOTE` (500 characters).

The first problem is returned as a message naming the field, received value
where useful, and valid bounds. Empty-string notes are accepted. Semantic
correctness is not checked here; this function checks shape and bounds only.

## Invariants and collaboration

Validation never clamps, shifts, or repairs a range. TypeBox schemas in
`tools.ts` provide an outer contract, but `JobContext.annotate` always calls
this function before `store.insertMapping`, so direct/test callers receive
the same protection. `snapshot.splitLines` defines the line counts.

## Verification

`jobs.test.ts` exercises zero, reversed, and out-of-snapshot ranges through
the real job context and confirms no rows are inserted. Note-type/length or
code-side boundary changes should add direct cases there or a focused suite.
