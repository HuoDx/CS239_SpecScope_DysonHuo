# Webview browser assets

Parent: [VS Code UI module](../src/ui.md)

## Intent

These browser-side assets implement only rendering and user interaction for
the two script-enabled sidebars. Extension-host modules own workspace access,
Pi agents, graph construction, and navigation commands.

## Asset guide

- [Coder script](coder.spec.md): streaming transcript, collapsible tools,
  composer, controls, and host readiness.
- [Graph script](graph.spec.md): D3 force drawing, zoom, selection, opening,
  and refocus requests.
- [Shared styles](style.spec.md): VS Code theme variables and compact layout
  for both webviews.

## Boundary and invariants

Assets run under the CSP/resource roots supplied by `ui/webview.ts` and use
`acquireVsCodeApi` messages as their only application interface. Untrusted
text is inserted with text APIs, never HTML. Browser assets cannot directly
read workspace files, access SQLite, or mutate native source editors.

## Joint verification

Message fields and element IDs must change together with `ui/coderView.ts`
or `ui/graphView.ts`. Verify real sidebar streaming, tool errors, graph
navigation/refocus, CSP loading, narrow layouts, and VS Code themes.
