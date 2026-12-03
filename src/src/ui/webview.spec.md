# Shared webview HTML shell

Parent: [VS Code UI module](../ui.md)
Source: [webview.ts](webview.ts)

## Responsibility

`webview.ts` builds the common themed HTML document and local resource/CSP
policy for Coder and Spec Graph. It does not implement either view's message
protocol or rendering behavior.

## Contracts

- `webviewRoots(ext)` permits only extension `media/` and vendored D3's
  `dist/` directory as local resource roots.
- `shell(webview, ext, scripts, body)` returns a complete HTML page with the
  shared stylesheet and extension-relative script URLs converted through
  `asWebviewUri`.
- Every invocation generates a fresh 128-bit random nonce and applies it to
  every script tag.

## Security invariants

CSP defaults to no resources; scripts require the per-page nonce, images are
limited to the webview origin/data URIs, and fonts/styles use VS Code webview
sources. Inline styling is allowed because static HTML and CSS use it, but
untrusted Markdown/tool text must still be inserted with `textContent`, never
HTML. No remote script, HTTP service, or eval exception is enabled.

## Collaboration and verification

`coderView.ts` and `graphView.ts` supply trusted static body markup and the
script list. Their JavaScript handles untrusted event text. CSP/resource or
body changes require testing both webviews in VS Code, including D3 loading,
theme variables, and absence of unauthorised resource requests.
