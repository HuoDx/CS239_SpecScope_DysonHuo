Spec Scope (CS 239 Project)
===

TL;DR: (multi-)coding agent that produces strict spec-source mapping.

For setting it up, see [VSCode Extension README](src/README.md).

## CS239 Phase 2 (branch `phase2`)

`original-app/` is a **Python headless edition of Spec Scope**, written for
Phase 2 because PolicyWeave plans and instruments Python only. It is not the
TypeScript app submitted in Phase 1 (`src/`). `original-app/app.md` lists the
differences, and `original-app/policy.md` is the revised policy. P5 (private
files) is new.

| Path | Content |
|---|---|
| `policy.md` | Revised policy, the same file as `original-app/policy.md` |
| `original-app/` | Original app, PolicyWeave input commit `a16c78e` (branch `phase2-original-app`; same tree as `original-app/` at `7a227dc`) |
| `ported-app/` | Output of PolicyWeave, unedited |
| `test_cases.json`, `run.py` | 10 scenarios and the original harness |
| `translated_harness.py` | Output of `policyweave translate-harness`, unedited |
| `runs/` | 100 original and 100 ported samples |
| `report.md` | Results and answers |

`ported-app/back-translation/` was written by `kimi-k3` with the standalone
`policyweave back-translate` command, after five runs with `claude-opus-5`
failed PolicyWeave's format check. The connection was PolicyWeave's `anthropic`
profile with `baseUrl` set to Moonshot's Anthropic-style API and
`reasoningEffort: null`. PolicyWeave's code was not changed.

### Environment

PolicyWeave `ebe56fd` in an Ubuntu 22.04 x86_64 container with its own Docker
daemon, on a macOS host. Port model: `claude-opus-5`, effort medium, with the
pinned Claude Code 2.1.252. App agents: `kimi-k3` (Coder) and `MiniMax-M3`
(Annotator).

### Run the harness

On Linux, with PolicyWeave's virtual environment active and Souffle on `PATH`:

```sh
export MOONSHOT_API_KEY=... MINIMAX_API_KEY=...
python run.py --case S01 --output_dir out --sample 1
python translated_harness.py --side original --output_dir out2 --sample 10
python translated_harness.py --side ported --output_dir out2 --sample 10
```

There are no manual inputs. In S04 the harness itself edits `adder.py` at the
Annotator's first `annotate` call. The 10 scenarios ran in parallel, one
process per scenario.

### Port attempts

| # | Outcome |
|---|---|
| 1 | Stopped: the container could not apply cgroup limits |
| 2 | Stopped: API 400 in coding sessions with `claude-opus-5-5` |
| 3 | Checks passed, but the rules omitted P4.2 and P5.1; back-translation failed |
| 4 | Failed: the frozen rules had ambiguous lifecycle transitions |
| 5 | Stopped by us: the same ambiguity |
| 6 | **Used.** Checks passed; its own back-translation failed and was redone with `kimi-k3`. Published with PolicyWeave's own `student.run(reuse=..., back_trans=False)` |

`policy.md` was reworded between attempts 3 and 6. S06 was replaced after a
one-sample pilot in which the Coder made no tool call. Pilot and trial runs
are not in `runs/`.
