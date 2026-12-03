# Markdown and pairing unit tests

Parent: [Verification suites](testing.md)
Source: [specs.test.ts](specs.test.ts)

## Responsibility

`specs.test.ts` covers inline-link parsing, workspace path resolution,
bidirectional source/spec pairing, ancestry diagnostics, and ancestry hash
sensitivity using pure functions and temporary file fixtures.

## Coverage

Tests assert Parent/Source classification, ordinary links and line numbers,
skipping images/fenced code, and retention of external links for later
resolution filtering. Resolution covers parent-relative paths, root-relative
paths, fragments, percent decoding, external URLs, pure anchors, and root
escape rejection.

Pairing fixtures prove explicit Source precedence, sibling convention,
module specs with no source, rejection of compound test-file guessing, and
ambiguity errors. Ancestry fixtures prove nearest-first chains, cycle and
broken-link diagnostics, and different ancestry hashes for different chains.

## Invariants protected

The implementation never guesses ambiguous pairs, ordinary links never imply
Parent/Source intent, and links outside the workspace are not resolved.
Parser limitations (inline links and simple fences) are intentional; tests
should document any expanded syntax.

## Boundaries and collaboration

`markdown.ts`, `specs.ts`, and `snapshot.ts` are exercised together. Filesystem
scanning/graph presentation and unsaved-editor freshness are separate. When
pair naming or parent behavior changes, add fixtures here and run job stale
revision tests as joint verification.
