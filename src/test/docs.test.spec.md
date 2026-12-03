# Prompt documentation drift tests

Parent: [Verification suites](testing.md)
Source: [docs.test.ts](docs.test.ts)

## Responsibility

`docs.test.ts` checks that shipped Pi prompts and course-facing agent docs
do not drift apart. It tests files, not agent behavior or Markdown rendering.

## Coverage and contracts

When running inside the full repository, the first test requires
`prompts/coder.md` to equal root `coder.md` byte-for-byte. The second requires
`agents/annotator.md` to contain the complete shipped Annotator prompt and
`agents/coder.md` to contain the complete Spec Scope rules prompt.

Tests skip individually when repository-only files are absent, allowing a
packaged/standalone extension layout to run its unit suite. Paths are derived
from compiled test location, extension root, and repository documentation.

## Invariants and boundaries

Exact inclusion guards actual instructions, not merely paraphrased docs.
Skipping missing course docs is intentional and should not conceal drift
when those files exist. The suite does not check prompt effectiveness,
provider behavior, or resource-loader ordering.

## Collaboration and verification

`sync-prompts.js` maintains the Coder copy during compile; `coderSession.ts`
and `annotator.ts` consume the shipped prompts. Prompt/documentation changes
must run `npm test`; a failure is resolved by updating the authoritative
prompt or docs deliberately, never by weakening inclusion checks.
