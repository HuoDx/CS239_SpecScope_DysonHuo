# Persistent Coder agent

Parent: [Agents module](../agents.md)
Source: [coder.ts](coder.ts)

## Responsibility

`coder.ts` owns the long-lived Coder session behind the sidebar. It lazily
creates Pi sessions, forwards prompts, streams UI events, traces sessions,
and handles stop/new-session/settings lifecycle without keeping a transcript.

## Contracts

- `prompt(text)` emits the user event, ensures a session, and either starts
  a normal prompt or steers an active streaming run. Configuration/session
  errors become UI error events rather than unhandled rejections.
- `stop` aborts the existing session; it does not create one.
- `newSession` disposes the current session and announces that the next
  message starts fresh. Pi owns persisted conversation state.
- `settingsChanged` resolves and applies model/thinking changes when idle,
  or defers them until `agent_settled` during streaming.
- `dispose` detaches subscribers and asynchronously disposes any session,
  tolerating session-creation failure.

## Invariants

Only one session promise is cached at a time. UI status reflects the actual
session model and streaming state. Pending model changes are applied after
the turn, not by mutating an active run. Event mapping and trace mapping are
independent subscriptions.

## Collaboration and lifecycle

`coderSession.ts` constructs resources/tools; `coderEvents.ts` reduces Pi
events for the webview; `piTrace.ts` records observability; `CoderView`
receives the compact event stream. `extension.ts` disposes Coder before
Annotators and the database. Real session behavior is exercised by `smoke.js`.
