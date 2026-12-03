# VS Code UI module

Parent: [Extension wiring](extension.spec.md)

## Intent

The UI module contains sidebar hosts, commands, settings, and shared webview
infrastructure. It adapts VS Code interactions to public services; business
rules remain in `jobs`, `registry`, `specs`, `agents`, and `viewer`.

## Entry points and file guide

- [Commands](ui/commands.spec.md): annotation/retry, pair opening, model
  configuration, and trace save flow.
- [Settings](ui/config.spec.md): role settings, concurrency, workspace root,
  and credentialed model pickers.
- [Annotations view](ui/annotationsView.spec.md): native tree over real queue
  and registry state.
- [Coder view](ui/coderView.spec.md): webview host, readiness, and backlog.
- [Graph view](ui/graphView.spec.md): Markdown scanning, focus, rescan, and
  navigation.
- [Webview shell](ui/webview.spec.md): resource roots, themed HTML, and CSP.
- [Browser assets](../media/webviews.md): Coder rendering, D3 drawing, and
  shared styling hosted by this module.

## Dependency direction and ownership

`ui` may import every module's public entry point; lower modules never import
`ui`. Extension activation owns registration and shared change events.
Webview scripts communicate only through the documented message protocols.
This module does not store a duplicate agent transcript or job registry.

## Verification

Pure state is tested in its owning module. Use `test/integration/suite.ts`
for activation/runtime errors and real VS Code checks for picker, webview,
message, CSP, theme, and navigation changes.
