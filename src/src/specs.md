# Specifications module

Parent: [Extension wiring](extension.spec.md)

## Intent

The specifications module understands ordinary Markdown intent: local
links, source/spec pairing, immutable revisions, Parent ancestry, and graph
relationships. It has no SQLite, Pi, queue, or VS Code dependencies.

## Entry points and file guide

- [Markdown links](specs/markdown.spec.md): parse Parent/Source/ordinary
  links and resolve safe workspace-relative targets.
- [Pairing and ancestry](specs/specs.spec.md): resolve unambiguous file
  pairs and nearest-first Parent chains with explicit problems.
- [Revision snapshots](specs/snapshot.spec.md): capture source/spec/parent
  text and SHA-256 identity, split lines, and check freshness.
- [Graph index](specs/graph.spec.md): build children, backlinks, file-wise
  classification, and hierarchy diagnostics.
- [Visual pruning](specs/prune.spec.md): deterministically select a bounded
  drawing without mutating the complete index.

## Boundary and invariants

Only line-leading Parent/Source syntax carries intent. Ambiguous pairs and
broken/cyclic ancestry are surfaced, never guessed away. Snapshot text stays
in memory; registry stores hashes only. Graph pruning is visual and never
rewrites Markdown or the index.

## Consumers and verification

`jobs` captures snapshots, `viewer` checks live revisions and resolves pairs,
and `ui` scans/displays the graph. Changes require `test/specs.test.ts` and
`test/graph.test.ts`, plus `test/jobs.test.ts` for freshness-sensitive edits.
