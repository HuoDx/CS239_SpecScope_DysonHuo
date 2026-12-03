# Verification suites

Parent: [Extension wiring](../src/extension.spec.md)

## Intent

Tests are organized by the production boundary they verify. Ordinary unit
tests run headlessly with real pure/storage/job code and scripted Annotators;
integration tests run in VS Code. No suite simulates successful Pi providers.

## Unit-test guide

- [Shared harness](helpers.spec.md): temporary workspaces, real job service,
  gates, and polling.
- [Queue](queue.test.spec.md) and [jobs](jobs.test.spec.md): dispatch,
  coalescing, freshness, retries, and lifecycle.
- [SQLite](sqlite.test.spec.md): concurrent connections, direct draft rows,
  publication, and restart recovery.
- [Specs](specs.test.spec.md) and [graph](graph.test.spec.md): links, pairing,
  ancestry, indexing, and deterministic pruning.
- [Viewer](viewer.test.spec.md) and [paint](paint.test.spec.md): semantic
  navigation, non-mutation interface, and nested stroke plans.
- [Prompt docs](docs.test.spec.md): shipped prompt/documentation drift.

## VS Code integration guide

- [Host suite](integration/suite.spec.md): activation, commands, sidebar
  containers, SQLite, Pi ESM loading, and configuration errors.
- [Pair layout](integration/pairs.spec.md): real editor columns, replacement,
  cleanup, and byte-for-byte source preservation.

## Ownership and change protocol

Update tests beside the behavior-owning module, then run the full suite for
cross-module changes. `scripts/verification.md` documents the commands that
compile and launch these suites; production files never import test helpers.
