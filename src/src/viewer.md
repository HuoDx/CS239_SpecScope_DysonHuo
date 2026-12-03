# Paired viewer module

Parent: [Extension wiring](extension.spec.md)

## Intent

The viewer presents one spec/source pair in native VS Code editors with
paired decorations and semantic viewport synchronization. It never edits,
pads, reorders, or creates a transformed source rendering.

## Entry points and file guide

- [Layout ownership](viewer/pairLayout.spec.md): public `PairLayout`, fixed
  columns, automatic activation, and owned-tab cleanup.
- [Pair coordinator](viewer/pairedView.spec.md): load, refresh, paint, click,
  scroll, and dispose one pair.
- [State and trust](viewer/pairState.spec.md): current/stale/draft/none from
  registry rows and live source/spec/ancestry revisions.
- [Native events](viewer/pairedEvents.spec.md) and
  [status item](viewer/pairStatus.spec.md): editor/job subscriptions and
  re-annotation affordance.
- [Editor adapter](viewer/editorPane.spec.md): revealRange, decorations,
  hovers, and shared decoration disposal.
- [Paint plans](viewer/paint.spec.md): non-stacking strokes for nested maps.
- [Semantic sync](viewer/sync.spec.md): color groups, nearest anchors,
  one-to-many focus, and feedback suppression.

## Dependency direction and invariants

`viewer` depends on `registry` and `specs`; only `ui`/extension compose it.
Pure mapping, paint, and sync logic has no VS Code dependency. Unsaved edits
make old mappings provisional; line numbers are never shifted.

## Verification

Run `test/viewer.test.ts` and `test/paint.test.ts` for pure behavior and
`test/integration/pairs.ts` for real columns, cleanup, and non-mutation.
Trust changes also require job freshness tests and unsaved-editor checks.
