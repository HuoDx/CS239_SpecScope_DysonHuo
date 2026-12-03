# Spec Scope — Minimal Implementation Specification

**Status:** implementation-ready MVP · **Target:** VS Code desktop · **Backend:** Pi SDK + SQLite

> **Engineering directive:** Make the smallest, cleanest working application. Reuse Pi's agent loop, model management, session storage, and tools; reuse VS Code's native editor. Do not build a new framework, service, editor, or database abstraction unless an essential requirement cannot work without it. Prefer a short, readable implementation over speculative extensibility.

## 1. Product

Spec Scope is a VS Code coding companion with **two asynchronous agent roles**:

- **Coder** writes ordinary source code and its nearby Markdown specifications naturally, in either order or interleaved. It declares a file *provisionally ready* through `submit_file(path)` and immediately continues coding.
- **Annotator** independently reads the submitted file, its spec, the spec's parent chain, and optionally related repository files. It writes **only semantic spec-to-code line mappings** using an `annotate(...)` tool backed directly by SQLite.

The user sees three compact sidebar tabs—**Coder**, **Annotations**, **Spec Graph**—and opening a `*.spec.md` file presents a **side-by-side semantic mapping view**: rendered Markdown on the left, the **original native VS Code source editor** on the right, paired translucent colors and synchronized viewport scrolling.

The application also exports full *observable* execution traces as a normal debugging feature.

### Five-minute demonstration

1. Ask Coder to build a small module and maintain its spec. Coder writes both freely, then calls `submit_file` for one completed pair.
2. Coder continues with another file while Annotators execute in the background. The Annotations tab shows the real queue and live mapping counts.
3. Open the first `.spec.md`. The matching code ranges acquire the same colors as their spec sections. Scrolling **either** side brings the corresponding region into view on the other.
4. Open Spec Graph, choose the root spec, follow links, select a file-wise node, and jump back to its mapping view.
5. Edit and resubmit the same source. Only the **latest** revision eventually becomes current. Export a real JSONL trace.

### Non-goals

No Reviewer/Tester; no third agent; no web app; no standalone HTTP server; no custom ReAct loop; no complex approval UI; no mandatory directory summaries; no AST/static analyzer; no code rewriting/reordering/padding for alignment; no heavyweight event bus; no course-specific UI.

## 2. Product shape: minimum UI

One VS Code extension, one extension-host service, three small sidebar tabs:

| Tab | Minimum UI |
| --- | --- |
| **Coder** | Pi-TUI-inspired, narrow conversation: input, streamed response, compact/collapsible tool events, stop/new session, chosen model, settings. No Codex clone or chat-bubble design. |
| **Annotations** | `active K/max`, queued, completed/failed/superseded files, running worker/model, inserted mapping count, retry action, **Export Trace**. Show real events, never invented percentages. |
| **Spec Graph** | Workspace spec picker + compact D3 SVG graph (zoom, pan, click node). Click a file-wise node to open the paired view; click a module/root node to open its Markdown. |

**Keep styling native**: VS Code theme variables, restrained typography, thin borders, subtle highlights. No separate design system, app router, React framework, charts, dashboards, or animation framework. Use webviews only where needed (Coder/Graph/Markdown preview); use built-in VS Code controls elsewhere.

### `.spec.md` paired editor — hard requirements

- Opening a file-wise `*.spec.md` defaults to/launches a **paired view** with **rendered, scrollable Markdown on the left** and the **original source in VS Code's native TextEditor on the right**. Offer **Open as Text** for ordinary spec editing.
- The two sides show **the complete, unchanged content**. Code preserves its original characters, line order, whitespace, indentation, formatting, syntax highlighting, and editor behavior. **Never move/rewrite/reflow/pad source, insert fake lines or spacers, or make a second transformed code rendering.** The view cannot edit source merely to align it.
- Equal mapping IDs use consistent, subtle paired colors on the corresponding spec regions and code ranges. Code colors use **editor decorations**, not file edits. Colors are for correspondence, **not** validity grades. Unmapped regions remain normal.
- Scrolling **either** side follows the nearest mapped semantic anchor and scrolls the other **viewport** to the paired range. Hover/click focuses both ranges. Prevent bidirectional event feedback loops. Do **not** use proportional scroll percentages.
- One-to-many mappings are supported; prioritize the active mapping on scroll. Mappings may be out of order: keep documents in their original order; not every color block must align simultaneously.
- Unsaved editor edits or changed on-disk revisions make old mappings visibly **stale**. Draft mappings can appear as provisional; only finalized matching-revision mappings appear current.
- For a module/root spec with no direct source pair, show its Markdown/navigation normally; do not invent source content.

**Implementation choice:** a minimal `CustomTextEditorProvider`/webview for the rendered spec (or equivalent lightweight preview) plus `vscode.window.showTextDocument(..., ViewColumn.Beside)` for the native code editor. Bridge webview scroll/hover events to `TextEditor.revealRange`, visible-range events and decorations. Keep the source editor entirely native; do not implement a Monaco clone. Verify exact APIs against the installed VS Code version.

## 3. Separate, user-configurable agents

**Both roles must be configurable independently** in VS Code settings, with small settings controls in the Coder and Annotations tabs. Never hard-code provider/model identifiers into the application logic.

| Setting | Default/behavior |
| --- | --- |
| `specScope.coder.provider` | Selected Pi provider (e.g. Moonshot) |
| `specScope.coder.model` | Any available model from that provider (example: Kimi K3) |
| `specScope.coder.thinkingLevel` | Pi-supported level; optional |
| `specScope.annotator.provider` | Independently selected Pi provider (e.g. MiniMax) |
| `specScope.annotator.model` | Any available model from that provider |
| `specScope.annotator.thinkingLevel` | Pi-supported level; optional |
| `specScope.maxParallelAnnotators` | Integer, default `2`, minimum `1` |
| `specScope.workspaceRoot` | Current workspace folder by default; explicit selection if ambiguous |

- Reuse **Pi's existing provider catalog, model configuration and credential resolution**. Support providers/custom endpoints that Pi already supports; do not implement separate HTTP clients or provider adapters. Validate a model ID before starting a session and report missing configuration clearly.
- API keys stay in Pi's credential mechanism, appropriate environment variables (e.g. `MOONSHOT_API_KEY`), or VS Code SecretStorage. **Never store secrets in repository files, SQLite traces, or ordinary workspace settings.** Do not assume an unverified MiniMax/Moonshot model ID.
- Coder is a **persistent** Pi session. Annotators are **short-lived independent** Pi sessions (one per active job), with their own models and tool lists. Do not pass the Coder's conversation history to Annotators.
- Model/settings changes apply to **new** annotation jobs; they do not mutate running worker sessions. Preserve the Coder session where Pi supports changing the active model safely; otherwise apply on the next session/turn with clear UI feedback.
- Do not build a redundant session management layer; use Pi SDK's own sessions/events. Preserve normal project `AGENTS.md` discovery and its existing engineering principles.

### Coder behavior (small addition to existing `AGENTS.md`)

Coder has ordinary Pi coding tools. It owns source and spec files, and it must **not** edit mapping rows or database artifacts. Add only the following behavioral rules to the pre-existing engineering instructions:

1. For nontrivial source files, maintain a sibling file-wise Markdown spec describing responsibility, contracts, invariants and essential collaborations. Write source/spec in whatever order is best for the coding task.
2. Link each non-root spec to its canonical parent via an ordinary Markdown `Parent: [..](...)` link. Create directory/module specs **only** when there is a meaningful architectural intent or shared contract; never one per directory by default.
3. When a source/spec pair is *temporarily complete enough for annotation*, call `submit_file({path})`, then continue. Submission is **not approval, completion, or a lock**.
4. Leave all semantic mappings to Annotators. Never write directly to `.spec-scope/` or SQLite.

Keep the original pressure-memo, interface-first, surgical-change, verification and code-size instructions; do not duplicate or replace them.

### Annotator behavior (independent minimal prompt)

> You are a repository-aware semantic annotator. Your only output is a set of accurate line-range correspondences between the assigned **snapshot** of a source file and its file-wise specification. Read the supplied spec and its parent chain; inspect other repository files only when needed to understand referenced behavior. Do not assume adjacent text implies semantic equivalence. Use `annotate` for each established mapping, then `finish_annotations`. Omit uncertain relationships rather than invent them. Never edit, create, refactor, or test source files, specs, documentation, tasks, or agent memories. Never execute arbitrary SQL. Do not produce reviews, fix suggestions, or unrelated output. When notified of a stale revision, reread the new assigned snapshot and remap it; do not alter the original files.

Give Annotators **read/search only** (`read`, `grep`, `find`, `ls` or installed Pi equivalents) plus `annotate` and `finish_annotations`. No `write`, `edit`, or unrestricted `bash` by default. These are practical tool-capability restrictions; do not claim they constitute an OS sandbox.

## 4. Agent-facing tools: tiny and real

Expose exactly these application-specific Pi tools; other operations are private TypeScript helpers.

```ts
// Coder: fast, nonblocking. The service infers the spec path.
submit_file({ path: string })
// -> { jobId: string, state: 'queued' | 'running' | 'unchanged' }

// Annotator: directly INSERT one row into SQLite.
annotate({
  spec_start: number, spec_end: number,
  code_start: number, code_end: number,
  note?: string
})
// -> { mappingId: number } or a clear, recoverable error

// Annotator: finalize this job's staged rows and check freshness.
finish_annotations()
// -> { state: 'current' | 'stale' | 'superseded', count: number }
```

**Tool contract:** `annotate()` is not a request for a JSON report. Its handler performs the SQLite insert **during that tool call**, while multiple Annotator sessions are free to call it concurrently.

The tool closure/service automatically attaches job ID, source/spec paths, SHA-256 hashes, ancestry revision and timestamps. **LLMs never calculate, select, or supply hashes, job IDs or SQL statements.** Validate positive, inclusive 1-based ranges against the job's immutable source/spec snapshots. One-to-many relations can be expressed with multiple calls.

`finish_annotations` checks the desired job and current source/spec/ancestor revisions before marking mappings current. In-progress rows may be shown in the UI as **draft**, not final. Never silently replace a newer mapping set with an older job's result.

## 5. SQLite is the central registry, not the source of specs

- Store one workspace-local `.spec-scope/spec-scope.sqlite` (gitignored). **Source code and Markdown specs remain authoritative ordinary files.** SQLite stores file-pair identities, job status, version hashes, mapping rows and observable trace events—not duplicate spec text.
- Use WAL mode, a busy timeout, foreign keys, prepared statements, and **short** transactions. SQLite serializes competing writers; K agents may infer/call tools simultaneously, but their SQL writes commit one at a time. Never hold an SQL transaction across an LLM call.
- **Direct writes at tool level:** every Annotator has its own job-bound `annotate` tool and can write to the same SQLite database. No extra mapping JSON, central single-writer proxy, HTTP database server or message broker.
- Prefer the simplest SQLite driver supported by the exact VS Code extension-host Node runtime. Confirm packaging works on the target desktop. Use a small module with a shared schema, not an ORM or database repository framework.

**Minimum schema (names can vary, semantics cannot):**

```sql
CREATE TABLE file_pairs (
  source_path TEXT PRIMARY KEY,
  spec_path TEXT NOT NULL,
  desired_job TEXT,
  current_job TEXT
);
CREATE TABLE jobs (
  id TEXT PRIMARY KEY,
  source_path TEXT NOT NULL,
  source_hash TEXT NOT NULL,
  spec_hash TEXT NOT NULL,
  ancestry_hash TEXT NOT NULL,
  state TEXT NOT NULL,
  created_at TEXT NOT NULL
);
CREATE TABLE mappings (
  id INTEGER PRIMARY KEY,
  job_id TEXT NOT NULL REFERENCES jobs(id),
  spec_start INTEGER NOT NULL, spec_end INTEGER NOT NULL,
  code_start INTEGER NOT NULL, code_end INTEGER NOT NULL,
  note TEXT
);
CREATE INDEX mappings_by_job ON mappings(job_id);
CREATE TABLE events (
  id INTEGER PRIMARY KEY,
  run_id TEXT NOT NULL,
  job_id TEXT,
  actor TEXT NOT NULL,
  kind TEXT NOT NULL,
  payload TEXT NOT NULL,
  at TEXT NOT NULL
);
```

Use job-scoped rows so a partially completed or superseded job cannot overwrite published mappings. `file_pairs.current_job` points to the last valid, finalized job. Additional columns/indexes only if the implementation demonstrably needs them.

## 6. Async queue: K workers, latest revision per file

Coalescing key = canonical workspace-relative **source path** (same file name and location). Jobs for distinct files run concurrently up to `K`.

- `submit_file()` snapshots source, sibling spec and parent ancestry; resolves hashes and enqueues without waiting for an LLM. The Coder continues immediately.
- **At most one active Annotator for a given path**, and at most one **latest pending replacement** for it. `A@r1 → A@r2 → A@r3` while r1 runs means r2 is replaced by r3; never create three concurrent workers for A. A duplicate unchanged revision is a no-op.
- A running superseded job may finish its tool calls, but cannot become the current mapping. When it ends, start only the newest pending revision.
- **Hash mismatch:** detect at publication (and when showing mappings). Automatically capture the newest source/spec/ancestry snapshot and have an Annotator **reread the repo and regenerate the mappings for the new revision**. Never shift old line numbers blindly, and never change code/spec to make the old mapping fit. Coalesce repeated updates; bound automatic retries to avoid loops during rapid editing.
- A genuine semantic mismatch may remain unmapped; that is not an invitation to rewrite source/spec. New submission or explicit retry can annotate again.
- Persist job states and events to SQLite; keep the scheduler **in process**. On restart, mark abandoned running jobs `interrupted` and allow retry. Do not implement durable distributed orchestration.
- Every database publication and every UI read should distinguish **draft/current/stale/superseded/failed**. The viewer also checks unsaved editor content against the published revision.

## 7. Markdown hierarchy and Spec Graph

**Intent decomposition, not mandatory directory mirroring.** A file-wise spec should use the `.spec.md` suffix. A simple example:

```markdown
# Parser
Parent: [Expression Engine](../engine.md)
Source: [parser.ts](./parser.ts)

## Operator precedence
Multiplication binds more tightly than addition.
```

`Source:` is the unambiguous source pairing when available. Otherwise infer a sibling pair by convention only if unique; when ambiguous, show a clear error, not a guessed mapping. Ordinary links remain editable and Git-friendly. Directory/module summaries are optional, not required for linking.

**Graph construction:** scan workspace Markdown (excluding dependencies/build outputs), parse valid relative Markdown links, resolve local paths, and construct both forward links and reverse/backlinks. `Parent:` edges define the **parent → child** intent backbone; ordinary links are secondary cross-references. Never infer a parent from an arbitrary reference. Ignore external links and paths outside the workspace.

**Deterministic visual pruning, not data loss:**

1. Always show the chosen spec and its `Parent:` ancestor chain.
2. Show direct descendants (default depth 2) and nearby cross-references within a modest graph budget (e.g. 60 nodes).
3. Deduplicate edges, suppress cross-reference edges that duplicate the backbone, and de-emphasize/prune distant secondary links first.
4. Offer expand/refocus for omitted branches. Surface malformed/broken parent links and hierarchy cycles. Never edit Markdown as a side effect of pruning.

Use a small D3 SVG force graph, with stable node IDs based on workspace-relative Markdown paths, basic zoom/pan, selected-node emphasis, and one navigation action. **No graph database, no LLM graph reasoning, no elaborate controls.** Clicking a file spec opens its paired view; clicking a module spec opens the Markdown.

## 8. Trace capture and export

Recording is an **ordinary observability feature**, not a submission-themed UI.

- Record actual Pi-visible prompts/responses, tool calls/results, Coder-to-Annotator handoffs, worker identities/models, queue transitions, `annotate` writes, hash checks, failures/retries and publication outcomes. Preserve ordering, actor, run ID and job ID. Include token usage only when Pi reports it.
- Export from **Annotations → Export Trace** and `Spec Scope: Export Trace` command to a timestamped `.jsonl` file, ordered by event ID. Include the run's observable agent/tool trajectory and relevant observations; redact credentials and sensitive environment values. State if a run is incomplete.
- Never fabricate hidden chain-of-thought, synthetic traces, or unverifiable intermediate reasoning. Avoid collecting unrelated private repository content unnecessarily.

## 9. Implementation plan: one host, no framework

Use **TypeScript** in a normal VS Code desktop extension. Host **both Pi roles inside the extension host** through Pi SDK sessions (persistent Coder, transient Annotators). Share one minimal job scheduler and SQLite file. Do not simultaneously launch a second, competing Pi controller in an external CLI for the same workspace.

Keep the code organized by responsibilities, not an elaborate architecture:

```text
AGENTS.md                          # existing original, add short spec rule
spec-scope/                        # VS Code extension project
  package.json
  src/
    extension.ts                    # activation, settings, commands, views
    agents.ts                       # Pi Coder + Annotator sessions/tools
    queue.ts                        # bounded, coalescing async dispatcher
    db.ts                           # SQLite queries/transactions/events
    specs.ts                        # resolve source/spec/parents/links
    viewer.ts                       # paired editor sync + decorations
    graph.ts                        # D3 graph data and pruning
  media/                            # small static webview bundles
    coder.js
    spec.js
    graph.js
  prompts/annotator.md
.spec-scope/spec-scope.sqlite         # runtime only, gitignored
```

The layout is illustrative. **Do not create empty layers or boilerplate modules solely to match the tree.** Follow the original `AGENTS.md` line/function-size rules; split only where responsibilities require it. Reuse Pi's existing transcript/session persistence; avoid storing duplicate full conversation state in app-specific files.

Suggested implementation order:

1. **Working core:** Pi Coder + independently configurable model → `submit_file` → K-worker Pi Annotators → repeated direct SQLite `annotate()` writes → `finish_annotations`.
2. **Minimal UI:** Coder sidebar and live Annotations queue; proper settings and model errors.
3. **Semantic viewer:** open `.spec.md`, native source on right, paired colored ranges, click navigation, bidirectional scroll sync, stale handling.
4. **Spec Graph:** Markdown link index, deterministic pruning, D3 click navigation.
5. **Trace:** actual event capture/export, focused tests, README.

Choose functioning end-to-end behavior before visual polish. No simulated agents or fake UI state in the delivered application.

## 10. Acceptance criteria

- [ ] Both roles can select **different providers/models/optional thinking levels** in VS Code; credentials are resolved securely through Pi or secret/env mechanisms. Changing Annotator model affects next jobs, not a running job.
- [ ] Main Coder works in VS Code, keeps the original `AGENTS.md` rules, edits source/spec naturally, and calls a real, **nonblocking** `submit_file` tool.
- [ ] With `K=2` and three distinct file submissions, two Annotators run concurrently and the third queues. Each Annotator calls `annotate()` directly; SQLite rows appear during execution without an intermediate JSON batch.
- [ ] Rapid `A@r1`, `A@r2`, `A@r3` submissions coalesce to one active A plus latest pending A; no superseded/stale revision becomes current.
- [ ] Tool implementation—not agents—captures hashes/job IDs/paths and checks valid ranges. Mismatch triggers a bounded, fresh-context remapping attempt without editing source/spec.
- [ ] `.spec.md` opens rendered spec left and **unaltered native code** right; both display same-color mapping ranges, and scrolling either side aligns the other viewport without changing source content or layout.
- [ ] All three minimal tabs use real Pi/SQLite/Markdown data. Spec Graph follows local links/backlinks, prunes edges **only visually**, and opens paired mappings from file-wise nodes.
- [ ] Export produces one real JSONL run trace including both agents, tool inputs/outputs, job events and observations, with no secrets or invented private reasoning.
- [ ] Core tests cover queue coalescing, concurrent SQLite writes, range validation, stale revision handling, spec-link parsing/pruning, and non-mutating viewer behavior. Include a README with setup, model/provider configuration, run and demo steps.

### Course documentation (not product UI)

Add concise `app.md`, `policy.md` (at least three numbered, checkable intended policies), `tools.md` (the actual callable tools), and `agents/coder.md` + `agents/annotator.md` (**actual** prompts and tool lists), plus genuine trace examples. Keep Phase 1 policy declarations honest: **hash checks and restricted Pi tool sets are application mechanics, not proof of OS-level enforcement**. Do not implement a Phase 2 security framework in this MVP.

---

**Success criterion in one sentence:** Pi keeps coding while K independent Annotators build a SQLite semantic index; opening a Markdown spec reveals, in two native-feeling synchronized panes, exactly which untouched source-code regions implement it—with a clean graph and observable queue, using as little custom code as reasonably possible.
