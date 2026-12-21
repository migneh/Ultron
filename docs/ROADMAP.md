# Ultron — Detailed Version Roadmap (`v0.1.0` → `v1.0.0`)

Current Version: **`v0.1.0` — Sentry Core**  
Issue Tracker: **GitHub Issues (`migneh/Ultron`)**  
HUD Spec: [`docs/HUD_PLAN.md`](HUD_PLAN.md)  
Target Hardware: **Consumer-grade only** (CPU-only laptops, 4–12 GB VRAM GPUs, Apple Silicon Macs)

---

## `v0.1.0` — Sentry Core *(Current)*
**Goal:** Zero-trust core engine, versioning/rollback, Terminal CLI, and FastAPI backend.
- **Modules:** `ultron/core/{config,engine}.py`, `ultron/versioning/manager.py`, `ultron/security/{redactor,gatekeeper,sentry}.py`, `ultron/persona/manager.py`, `ultron/brain/router.py`, `ultron/cli.py`, `ultron/api/app.py`.
- **Exit Criteria:** `pytest -q` passes, `sentry scan` reports `NOMINAL (0/100)`, CLI & API functional.

---

## `v0.2.0` — Dual-Tier Memory Vault *(Issue #2)*
**Goal:** Model-independent, portable episodic recall built on single-file SQLite + freshness buffer.
- **Tier 1 (Freshness Buffer):** Append-only JSONL buffer holding recent unprocessed turns (~48h) so transient updates are immediately visible across CLI/API.
- **Tier 2 (Durable Store):** Single-file SQLite DB (`.ultron/memory/vault.db`) storing `MemoryItem` records:
  - `memory_id`, `subject`, `type` (`fact`/`preference`/`relationship`), `text`, `entities[]`
  - `sensitivity` (`none`/`personal`/`special` — special-category never extracted implicitly)
  - `status` (`candidate`/`active`/`superseded`)
  - `valid_from`, `valid_to` (non-destructive history; never overwrite changed facts)
  - `source_refs[]` + **read-time tombstones** for guaranteed deletion/forgetting
  - Soft **memory decay** reranking by recency at retrieval time
- **Consent Policy (Locked):** Auto-save with full **view / edit / delete** controls in CLI & API; preview-before-send when forwarding context to cloud LLMs.
- **CLI / API:** `ultron memory [list|add|search|edit|delete|forget]` and `/api/memory`.
- **Exit Criteria:** Tests verify temporal superseding, tombstone filtering, special-category guard, and redaction on save.

---

## `v0.3.0` — Hybrid Local RAG & Code Graph
**Goal:** Sub-10ms local retrieval inside the **same SQLite database** (no heavy external vector DB server).
- **Schema (shared `rowid`):** `chunks` (source of truth) + `chunks_fts` (**FTS5 BM25**, ~0.6ms avg) + `chunks_vec` (`sqlite-vec` `vec0` embeddings).
- **Fusion:** **Reciprocal Rank Fusion (RRF)** combining lexical BM25 + semantic vector rankings.
- **Codebase Precision:** Optional **Tree-sitter AST** extraction weighting function/class symbol names higher in FTS5.
- **Safety:** Respects `.gitignore` and configurable sensitive folder exclusions.
- **Exit Criteria:** Accurate symbol & conceptual retrieval over repo docs/code; excluded paths never indexed.

---

## `v0.4.0` — Toolbelt, State Machine & MCP
**Goal:** Secure, decoupled tool execution via **Model Context Protocol (MCP)** with server-side safety gates.
- **Architecture:** Domain-scoped MCP servers running as local subprocesses over **`stdio`** (credential isolation — API keys never reach LLM context).
- **Security Rules:**
  - **Server-side state machine** enforces checkpoints/approvals (never trust prompt-only instructions).
  - Deterministic code computes risk/status labels; the LLM only narrates them.
  - Explicit human confirmation (non-model `y/n` / expiring 45s token) for irreversible actions + soft-delete undo.
- **Small Model Discipline (3B–14B):** Prefer tool-tuned models (`Qwen3.5-4B`, `Granite 4.1 3B`, `LFM2.5-8B`), grammar-constrained JSON (`xgrammar`), and prefix caching for static tool schemas.
- **Exit Criteria:** No irreversible action executes without server-enforced user confirmation.

---

## `v0.5.0` — Low-Latency Voice Matrix & Rich TUI
**Goal:** Streaming, sub-1.5s (GPU/Apple Silicon) or <3–4s (CPU) voice pipeline + upgraded **Rich/Textual** CLI.
- **Streaming Pipeline:** Pre-warmed STT → LLM → TTS with sentence-by-sentence playback and async background memory/log threads.
- **Platform Stacks:**
  - **Apple Silicon:** `Silero VAD v5` + `WhisperKit` (ANE) / `whisper.cpp` (Metal) + `MLX` or `llama.cpp` + `Piper` (speed) / `Kokoro 82M` (quality).
  - **Cross-Platform (CPU/GPU):** `Silero VAD v5` + `faster-whisper` (`large-v3-turbo` / `distil-large-v3`) + `vLLM`/`llama.cpp` + `Piper` / `Kokoro 82M`.
- **Privacy:** Push-to-talk default + Echo Guard + optional wake word.
- **Exit Criteria:** Graceful fallback to text/CLI when mic/audio hardware is unavailable.

---

## `v0.6.0` — Mood Engine & Introspection
**Goal:** Context/stress-aware orchestration and lightweight session introspection.
- **Deliverables:** Local urgency/sentiment scorer, optional persona handover (`ULTRON` ↔ calmer `JARVIS`/`FRIDAY`), and focus workspace profiles.
- **Exit Criteria:** Configurable thresholds; auto-switching opt-in only.

---

## `v0.7.0` — Agent Loop & MCP Telemetry
**Goal:** Observable multi-step execution built on OpenJarvis's **5 composable primitives** (`Intelligence`, `Engine`, `Agents`, `Tools & Memory`, `Learning`).
- **Telemetry Metrics:** Per-tool **success rate**, **P50/P95/P99 latency**, **error classification** (`invalid_input`, `auth_failed`, `execution_error`), **token usage**, and **energy draw**.
- **Exit Criteria:** Bounded `inspect → act → observe` loop terminates deterministically on step cap, error, or abort.

---

## `v0.8.0` — Guarded Self-Evolve
**Goal:** Safe, reversible self-improvement driven by local traces.
- **Declarative Spec:** Entire system config (model, engine, tools, prompts, memory schema) stored in versioned TOML/YAML under Git.
- **Pipeline:** `Propose → Isolated Git Worktree → Automated Test Gate → Regression Threshold Check (e.g. latency +200ms / tool score -5% auto-reject) → Human Approve → Apply / Rollback`.
- **Exit Criteria:** Any regression automatically rejects the candidate and leaves `main` untouched.

---

## `v0.9.0` — Integrations & Egress Monitor
**Goal:** Opt-in external connectors (Gmail, Calendar, Telegram remote bot) with outbound egress logging and secret scanning.
- **Exit Criteria:** Zero outbound network traffic unless a connector is explicitly enabled by the user.

---

## `v1.0.0` — Ascension (Compact Overlay & Desktop Packaging)
**Goal:** Minimal **Spotlight/Alfred-style** overlay HUD built from [`docs/HUD_PLAN.md`](HUD_PLAN.md) (React/Vue + lightweight **Tauri** wrapper over FastAPI) + full security audit and one-command installer.
- **Exit Criteria:** Clean install and smoke tests pass on Linux, macOS, and Windows.
