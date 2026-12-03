# Semantic pairing and scroll sync

Parent: [Paired viewer module](../viewer.md)
Source: [sync.ts](sync.ts)

## Responsibility

`sync.ts` owns mapping shape/color grouping, nearest-anchor selection,
focused mapping priority, and bidirectional viewport synchronization. Its
`Pane` interface exposes only reveal, structurally preventing document edits.

## Contracts

- `groupMappings` converts database rows to camel-case mappings and assigns
  one sequential color group per distinct spec range, in input/spec order.
  Multiple code ranges for one spec range therefore share a color.
- `span` and `nearest` operate on inclusive 1-based lines. Nearest distance
  is zero inside a range; ties prefer the active mapping, then earlier start.
- `SyncController.scrolled(side, topLine)` reveals the partner range of the
  nearest mapping, never a proportional offset.
- `focus(side, line)` selects a containing mapping, preferring the active one
  and otherwise the innermost, reveals its partner, and returns it for paint.

## Feedback invariants

After revealing a target pane, that pane's scroll events are muted for 400 ms
by default. Re-revealing the currently aligned mapping is skipped. New mapping
sets clear alignment and clear active focus if its ID disappeared. Out-of-
order and one-to-many mappings retain original document order.

## Collaboration and verification

`EditorPane` implements reveal with native `revealRange`; `pairedView.ts`
feeds editor events and focused decorations. `viewer.test.ts` uses restricted
proxy panes to verify non-mutation, semantic navigation, echo suppression,
grouping, and active one-to-many priority.
