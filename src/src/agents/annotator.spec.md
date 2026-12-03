# Annotator session runner

Parent: [Agents module](../agents.md)
Source: [annotator.ts](annotator.ts)

## Responsibility

`annotator.ts` creates one independent, short-lived Pi session per job,
builds its immutable numbered task, traces observable events, and disposes
the session. It does not schedule jobs or publish mappings itself.

## Session contract

`createAnnotatorRunner` reads `prompts/annotator.md` once and returns the
queue-facing async runner. At job start it resolves the current Annotator
model/thinking settings, disables extensions, skills, prompt templates,
themes, and context files, and uses an in-memory Pi session. Available tools
are exactly read/grep/find/ls plus job-bound annotate/finish_annotations.
No Coder history or ordinary workspace agent instructions are inherited.

## Task and lifecycle invariants

`buildTask` includes 1-based numbered source/spec snapshots, nearest-first
parent contents, hierarchy problems, and an explicit fresh-snapshot notice
for automatic retries. Live files may be inspected read-only for context,
but ranges are validated against supplied snapshots. Worker names are
monotonic within the host; model identity is captured after creation.

Sessions are registered in `live` only after creation, always untraced and
disposed in `finally`, and collectively disposed at extension shutdown.
Session error messages become runner failures for `job.ts` to record.

## Collaboration and verification

`JobContext` owns writes/freshness; `pi.ts` owns model resolution; `piTrace`
owns event translation. The allowlist is a capability restriction, not an
OS sandbox. Real provider behavior is covered by `smoke.js`; unit job tests
use a scripted runner rather than simulating this Pi session.
