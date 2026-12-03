# Agents module

Parent: [Extension wiring](extension.spec.md)

## Intent

The agents module hosts the two Pi roles and their application tools. The
Coder is persistent; Annotators are independent and short-lived. Pi owns
model catalogs, credentials, sessions, and transcripts.

## Entry points and file guide

- [Coder lifecycle](agents/coder.spec.md) and
  [session construction](agents/coderSession.spec.md): prompts, streaming,
  settings, resource layering, and persistent Pi ownership.
- [Coder UI events](agents/coderEvents.spec.md): compact host-to-webview
  event mapping.
- [Annotator runner](agents/annotator.spec.md): isolated read-only sessions
  and immutable numbered tasks.
- [Application tools](agents/tools.spec.md): `submit_file`, `annotate`, and
  `finish_annotations` adapters.
- [Pi runtime](agents/pi.spec.md): lazy ESM loading, shared model runtime,
  and per-role model resolution.
- [Pi trace adapter](agents/piTrace.spec.md): observable session events
  without private reasoning.

## Dependency direction and boundaries

`agents` depends on `jobs`, `registry`, and `specs`; those modules never
construct Pi sessions. `ui/config` also uses `agents/pi` for the credentialed
model picker. Tool handlers delegate business policy to their bound job or
service. Annotator allowlists and Coder state guards are application
mechanics, not OS sandboxes.

## Verification

Unit suites use scripted runners for deterministic job behavior. Session,
prompt, tool serialization, and provider changes require `scripts/smoke.js`;
runtime/configuration failures are covered by `test/integration/suite.ts`.
