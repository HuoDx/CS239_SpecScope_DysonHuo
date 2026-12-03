# Structural limit checker

Parent: [Developer verification scripts](verification.md)
Source: [check-limits.js](check-limits.js)

## Responsibility

`scripts/check-limits.js` enforces the project's code-size rules across
TypeScript, JavaScript, and CSS in `src`, `test`, `media`, and `scripts`.
It is a lightweight style-matched heuristic, not a parser or general linter.

## Contract

The script recursively scans source extensions and reports files over 128
physical lines, lines over 80 characters, and functions spanning more than
64 lines. Function spans start at recognized function/method/arrow block
declarations and end at a closing brace with matching indentation. Findings
print as path/line messages; any finding exits 1, otherwise exits 0.

## Invariants and limits

Generated `out/`, dependencies, and documentation are excluded. A missing
terminal newline is normalized only for counting. The declaration regex and
indentation heuristic intentionally match this repository's formatting;
unusual syntax can evade or confuse function detection, so it must not be
described as full static analysis.

## Collaboration and verification

`package.json` exposes this as `npm run lint:limits`; `sync-prompts.js` is
unrelated and not invoked here. Run after source changes alongside compile
and tests. If code style changes substantially, extend checker fixtures or
replace the heuristic deliberately rather than weakening limits silently.
