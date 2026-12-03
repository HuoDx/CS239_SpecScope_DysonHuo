# Spec Graph webview script

Parent: [Webview browser assets](webviews.md)
Source: [graph.js](graph.js)

## Responsibility

`media/graph.js` draws the host-pruned spec graph with D3, supports zoom and
node navigation, and requests focus changes. It does not parse Markdown,
construct relationships, or prune the complete graph.

## Contracts

- On load it configures D3 zoom (scale 0.2–4), installs picker/refocus
  listeners, and posts `ready`.
- A host `graph` message rebuilds picker options, displays hierarchy
  problems, clones view nodes/edges for simulation, stops the previous
  simulation, and replaces the zoom layer.
- Parent and ordinary edges receive distinct classes. Nodes display a short
  filename label, hidden-neighbor count, full-path tooltip, and role/kind/
  selection styling.
- Clicking selects a node and posts `open`; Refocus posts `focus` for the
  last selected node. Picker changes directly request focus.

## Rendering invariants

Stable workspace-relative IDs key nodes and D3 links. Force simulation uses
link distance, charge, and viewport center; ticks update line endpoints and
node transforms. All labels/problems are inserted via text APIs. Simulation
positions are ephemeral and never persisted into graph data or Markdown.

## Collaboration and verification

`graphView.ts` owns messages/navigation, `prune.ts` owns view data, and
`style.css` owns native-theme visuals. Verify changes in VS Code for D3
loading under CSP, resize/zoom behavior, broken-link messages, file/module
navigation, and refocusing omitted branches.
