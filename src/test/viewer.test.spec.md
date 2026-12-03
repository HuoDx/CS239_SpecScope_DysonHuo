# Semantic viewer unit tests

Parent: [Verification suites](testing.md)
Source: [viewer.test.ts](viewer.test.ts)

## Responsibility

`viewer.test.ts` verifies mapping grouping, nearest-anchor scroll behavior,
feedback suppression, one-to-many focus priority, and the controller's
structural non-mutation boundary using pure recording panes.

## Coverage

The fixture contains two code ranges for one spec range plus an out-of-order
third mapping. Tests assert shared color groups; scrolling reveals the
nearest partner range and avoids duplicate reveals; an echo scroll from the
revealed pane is muted until the fake clock advances; and focused mappings
win subsequent one-to-many scroll ties.

Pane proxies expose only `calls` and `reveal` and throw on any other property
access. This enforces that `SyncController` cannot edit, inspect, pad, or
transform documents through its interface.

## Invariants protected

Navigation is semantic rather than proportional, original line ordering is
irrelevant to range correctness, and feedback-loop prevention does not block
later intentional scrolls after the mute interval. Active priority is not
inferred from color alone.

## Boundaries and collaboration

`sync.ts` is under test; nested painting has `paint.test.ts`, and actual
TextEditor reveal/decorations/layout need native integration. Changes to
nearest/tie/mute semantics should be captured here first, then checked with
real scrolling to detect VS Code event nuances.
