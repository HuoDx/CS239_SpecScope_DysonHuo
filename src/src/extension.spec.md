# Extension composition root


Source: [extension.ts](extension.ts)

## Responsibility

`extension.ts` composes the application for one workspace. It opens the
registry and trace run, recovers interrupted jobs, constructs the job service
and Pi roles, registers UI and paired viewing, and owns shutdown ordering.
It deliberately contains no annotation, persistence, graph, or editor policy.

## Navigate by responsibility

Follow a module spec to its contained file specs. These are architectural
module documents, not runtime barrel files; imports still name concrete
entry points.

| Module | Owns | May depend on |
| --- | --- | --- |
| [Specifications](specs.md) | Markdown intent, pairing, snapshots, graph | no application module |
| [Registry](registry.md) | SQLite schema, job/mapping writes, reads, traces | Specifications |
| [Jobs](jobs.md) | submission, queue, execution, validation, retries | Registry, Specifications |
| [Agents](agents.md) | Pi runtime, Coder, Annotators, application tools | Jobs, Registry, Specifications |
| [Viewer](viewer.md) | native pair layout, trust, paint, semantic sync | Registry, Specifications |
| [VS Code UI](ui.md) | views, commands, settings, webview hosts | all module entry points |

Supporting navigation: [browser assets](../media/webviews.md),
[verification scripts](../scripts/verification.md), and
[test suites](../test/testing.md). File specs use their module spec as
`Parent:`; the extension spec is no longer a flat index of implementation
files.

## End-to-end control flow

1. [Coder](agents/coder.spec.md) sends `submit_file` to
   [JobService](jobs/jobs.spec.md).
2. Jobs captures a [snapshot](specs/snapshot.spec.md), records the desired
   revision through the [registry](registry/store.spec.md), and enqueues
   without awaiting an Annotator.
3. The queue executes one job; an [Annotator](agents/annotator.spec.md)
   writes draft mappings immediately and finishes. Publication requires
   latest desired identity plus a fresh source/spec/ancestry hash.
4. Shared change events refresh the [Annotations view](ui/annotationsView.spec.md)
   and [paired viewer](viewer/pairedView.spec.md), which reread authoritative
   state rather than receiving a second event-bus model.
5. The [Spec Graph](ui/graphView.spec.md) reads the specifications module's
   index and opens either a paired file spec or ordinary module Markdown.

## Ownership and lifecycle

One `DatabaseSync` belongs to the extension host. One trace run brackets
activation; absence of `run_end` makes export incomplete. Shutdown disposes
Coder, Annotators, and decorations, records `run_end`, then closes SQLite.
Queued/running work abandoned by shutdown becomes `interrupted` next start.

## Change guide

New production behavior belongs in the narrowest module above. Add settings
in `package.json` and [UI configuration](ui/config.spec.md); register views
and commands here or in their UI adapters. Preserve dependency direction:
lower modules never import UI or the composition root, and no barrel files
are introduced merely to conceal cross-module coupling.
