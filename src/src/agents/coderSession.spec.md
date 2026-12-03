# Coder session construction

Parent: [Agents module](../agents.md)
Source: [coderSession.ts](coderSession.ts)

## Responsibility

`coderSession.ts` builds the persistent Coder's Pi resource loader, layered
system prompt, model options, custom submission tool, and state-directory
guard. It does not manage turns or UI events.

## Prompt and resource contract

Pi's default coding prompt and normal resource discovery remain intact.
`coderInstructions` appends `prompts/coder.md` then `prompts/spec-rules.md`
verbatim. The default loader uses the selected workspace and Pi agent
directory, then reloads before session creation. Pi's own session manager
persists the transcript; this module creates no duplicate transcript store.

## State guard contract

`isStatePath(root, file)` recognizes absolute or root-relative string paths
inside `.spec-scope/`, including the directory itself, and rejects non-string
input. An inline extension blocks write/edit tool calls targeting that state
with an explanatory reason. Bash remains available to the Coder, so this is
a guard rail, not an OS sandbox or proof of universal enforcement.

## Session invariants

Provider/model/thinking settings are resolved before creation. The shared
Pi model runtime supplies credentials and custom endpoints. `submit_file`
is the only application-specific Coder tool. Any Pi model fallback notice is
returned to `CoderAgent` for display; secrets are never included.

## Collaboration and verification

`sync-prompts.js` maintains the packaged coder prompt copy, and
`docs.test.ts` guards prompt drift. Changes to prompt layering, tool
availability, or the guard require real-session smoke review because unit
tests do not emulate Pi resource loading.
