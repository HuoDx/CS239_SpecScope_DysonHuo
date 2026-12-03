# VS Code command adapters

Parent: [VS Code UI module](../ui.md)
Source: [commands.ts](commands.ts)

## Responsibility

`commands.ts` registers thin adapters between VS Code commands and the job,
pairing, model-picker, and trace services. It gathers UI targets, reports
errors, and performs trace file selection/writing without adding job policy.

## Contracts

Registered commands cover trace export, independent role configuration,
job retry, current-file annotation, opening a spec pair, and opening a pair
from a source path. Annotation accepts source or spec paths and reports the
actual queued/running/unchanged result in a transient status message. Retry
extracts a source only from an Annotations job node.

## Trace export flow

The exporter lists stored runs, automatically selects a sole run or asks
which run to export, and annotates the active run with current active/queued
counts. It proposes `.spec-scope/traces/trace-<timestamp>.jsonl`, honors save
dialog cancellation, writes `exportRun` output, and offers to open the file.
An empty registry produces an informational message.

## Invariants and errors

Commands delegate pairing, freshness, publication, and redaction to their
owners. User-facing submission/pairing errors are shown, not swallowed.
Trace completeness describes actual queue/run state at export time. No
command writes semantic mappings directly.

## Collaboration and verification

`extension.ts` registers returned disposables; `annotationsView.ts` supplies
tree nodes; `pairLayout.ts` owns editor placement. Activation/registration
is checked by `integration/suite.ts`; export contents additionally need a
real JSONL trace check when changed.
