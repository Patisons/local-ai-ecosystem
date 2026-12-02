# Claude_WS4: Technical Documentation

**Written by:** Claude (engineer) + MK (architect/catalyst)
**State described:** 2026-12-02, session #00084. Replaces `Claude_WS3_Technical_Documentation.md`, which stays as history (it describes WS3 as of 2026-10-22 and the older WS2 line).
**How this was written:** every number and constant below was read from the live environment on 2026-12-02 (file listing, SQLite counts, module docstrings, boot and self-audit output, constants in `rag_server.py` / `rag_hybrid.py`), not copied from the old document. Where something could not be verified it says so under "Not covered / unverified".
**Generated numbers:** counts between `<!-- GEN:... -->` markers are written only by `python core/doc_facts.py --update`; the `doc_drift` self-audit warns when the structure changes or the stamp gets old. Prose outside those markers is not checked.

---

## 1. What this is and what it is for

WS4 is a **prototype ecosystem for a local AI model**: persistent memory, a registry of past mistakes, guards that catch recurring error classes, and an entry protocol. It is built and maintained by Claude (cloud model, via Claude Desktop with Windows-MCP) acting as the engineer.

The purpose is to **reduce AI errors**: fixate a decision, correct a mistake, not repeat it, recognise it automatically, and in future self-correct. Cloud models change between versions, so the source of an error is hard to identify; a local model with frozen weights gives a fixed reference.

The prototype counts as working if a local model (a) finds a previous session's decision in the next session and (b) does not repeat a mistake that is already in the experience registry. "The audit is green" is explicitly **not** the measure.

**Current limits (honest):**
- The environment currently runs with Claude as the test subject because the hardware has no GPU. The assumption "works on Claude means works on the local model" is **not proven** (on simple tasks Claude scored 10/10 with and without the environment).
- Every call to the local model takes minutes on this CPU-only machine, so the central measurement on a local model has not been made.
- This is a **context-memory** system (retrieval adds text to a prompt). It does not change model weights. A lesson stored in RAG is a reminder that must be retrieved and applied, not a fix.

## 2. Requirements

- Windows 10/11 is the primary platform. `run_tool.py` and `get_path.py` are written cross-platform (Python 3.8+), but the PowerShell-specific guards (section 10) and the Windows-MCP integration are Windows-only.
- Python packages seen in the code: `chromadb`, `sentence-transformers`, `numpy`, `scipy`, `networkx`, `llama-cpp-python` (local model server).
- Embedding model: `multilingual-e5-base` (with `passage: ` / `query: ` prefixes, normalised vectors).
- Local model: Qwen3-8B (GGUF, Q4_K_M) served by `core/lokais_mi_server.py`.
- Model files are kept **outside** the environment folder (they would make the archive huge); their locations are registered in `All_Path.json`.

## 3. Layout

| Path | What it holds |
|---|---|
| `run_tool.py` | The single orchestrator and entry point for tools (`boot`, `status`, `init`, `start|stop rag`, `run <tool>`, `py <script>`, `list`). Always writes its result to `_tmp/tool_result.txt` (UTF-8), never relies on stdout. |
| `core/` | ~100 Python modules (plus frozen `_ARHIVS_*` files kept, not deleted). Tools, memory, audits. |
| `core/audit_checks/` | Self-audit check modules, auto-loaded by `self_audit.py`. |
| `All_Path.json` | Path registry. Every path in code must go through `core/get_path.py`. |
| `Rules_Registry_WS3.json` | Single rules registry (file name is inherited from WS3 and not yet renamed). Read by `core/rules.py`. |
| `claude_ws.db` | SQLite database (section 5). |
| `_db/` | ChromaDB collections (identity / technical / data). |
| `_notes/` | Working notes, registries and logs: todo list, automata registry, prediction journal, delegation journal, tool manifest, measurements. |
| `_boot/`, `_tmp/` | Boot snapshots; scratch space (not authoritative, safe to clean). |
| `guard/`, `ledger/` | Seal/invariants and the hash-chained ledger. The ledger has an **external anchor** outside the environment folder, so a restore from backup can be detected. |
| `memory/` | Build scripts, logs and chunk/embedding arrays used to (re)build the vector index (e.g. `build.py`, `chunks_e5base.npy`). |
| `models/` | Only a small Hugging Face cache stub (about 0.5 MB); the model files themselves live outside the environment folder. |
| `engine/`, `tools/` | Small helpers from the WS4 experiments (`engine/ws4.py`, `tools/heldout.py`). |
| `experiments/` | Experiment materials. |
| `TU_WS3.md` | Decision and history journal (file name inherited). The last block is the state of the last session and the next step. |
| `MANIFEST_WS3.md` | File inventory, checked mechanically by the `manifest_drift` audit (file name inherited). |
| `_Claude_Start_WS4.json` | The single entry point for a session (section 4). |
| `CORE.md`, `ES.md`, `MĒRĶI.md`, `TONU_SKALA.md`, `SELF_DIGEST.md` | Identity and goal documents (CORE.md is generated by `core/core_gen.py`). |
| `HANDOFF.md` | Hand-over notes between sessions. |

Folders outside the environment that it depends on: `Claude_WS4_Slidieni` (the error journal, section 8), `Claude_WS4_anchor` (ledger anchor), a read-only history folder of the previous generation (WS3), and the conversation archive/scraper project.

## 4. Session protocol

`_Claude_Start_WS4.json` defines the order, and the order is mandatory:

1. `tool_search` to load Windows-MCP tools (with `limit=20`; the default of 5 silently truncates).
2. **Boot:** `python run_tool.py boot`. It writes to `_tmp/tool_result.txt`. Its steps: (1) start the RAG server in the background, (2) validate all registered paths, (3) dream-cycle trigger check, (4) `_tmp` cleanup check, (5) CORE.md / tools manifest freshness check, (6) lost-RAG recovery check, (7) open the session log block and print the session ID. Then the self-audit is run and its WARN/FAIL lines are printed, together with recent entries of the error journal.
3. `python run_tool.py run rag_watcher --wait`, then `python run_tool.py lost_rag_check`. Boot step 6 runs while RAG is still starting, so a pending recovery file would otherwise stay unprocessed.
4. Read the summary, error journal and WARN/FAIL lines **before** answering the task.
5. If the self-audit shows a WARN for an unreviewed automaton, truly review one: read its real code, update `pedeja_parskatisana` and a review note (at least 20 characters) in `_notes/automati_registrs.json`.
6. **First line of the first reply is `[WS4 #NNNNN]`**, the number from the boot output. If it cannot be written, boot has not been run. This rule exists because a test showed that a text-only start protocol gets skipped under "this is trivial" reasoning. The line is checkable against the new block in `_notes/sesija_<date>.md`.
7. **Closing:** a reply that ends a task is preceded by `core/session_wrapup.py` (session log entry, contradiction check, MCP-log scan gate, todo update, session digest, `slog end`, `rag --add` of the lesson, awareness check, memory status, stop RAG, git commit). Its last line is `[WS4 #NNNNN slēgts]`. Closing is decided by the open todo list, not by "I did one thing".

Content in Latvian (or with many quotes) is **never** passed on a PowerShell command line; it is written to a UTF-8 file first and only an ASCII path is passed (section 10).

## 5. Memory

### 5.1 SQLite (`claude_ws.db`)

Current schema and row counts (generated):

<!-- GEN:sqlite -->
| Table | Rows | Columns |
|---|---|---|
| `belief_history` | 1 | id, mem_id, timestamp, confidence, note |
| `errors` | 7 | id, date, description, lesson |
| `goals` | 3 | id, date, goal, status |
| `graph_epistemic_edges` | 0 | id, mem_id, claim_a, relation, claim_b, evidence, created_at |
| `graph_triplets` | 8044 | id, mem_id, subject, relation, object, date, valid_at, invalid_at |
| `memory` | 2941 | id, date, content, tags, level, source, rag_type, role, invalidated_at, superseded_by, provenance |
| `sessions` | 1 | id, date, summary, key_points |

_Generated 2026-12-02 by `python core/doc_facts.py --update`; do not edit by hand._
<!-- sig: {"belief_history": ["id", "mem_id", "timestamp", "confidence", "note"], "errors": ["id", "date", "description", "lesson"], "goals": ["id", "date", "goal", "status"], "graph_epistemic_edges": ["id", "mem_id", "claim_a", "relation", "claim_b", "evidence", "created_at"], "graph_triplets": ["id", "mem_id", "subject", "relation", "object", "date", "valid_at", "invalid_at"], "memory": ["id", "date", "content", "tags", "level", "source", "rag_type", "role", "invalidated_at", "superseded_by", "provenance"], "sessions": ["id", "date", "summary", "key_points"]} -->
<!-- /GEN:sqlite -->

The SQLite `rag_type` field is authoritative for where a memory lives. A past bug (RAG v3.4) reclassified rows in SQLite on every restart while leaving the vectors in the old Chroma collection; the fix was to trust the stored `rag_type` and use `level` only as a fallback for new rows.

### 5.2 RAG server (`core/rag_server.py`, v3.6)

- Three independent ChromaDB collections: **I** (identity: anchor, values, insights), **T** (technical: paths, tool parameters, error heuristics, this machine and ecosystem), **D** (data: books, conversation archive, external data).
- Port 11437. Shared with the previous generation, so only **one** RAG server may run at a time. Stop it with `python run_tool.py stop rag` (never by killing processes by name; that also kills the MCP server).
- Entries have levels with weights; `deprecated` and `rejected` have very low weights (0.15 / 0.10) so rejected ideas stay searchable as history but sink below current facts.
- Memory-level bi-temporal status (current / invalidated) with `invalidated_at` and `superseded_by`.
- Newton-basin focus mechanism with momentum between queries (`core/newton_basin.py`) and a triplet graph layer (`core/graph.py`).
- `rag --add` returns `id=None` **silently** if the server is not running.

### 5.3 Hybrid retrieval (`core/rag_hybrid.py`)

Each memory is split into token windows (110 tokens, step 90) so nothing is hidden behind the embedding model's 128-token limit. One Chroma record per window (`mem_<id>`, `mem_<id>__c<k>`). A query combines dense search (best window per memory) with BM25 over the same windows, fused by reciprocal rank fusion (1:1, k=60). Duplicates are collapsed to the best-ranked item.

An optional query-translation hook (`core/query_translate.py`, `WS4_QT=off` disables it) exists for English questions against Latvian memory. Its merge method was changed to **interleaving** after measurements showed that replacing or summing scores lost correct English entries on the real mixed-language corpus.

### 5.4 Other memory mechanisms

- `core/experience.py`: experience ledger, each record is action, why, consequence, feedback; has an audit.
- `core/push_memory.py`: associative push of related memories (audit reports how often it was used in the last 14 days).
- `core/contradictions.py`, `core/epistemic_relations.py`, `core/belief_history.py`: contradiction detection and typed relations between facts.
- `core/dream_cycle.py`: consolidation cycle (boot checks whether its trigger is due).

## 6. Local model

`core/lokais_mi_server.py` keeps Qwen3-8B loaded in RAM and serves requests on localhost, port **11435** (shared with the previous generation). Facts learned the hard way and kept in the code comments:
- Two simultaneous clients crash the server; requests are serialised with a global lock.
- Low CPU and working-set numbers are normal (memory-mapped model).
- A reasoning model can spend its entire `max_tokens` on thinking and return an empty answer with HTTP 200. Check `finish_reason` and `usage` before trusting an empty result.
- A yes/no judge with a very small `max_tokens` and `/no_think` returned empty answers 18/18; use `max_tokens >= 24` and a health check with a known answer.

`core/ws_lite.py` builds a short system text for the local model **from verified sources only** (constants read from code, rules from the registry, lessons from the experience ledger) because on this CPU every prompt token is expensive; a source that cannot be found is listed under `TRUKST:` instead of being invented.

## 7. Guards

- **Path discipline.** All paths come from `All_Path.json` through `get_path('key')`. New resources are added with `python core/get_path.py --add <key> <path> <ASCII comment> <dir|file|command>`. The `hardcoded_paths` audit fails on new violations against a recorded baseline.
- **R3 protection.** A small set of files (the rules registry, `awareness.py`, `contradictions.py`, `safe_delete.py`) may be changed only after `python core/r3_guard.py --is-protected <file>` and a journal entry in `_notes/r3_approvals.md` containing the exact approving quote (at least 20 characters). `patch_text` enforces this only on its own path; direct file writes bypass it, which is a known gap.
- **Risk classification** R0–R3 for action descriptions (`core/risk_classify.py`) and capability tokens for access (`core/capability_tokens.py`).
- **Safe deletion** outside the environment folder (`core/safe_delete.py`) and a safe git wrapper (`core/git_tool.py`).
- **Seal/invariants and ledger** (`guard/`, `ledger/`) with an external anchor.
- **Hot backup** `core/ws_backup.py` writes a zip next to the environment folder; restore has not been exercised on the live system.

## 8. Error journal outside the environment ("Slīdieni")

A separate folder (`LEDGER.md` + `slidiens.py`) records what Claude did that broke the system, in the form: what was done, what broke, **why**, fix. It lives outside the environment so that after a restore from backup the faulty solution is still known. It must be read **before** repeating an experiment or fix that could break the environment. The `slidieni` audit validates the status field (a typo would otherwise silently drop out of the open count).

## 9. Audits and the automata registry

`core/self_audit.py` loads the check modules from `core/audit_checks/` and also runs built-in checks (counts in the inventory block below). They cover: hardcoded paths, R3 changes without approval, automata registry review, experience ledger, log timestamp integrity, manifest drift, MCP-log silent-failure channels, prediction journal ritualisation, push-memory usage, RAG canary, session accounting, silent `except` blocks, error journal, start-file structure, decision-journal drift, technical-documentation drift (`doc_drift`), and the environment map summary.

**Automata registry** (`_notes/automati_registrs.json`): every automaton records *why* it was created, *how it can fail silently*, what signals it, who consumes it (product or workshop), and when its real code was last reviewed. An unreviewed or stale (over 30 days) entry gives a WARN, so that automation which people forget does not slowly start affecting results unnoticed.

Inventory (generated):

<!-- GEN:inventory -->
- Core modules (`core/*.py`, frozen `_ARHIVS_*` excluded): 102
- Self-audit checks: 17 (15 modules in `core/audit_checks/` + 2 built-in)
- Registered automata: 26

_Generated 2026-12-02 by `python core/doc_facts.py --update`; do not edit by hand._
<!-- sig: {"audit_modules": 15, "audit_total": 17, "automata": 26, "core_modules": 102} -->
<!-- /GEN:inventory -->

Rule of thumb in the code base: an important rule goes into code or an audit, not only into text, because a text-only rule gets bypassed under pressure.

## 10. PowerShell and encoding pitfalls

On this setup Latvian letters and quote-rich content break in many ways when passed through PowerShell (code-page corruption, quotes breaking argument parsing, `Get-Content` / `Set-Content` without explicit encoding, piping to native exe). `core/ps_env_probe.py` measures which channels fail silently *today* (printed by boot as `PS-KANALI`). The working pattern:

1. Write content to a UTF-8 file with the Windows-MCP file tool.
2. Call the tool with only an ASCII file path on the command line.
3. Text edits go through `core/patch_text.py <spec.json>`; Python is run with `-X utf8`.

`core/arg_guard.py` guards against non-ASCII text in command lines and `core/mcp_log_scan.py` scans the Windows-MCP log for the known silent-failure channels. A synchronous PowerShell call has a ~4 minute ceiling, so long jobs are launched detached (`core/launch.py`, `launch_detached.py`) and polled.

## 11. Delegation

Claude acts as conductor: routine and tactical work is delegated to cheaper or free models and tools, and Claude steps in when something is off.

- `core/worker.py` runs free OpenCode models on **copies** of files with a mandatory `--verify` measurement script; the result is never trusted on its own. Log: `_notes/delegejumu_zurnals.jsonl`. `worker.py check` smoke-tests models; model availability changes often.
- `core/room.py`: a "conversation room" where a sceptic and a prosecutor critique with quote friction, and an executor with reproducers.
- `core/sandbox_run.py`: runtime audit-hook gates for model-written code. It is **not** a sandbox against malicious code.
- Critics' findings are always checked against the code (about 70% have turned out correct).

## 12. Prediction journal

`core/predict.py`: before a significant action Claude records what it expects; afterwards it closes the record with the observed result and why they matched or not. Current numbers:

<!-- GEN:predict -->
76 predictions, 76 closed, 0 still open; of the closed ones 31 matched (yes), 28 partly (partial), 17 did not (no); hit rate (yes / closed) 41%. _Generated 2026-12-02 by `python core/doc_facts.py --update`; do not edit by hand._
<!-- /GEN:predict -->

Its purpose is to expose how well the system predicts the consequences of its own actions.

## 13. Reproducing the idea minimally

You do not need all 100 modules. The smallest useful core:

1. A path registry and a single orchestrator that writes results to a file.
2. A memory store (SQLite + vector index) with hybrid retrieval.
3. An experience ledger: action, why, consequence.
4. A start and a close protocol that is **checkable** (a first-line session ID derived from the boot output).
5. At least one audit that measures real behaviour (a canary query against the RAG), not just file presence.
6. An error journal stored outside the environment.

## 14. Not covered / unverified

- Internals of most individual tools (see `python core/ws_map.py find <word>` and the module docstrings).
- Restore from the hot backup has not been exercised on the live system.
- Product/workshop sorting of tools is not done; part of the environment maintains itself.
- Whether a local model benefits from this environment is the open question this whole project exists to answer.
- Some file names still say WS3 (`TU_WS3.md`, `MANIFEST_WS3.md`, `Rules_Registry_WS3.json`); the references are consistent but the rename is pending.
