# Spec Scope, Python headless edition

A reimplementation, made for CS239 Phase 2, of the TypeScript VS Code app
submitted in Phase 1. PolicyWeave can only plan and instrument Python.

Kept: the two roles, `submit_file`, `annotate`, `finish_annotations`, the
SQLite job registry, hash-checked publication, superseding, bounded stale
retries, and the Phase 1 `annotator.md` and `spec-rules.md` prompts.

Different: no editor UI; Annotators run one at a time after each Coder turn
(K=1); Pi is replaced by a small tool loop over the same two model vendors;
the Coder's `bash` is replaced by `move_file` and `delete_file`; the long
Phase 1 `coder.md` engineering rules are not in the prompt.

Entry point: `spec_scope.app.SpecScope(root).prompt(text)`.
Models: Kimi (Coder, MOONSHOT_API_KEY), MiniMax (Annotator, MINIMAX_API_KEY).
Tests: `python -m unittest discover -s tests -t .` (offline, scripted model).
