# Spec graph index

Parent: [Specifications module](../specs.md)
Source: [graph.ts](graph.ts)

## Responsibility

`graph.ts` turns parsed Markdown documents into a pure, deterministic index
of explicit Parent hierarchy, ordinary forward references, backlinks, and
hierarchy problems. It neither scans files nor decides visual pruning.

## Contracts

- `toSpecDoc(path, links)` keeps the first Parent target/raw target and
  deduplicated, sorted local Markdown cross-references. Self-links are
  omitted; Source links are pairing metadata, not graph references.
- `buildIndex` stores documents by workspace-relative path, valid
  parent-to-children lists, target-to-source backlinks, and diagnostics for
  broken Parent links and cycles.
- `ancestorsOf` returns valid ancestors nearest first and identifies the
  repeated node when a cycle is encountered.
- `defaultFocus` chooses the root with most direct children, breaking ties
  lexically, or the first path when no root exists.
- `isFileWise` recognizes `.spec.md`; graph opening uses this distinction.

## Invariants

Only explicit Parent links create children/ancestors. Children and backlink
lists are sorted; indexing does not mutate input documents or Markdown.
Missing external/out-of-workspace targets are excluded from edges, while a
declared but unresolved Parent remains visible as a problem.

## Collaboration and verification

`graphView.ts` supplies parsed workspace docs and displays `problems`;
`prune.ts` consumes the complete index without modifying it. `graph.test.ts`
covers hierarchy, backlinks, default focus, and broken links; cycle behavior
is also exercised by `specs.test.ts` for snapshot ancestry.
