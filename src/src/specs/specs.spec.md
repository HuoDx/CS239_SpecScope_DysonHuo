# Source/spec pairing and ancestry

Parent: [Specifications module](../specs.md)
Source: [specs.ts](specs.ts)

## Responsibility

`specs.ts` resolves file-wise source/spec pairs and follows explicit
`Parent:` links. It reads workspace files and reports ambiguity rather than
guessing. Ordinary links never create source pairs or hierarchy.

## Pairing contracts

- Paths are workspace-relative POSIX strings; `readText` reads UTF-8 and
  removes one leading BOM to match VS Code document text.
- `specForSource` first considers sibling specs with an explicit `Source:`
  link to the source. Otherwise it accepts exactly one of `stem.spec.md` or
  `filename.ext.spec.md`, provided its Source link does not contradict it.
- `sourceForSpec` honors a valid explicit Source link. Without one, it finds
  a unique sibling with the spec stem, allowing one source extension but not
  compound names such as `lex.test.ts` for `lex.spec.md`.
- A non-`.spec.md` document without Source is a module/root spec and returns
  no source. Broken links, zero matches where required, and multiple matches
  produce `PairError` with a user/model-facing explanation.

## Ancestry invariants

`ancestry` returns valid ancestors nearest first with their content. It
stops at a missing parent, records broken targets and cycles in `problems`,
and never loops indefinitely. Only the first parsed Parent link per document
is followed; link parsing/resolution belongs to `markdown.ts`.

## Collaboration and verification

Submission, graph navigation, and the paired view share these rules. Pairing
changes require updates to both directions and `specs.test.ts`; snapshot
consumers must also verify stale-revision behavior. Do not add heuristic
cross-directory pairing without an explicit product contract.
