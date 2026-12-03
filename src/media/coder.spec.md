# Coder webview script

Parent: [Webview browser assets](webviews.md)
Source: [coder.js](coder.js)

## Responsibility

`media/coder.js` renders the compact Coder transcript and translates composer
and control interactions into host messages. It runs inside the nonce/CSP
webview created by `coderView.ts` and has no direct filesystem or Pi access.

## Contracts

- On load it acquires the VS Code API, installs DOM/message listeners, and
  posts `ready` so the host can replay buffered `CoderUiEvent` values.
- User and error events append lines; assistant deltas append to one reply
  until `assistant_end` or a tool/user event resets it.
- Tool starts create collapsible detail rows keyed by call ID; tool ends
  append clipped output, mark errors, and change the summary marker.
- Status updates model text, Stop availability, and optional notes.
- Enter sends trimmed nonempty input; Shift+Enter inserts a newline.
  Stop/New/Configure post their corresponding message types.

## Safety and state invariants

All model, tool, path, and error text enters the DOM through `textContent`,
never `innerHTML`. Tool rows persist by ID until the view is destroyed. New
assistant deltas auto-scroll; tool details remain user-collapsible. Unknown
message kinds and unmatched tool-end IDs are ignored.

## Collaboration and verification

Event field names must match `coderEvents.ts`; host commands/readiness must
match `coderView.ts`; visual classes live in `style.css`. Verify protocol or
rendering changes in the real sidebar with streaming text, parallel tool
calls, errors, stop/new session, and hidden/reshown views.
