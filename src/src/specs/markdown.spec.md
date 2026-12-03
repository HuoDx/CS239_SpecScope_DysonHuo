# Markdown links and local targets

Parent: [Specifications module](../specs.md)
Source: [markdown.ts](markdown.ts)

## Responsibility

`markdown.ts` is the pure parser/resolver for ordinary Markdown inline links.
It distinguishes intent-bearing Parent/Source links from secondary links and
normalizes local targets to workspace-relative POSIX paths.

## Contracts

- `parseLinks` returns link kind, label, raw target, and 1-based line. A
  line-leading optional bullet/bold `Parent:` or `Source:` classifies only
  the first link on that line. Images are skipped.
- Fenced blocks delimited by matching backtick or tilde fences are ignored;
  this is deliberately a small parser, not full CommonMark.
- `findLink` selects the first link of a requested kind, retaining the raw
  target for diagnostics alongside its resolved path.
- `resolveTarget` strips fragments/queries, decodes valid percent encoding,
  resolves relative to the source document, and treats leading `/` as the
  workspace root.

## Invariants

External schemes, protocol-relative URLs, pure anchors, and paths escaping
the workspace resolve to `undefined`. Invalid percent encoding remains raw.
Resolution never touches the filesystem or rewrites Markdown. Parent and
Source have meaning only by their line-leading syntax; arbitrary references
cannot imply either relationship.

## Collaboration and verification

`specs.ts` validates resolved files and pair uniqueness; `graph.ts` builds
link indexes. Tests in `specs.test.ts` cover classification, fences, images,
anchors, external links, workspace escape, and percent decoding. Extending
Markdown syntax requires focused parser fixtures before changing consumers.
