# Deterministic graph pruning

Parent: [Specifications module](../specs.md)
Source: [prune.ts](prune.ts)

## Responsibility

`prune.ts` selects a bounded graph drawing around a focus without changing
the underlying index or Markdown. It classifies nodes, counts omitted
neighbors, and emits deduplicated display edges.

## Selection contract

Given `PruneOptions` (default depth 2, budget 60), selection proceeds in
stable order:

1. focus and its complete valid Parent ancestor chain;
2. descendants breadth-first through the requested depth; and
3. forward references then backlinks of shown nodes, sorted by path.

The node budget limits additions, not the index. Each `ViewNode` reports
its role, file/module kind, and count of unique omitted children/references.
Hierarchy problems pass through unchanged for display.

## Edge invariants

Parent edges point parent to child. Ordinary links are deduplicated as
undirected pairs and omitted when that pair already has a backbone edge.
Only edges whose endpoints are shown are emitted. Node/edge traversal is
sorted where needed so identical input and options produce identical output.

## Collaboration and verification

`graphView.ts` owns focus/refocus and sends the result to D3; hidden counts
tell users where refocusing can reveal more. `graph.test.ts` verifies depth,
ancestor retention, hidden counts, backbone deduplication, determinism,
budget, and non-mutation. Pruning is visual only and must never become a
lossy rewrite of `GraphIndex`.
