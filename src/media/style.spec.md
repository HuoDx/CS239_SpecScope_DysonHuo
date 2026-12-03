# Shared webview styling

Parent: [Webview browser assets](webviews.md)
Source: [style.css](style.css)

## Responsibility

`media/style.css` gives Coder and Spec Graph a restrained VS Code-native
appearance. It defines layout, transcript/tool rows, composer, graph edges
and nodes, and problem text without introducing a separate design system.

## Contracts and invariants

Colors, typography, borders, and backgrounds use VS Code theme variables;
only a graph-edge fallback gray is provided. Controls inherit native font
metrics. The Coder log reserves bottom space for a fixed composer, preserves
whitespace, clips long tool summaries, and bounds tool output scrolling.
The graph fills available height below its toolbar and distinguishes Parent
versus ordinary links, focus/selection, module nodes, and related nodes.

Styling does not encode mapping state or semantic correctness. Webview
scripts own dynamic classes; changing those classes requires coordinated
updates here and in `coder.js` or `graph.js`.

## Collaboration and verification

`webview.shell` loads this stylesheet for both views under the shared CSP.
Check changes against light/dark/high-contrast VS Code themes, narrow sidebar
widths, long paths/tool output, disabled controls, and graph selection. No
CSS in this file can access workspace files or alter native source editors.
