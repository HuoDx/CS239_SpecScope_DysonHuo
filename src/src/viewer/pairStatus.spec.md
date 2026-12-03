# Pair status bar item

Parent: [Paired viewer module](../viewer.md)
Source: [pairStatus.ts](pairStatus.ts)

## Responsibility

`pairStatus.ts` presents one native status-bar item summarizing the visible
pair's mapping trust and offering re-annotation when a source exists. It
contains no state selection or job execution logic.

## Contract

`show(model)` selects an icon for current/stale/draft/none, displays the
status, and uses `PairState.detail` as tooltip. When `sourcePath` exists,
clicking invokes `specScope.annotateFile` with that source; module specs and
pair errors have no command. Repeated `show` calls update the same item.

## Invariants and lifecycle

Status wording and icon reflect the supplied model rather than independent
SQLite reads. Draft/stale presentation is informational; decoration style is
owned by `EditorPane`. `dispose` releases the VS Code item and is called with
the owning `PairedView`.

## Collaboration and verification

`pairState.ts` computes status/detail, `pairedView.ts` calls show after every
refresh, and `commands.ts` handles the annotation command. Changes to command
arguments or status semantics require joint verification with those modules;
visual behavior is checked in a running extension host.
