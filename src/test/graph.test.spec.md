# Spec graph unit tests

Parent: [Verification suites](testing.md)
Source: [graph.test.ts](graph.test.ts)

## Responsibility

`graph.test.ts` verifies pure graph indexing and deterministic visual-only
pruning over a fixed hierarchy with ordinary links, deep descendants,
backlinks, and a broken Parent. No filesystem or VS Code API is involved.

## Coverage

The suite asserts:

- valid Parent links produce sorted children and ordinary links produce
  backlinks, broken parents are diagnosed, and the busiest root is default;
- pruning retains the focus's complete ancestor chain, honors descendant
  depth, marks file-wise nodes, and counts omitted neighbors;
- cross-reference edges do not duplicate an existing Parent backbone pair;
- repeated pruning with the same budget is deeply equal, respects the node
  budget, and leaves the complete index untouched.

Fixtures are built through production `parseLinks` and `toSpecDoc`, so tests
cover parser-to-index integration rather than hand-crafted graph edges.

## Boundaries and verification

D3 layout, webview messages, filesystem scanning, and navigation belong to
integration/manual checks. Cycle diagnostics are more directly exercised in
`specs.test.ts`; new graph cycle/pruning cases should be added here when
selection behavior changes. Run with `npm test` alongside Markdown pairing.
