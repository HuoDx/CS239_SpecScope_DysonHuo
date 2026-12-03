# Prompt synchronization script

Parent: [Developer verification scripts](verification.md)
Source: [sync-prompts.js](sync-prompts.js)

## Responsibility

`scripts/sync-prompts.js` keeps the packaged Coder engineering prompt in
sync with the repository's root `coder.md`, while allowing an extension
checkout outside that repository to use its existing packaged prompt.

## Contract

If `../coder.md` relative to the extension directory exists, it is copied
verbatim to `prompts/coder.md`. If it does not exist and the packaged target
already exists, the script succeeds without changes. If neither exists, it
prints both paths and exits 1. No other prompt files are generated.

## Invariants

The repository root file is authoritative when present. The target is an
exact copy, not a template expansion, because `coderSession.ts` appends it
verbatim after Pi's default prompt. `prompts/spec-rules.md` remains a
separate static addition and is not merged by this script.

## Collaboration and verification

`npm run compile` invokes this before TypeScript compilation, and
`docs.test.ts` verifies the copy and agent documentation when repository
files are available. Packaging must include `prompts/`; prompt content
changes require compile plus review of actual Coder system-prompt behavior.
