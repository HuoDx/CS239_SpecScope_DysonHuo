# Coder webview host

Parent: [VS Code UI module](../ui.md)
Source: [coderView.ts](coderView.ts)

## Responsibility

`coderView.ts` owns the Coder sidebar webview on the extension-host side. It
builds the narrow transcript shell, buffers events until the script is ready,
and routes user controls to `CoderAgent` or settings commands.

## Message contract

Webview to host messages are `ready`, `prompt` with nonempty text, `stop`,
`new`, and `configure`. Host to webview messages are `CoderUiEvent` values
defined in `coderEvents.ts`. Prompt/stop operations are asynchronous and
fire-and-forget at this boundary; `CoderAgent` reports errors as UI events.

## Lifecycle invariants

Before initial `ready`, or after view disposal, `post` appends to a backlog.
On ready, buffered events are replayed in order and removed. A resolved view
has scripts enabled and resource roots restricted by `webview.ts`; activation
uses `retainContextWhenHidden` to preserve its DOM. Disposal clears the view
and ready flag so later events buffer rather than target a dead webview.

## Collaboration and security

`webview.shell` supplies nonce-based CSP and themed CSS. The inline body
defines only stable element IDs and controls; `media/coder.js` owns rendering
and posts `ready`. Agent assignment occurs in `extension.ts`. Changes to
message fields, element IDs, or readiness require joint host/script edits
and real sidebar verification.
