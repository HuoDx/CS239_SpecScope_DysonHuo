# Spec Graph webview host

Parent: [VS Code UI module](../ui.md)
Source: [graphView.ts](graphView.ts)

## Responsibility

`graphView.ts` scans workspace Markdown, builds the pure graph index, chooses
focus, prunes a drawing, and mediates navigation with the D3 webview. It is
read-only and owns debounced rescans.

## Contracts

- `resolveWebviewView` installs the picker/refocus/problems/SVG shell and
  loads vendored D3 plus `media/graph.js` through the shared CSP helper.
- Webview messages are `ready`, `focus` with path, and `open` with path.
  Host graph messages contain all sorted spec paths and one pruned view.
- `invalidate()` debounces Markdown watcher events for 300 ms. A rescan uses
  `findFiles`, excluding dependencies, VCS/runtime state, and build output.
- Existing focus survives rescan only if its document still exists;
  otherwise `defaultFocus` selects a replacement.

## Navigation invariants

`openSpec` opens `.spec.md` through the paired-view command and all other
Markdown through ordinary `vscode.open`. Graph scanning/indexing never edits
Markdown. Broken Parent links and cycles remain in the pruned view's problem
list rather than being silently repaired.

## Collaboration and verification

`markdown.ts` parses links, `graph.ts` owns complete relationships,
`prune.ts` owns visual selection, and `media/graph.js` owns force layout.
`graph.test.ts` verifies data behavior; message/navigation changes need real
VS Code checks. Rescan errors currently reject the async operation and should
be handled deliberately if filesystem error UX is changed.
