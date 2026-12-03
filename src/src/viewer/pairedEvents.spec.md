# Paired-view event subscriptions

Parent: [Paired viewer module](../viewer.md)
Source: [pairedEvents.ts](pairedEvents.ts)

## Responsibility

`pairedEvents.ts` connects VS Code document/editor events and shared job
changes to one `PairedView` through its public methods. It owns the refresh
debounce timer but no mapping or layout state.

## Event contracts

- Changes to either paired document schedule `refresh` after 200 ms;
  unsaved edits therefore affect trust without requiring a save.
- Visible-range changes identify the pane and pass its first visible top
  line, converted to 1-based, to `scrolled`.
- Mouse-driven selection changes pass the active selection line to `clicked`;
  keyboard selection changes deliberately do not focus mappings.
- Visible-editor changes call `paint` so newly visible panes receive current
  decorations.
- Shared job/mapping changes use the same debounced refresh path.

## Invariants and ownership

Events for unrelated documents are ignored via `sideOf`. The returned
disposable list includes timer cleanup and all VS Code subscriptions;
`PairedView.dispose` must dispose every entry. Scroll-loop suppression is
not implemented here—it belongs to `SyncController`.

## Collaboration and verification

`pairedView.ts` installs listeners after initial refresh and owns their
lifetime. `pairState.ts` recomputes state on refresh; `editorPane.ts`
repaints native editors. `viewer.test.ts` covers sync decisions, while event
registration and editor lifecycle require native VS Code integration checks.
