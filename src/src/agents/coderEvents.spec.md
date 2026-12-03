# Coder UI event protocol

Parent: [Agents module](../agents.md)
Source: [coderEvents.ts](coderEvents.ts)

## Responsibility

`coderEvents.ts` reduces Pi session events to the compact serializable
protocol consumed by `media/coder.js`. It is a pure mapping layer and does
not render, trace, or mutate agent state.

## Contract

`CoderUiEvent` supports status, user text, assistant deltas/end, tool
start/end, and errors. `toUiEvent` returns `undefined` for irrelevant Pi
events and otherwise maps:

- assistant `text_delta` message updates to `delta`;
- assistant message ends to `assistant_end`;
- tool execution starts to ID/name/JSON arguments; and
- tool execution ends to ID, error flag, and concatenated text blocks.

Tool result text is clipped to 2000 characters for the collapsed webview
row. Status/user/error events originate in `CoderAgent`, not this mapper.
`SessionEvent` is derived from Pi's subscription signature to avoid a
parallel, drifting event definition.

## Invariants

UI events contain plain data and no VS Code/Pi object references. Partial
assistant messages are delimited by `assistant_end`; non-text updates are
ignored. Trace clipping and content selection are separate in `piTrace.ts`.

## Collaboration and verification

`CoderAgent` emits mapped events through `CoderView.post`; `media/coder.js`
must handle every `kind` and insert all text safely. Changes to event names
or fields require coordinated host/webview edits and real sidebar testing.
