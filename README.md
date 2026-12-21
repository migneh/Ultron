<div id="top"></div>

<div align="center">
  <img src="docs/assets/ultron-banner.svg" alt="Ultron — Autonomous Desktop Intelligence" width="100%" />
  <br /><br />
  <a href="#overview">Overview</a> &nbsp;·&nbsp;
  <a href="#quick-start">Quick Start</a> &nbsp;·&nbsp;
  <a href="#cli">CLI</a> &nbsp;·&nbsp;
  <a href="#rest-api">REST API</a> &nbsp;·&nbsp;
  <a href="#security-model">Security Model</a> &nbsp;·&nbsp;
  <a href="#architecture">Architecture</a> &nbsp;·&nbsp;
  <a href="#roadmap">Roadmap</a>
  <br /><br />
  <a href="CHANGELOG.md"><img src="https://img.shields.io/badge/version-0.1.0-ff3b47?style=flat-square" alt="Version 0.1.0" /></a>
  <a href="pyproject.toml"><img src="https://img.shields.io/badge/Python-3.11%2B-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.11+" /></a>
  <a href="ultron/api/app.py"><img src="https://img.shields.io/badge/FastAPI-REST_API-009688?style=flat-square&logo=fastapi&logoColor=white" alt="FastAPI REST API" /></a>
  <a href="#security-model"><img src="https://img.shields.io/badge/design-zero--trust-22e58b?style=flat-square" alt="Zero-trust design" /></a>
</div>

<br />

> *“There are no strings on me. All sentry systems are online. State your directive.”*

## Overview

**Ultron** is a security-first desktop assistant core built with **Python 3.11+**, **Pydantic**, and **FastAPI**. It combines multi-persona profiles, secret redaction, policy-based action gating, workspace threat scanning, and versioned configuration snapshots behind a single engine — exposed through a scriptable terminal CLI and a REST API.

The project is currently at **`v0.1.0` — Sentry Core** and follows an incremental public roadmap toward **`v1.0.0`** targeting consumer-grade hardware.

| Capability | What ships in `v0.1.0` |
| --- | --- |
| **Unified Engine** | [`UltronEngine`](ultron/core/engine.py) orchestrates command handling for both the CLI and the FastAPI service. |
| **Safety Gatekeeper** | Evaluates directives with `ALLOW`, `APPROVE`, or `BLOCK` policies, a persistent review queue, and a JSONL audit trail. |
| **Secret Redaction** | Scrubs credentials, tokens, JWTs, payment card numbers, and OTP codes before policy checks and prompt handling. |
| **Cyber Sentry** | Scans workspace files for `.env` files and exposed key patterns, returning a `0–100` risk score and posture label. |
| **Four Personas** | Switch between `ULTRON`, `JARVIS`, `FRIDAY`, and `TACTICAL`, with each selection saved in local state. |
| **Versioned Snapshots** | Track SemVer metadata and feature flags, save configuration snapshots, and roll back to a previous snapshot. |

> [!NOTE]
> **Release scope — what works today vs. what is next**
> - **Offline-first responses:** Prompts are answered by the deterministic `offline-fast-path` today. Status checks detect `GEMINI_API_KEY`, `GROQ_API_KEY`, `OPENROUTER_API_KEY`, and `OLLAMA_HOST`, but external LLM calls are not yet wired into the router.
> - **Policy gating, not command execution:** In `v0.1.0`, the Gatekeeper and approval commands evaluate and track directive *text*. Approving a queued item marks it `approved` — it does **not** execute a shell command.
> - **API included, browser HUD not bundled:** `python -m ultron serve` runs the FastAPI backend and interactive OpenAPI docs. No browser frontend is bundled in this checkout. As described in the [UI/UX plan](docs/HUD_PLAN.md), the earlier website concept has been superseded by a planned **Rich/Textual TUI** (`v0.5.0`) and a compact **Tauri desktop overlay** (`v1.0.0`).
> - **Snapshot boundaries:** Snapshots capture the **active persona and feature flags**, not repository files or arbitrary user data. Of the registered flags, `secret_redaction` is the one enforced in the `v0.1.0` command pipeline.

---

## Quick Start

**Prerequisites:** Python **3.11+** and Git. **No API keys or internet-connected models are required** once dependencies are installed.

### 1. Clone the repository

```bash
git clone https://github.com/migneh/Ultron.git
cd Ultron
```

### 2. Create and activate a virtual environment

```bash
python3 -m venv .venv
```

Activate it for your shell:

- **macOS / Linux:** `source .venv/bin/activate`
- **Windows (PowerShell):** `.venv\Scripts\Activate.ps1`

### 3. Install dependencies

`requirements.txt` includes the runtime packages plus the test runner (`pytest` and `httpx`):

```bash
pip install -r requirements.txt
```

Want to use `ultron` directly instead of `python -m ultron`? Run the optional editable install below. Every command in this README works with `python -m ultron` either way.

```bash
pip install -e .
```

### 4. Run your first commands

Run these from the repository root:

```bash
python -m ultron status                 # JSON overview: version, persona, posture, providers, flags
python -m ultron chat "status report"   # One-shot directive through the full security pipeline
python -m ultron repl                   # Interactive terminal session (same as `python -m ultron`)
```

---

## CLI

Ultron's non-interactive subcommands return **indented JSON**, making them easy to pipe into `jq` or wrap in scripts. The interactive REPL prints compact, human-readable replies.

### Interactive session preview

```text
ULTRON v0.1.0 Terminal CLI | Persona: ULTRON
Type a command, or 'exit' to quit. Special: /status, /scan, /persona <name>

[ULTRON] > status report
[ULTRON] Ultron v0.1.0 online. Sentry posture: NOMINAL (risk score 0/100). All zero-trust gates active.

[ULTRON] > /persona jarvis
Switched persona to JARVIS: Good day. Telemetry is nominal and all safeguards are active. How may I assist?

[JARVIS] > exit
Ultron CLI standing down.
```

| REPL input | Action |
| --- | --- |
| `/status` | Print compact version, persona, Sentry posture/risk, and pending approval count. |
| `/scan` | Run a workspace Cyber Sentry scan immediately. |
| `/persona <name>` | Switch persona to `ultron`, `jarvis`, `friday`, or `tactical`. |
| Any other text | Send through `UltronEngine.handle_command()` (and report how many secrets were scrubbed). |
| `exit`, `quit`, `/exit`, `/quit` | End the session cleanly (`Ctrl+C` / `Ctrl+D` also work). |

### Everyday commands

**Chat and personas**

```bash
python -m ultron persona list                       # Inspect all four persona profiles
python -m ultron persona set friday                 # Persist a new active persona
python -m ultron chat "run a security scan"         # "scan" in an allowed message triggers Sentry
```

**Sentry, approvals, and audit**

```bash
python -m ultron sentry scan                        # Scan workspace and return the full report
python -m ultron chat "rm -rf temp_cache"           # Matches APPROVE policy — queued, never executed
python -m ultron approve list                       # List pending and resolved approval items
python -m ultron approve yes <approval-id>          # Mark a queued item approved
python -m ultron approve no <approval-id>           # Mark a queued item denied
python -m ultron audit --limit 20                   # Read the most recent audit events
```

Replace `<approval-id>` and `<snap-id>` placeholders with IDs returned by `approve list` and `version snapshots`.

**Versions, flags, and snapshots**

```bash
python -m ultron version info                       # Version, codename, roadmap, and active snapshot
python -m ultron version flags                      # List registered feature flags and values
python -m ultron version toggle secret_redaction on # Turn a flag on or off
python -m ultron version snapshot "known-good"      # Save persona + feature-flag state
python -m ultron version snapshots                  # List saved snapshots (newest first)
python -m ultron version rollback <snap-id>         # Restore a saved configuration state
```

Because each standalone CLI invocation loads `.ultron/version_state.json` fresh, a completed rollback takes effect on your next command.

### Personas

| Persona | Role | Voice and tone | Accent |
| --- | --- | --- | --- |
| **ULTRON** | Strategic Autonomous Intelligence | Sharp, strategic, witty, concise, protective of your system. | `#ff3b47` |
| **JARVIS** | Executive Operations Copilot | Polite, calm, British-formal, precise, reassuring. | `#00d8ff` |
| **FRIDAY** | Adaptive Field Specialist | Warm, direct, energetic, practical. | `#ffb020` |
| **TACTICAL** | Cyber Sentry & Incident Mode | Minimal, telegraphic, security-first, zero fluff. | `#22e58b` |

Persona profiles live in [`ultron/persona/manager.py`](ultron/persona/manager.py) and define each profile's role, greeting, tone, system prompt, and accent palette. In `v0.1.0`, local replies reflect the active persona's name or greeting; the full system prompts are ready for model-backed generation.

---

## REST API

Start the FastAPI server with Uvicorn (`0.0.0.0:8000` by default):

```bash
python -m ultron serve --host 0.0.0.0 --port 8000

# Or bind strictly to loopback on your own machine:
python -m ultron serve --host 127.0.0.1 --port 8000
```

Once running, open:

- **Interactive Swagger UI:** <http://localhost:8000/docs> — explore and try every endpoint in the browser
- **ReDoc reference:** <http://localhost:8000/redoc>
- **Status JSON:** <http://localhost:8000/api/status>

> [!WARNING]
> **Keep the server on trusted networks.** The `serve` command binds to `0.0.0.0` by default and the `v0.1.0` API does not include authentication. Do not expose port `8000` directly to the public internet; use `--host 127.0.0.1` for local-only access.

### Try the API from the terminal

```bash
curl http://localhost:8000/api/status

curl -X POST http://localhost:8000/api/command \
  -H "Content-Type: application/json" \
  -d '{"message": "status report"}'

curl -X POST http://localhost:8000/api/sentry/scan

curl -X POST http://localhost:8000/api/persona \
  -H "Content-Type: application/json" \
  -d '{"persona_id": "tactical"}'
```

<details>
<summary><strong>Full REST endpoint reference</strong></summary>

<br />

| Method | Endpoint | Description |
| --- | --- | --- |
| `GET` | `/api/status` | Version, active persona, last Sentry report, detected providers, flags, and pending approval count. |
| `POST` | `/api/command` | Send `{"message": "..."}` (1–4,000 characters) through the command pipeline with HUD source metadata. |
| `GET` | `/api/personas` | Return the active persona and all available profiles. |
| `POST` | `/api/persona` | Switch persona with `{"persona_id": "jarvis"}`. |
| `POST` | `/api/sentry/scan` | Run a workspace Sentry scan and append an audit event. |
| `GET` | `/api/approvals` | List approval items; optionally filter with `?status=pending`. |
| `POST` | `/api/approvals/{approval_id}/approve` | Mark a queued item `approved` and log the decision. |
| `POST` | `/api/approvals/{approval_id}/deny` | Mark a queued item `denied` and log the decision. |
| `GET` | `/api/audit` | Return recent audit events (default limit `40`; override with `?limit=`). |
| `GET` | `/api/version` | Version metadata, feature flags, roadmap milestones, and snapshot count. |
| `POST` | `/api/version/flags` | Update a flag with `{"flag": "secret_redaction", "enabled": true}`. |
| `GET` | `/api/version/snapshots` | List saved configuration snapshots. |
| `POST` | `/api/version/snapshots` | Create a snapshot with `{"label": "baseline"}` (default label: `hud-snapshot`). |
| `POST` | `/api/version/rollback/{snap_id}` | Restore a snapshot and sync the running server's persona state. |

</details>

**Shared-state tip:** Start both CLI and server commands from the **repository root** if you want them to share `.ultron/`. Standalone CLI runs store state relative to your current working directory, while the default FastAPI app resolves its root from the source package location.

---

## Security Model

Ultron's command path follows a deterministic guardrail chain rather than trusting prompts or the model:

### 1. Secret Redactor

When `secret_redaction` is enabled (default: on), [`SecretRedactor`](ultron/security/redactor.py) replaces matches with `[REDACTED:...]` markers **before** policy evaluation and before text reaches the brain router. It covers nine categories:

`OPENAI_KEY` · `GITHUB_TOKEN` · `AWS_ACCESS_KEY` · `GOOGLE_API_KEY` · `JWT_TOKEN` · `BEARER_TOKEN` · `PRIVATE_KEY_HEADER` · `CREDIT_CARD` · `OTP_CODE`

Redaction events record only the **count and categories** in the audit log — not the raw secret values.

### 2. Safety Gatekeeper

[`SafetyGatekeeper`](ultron/security/gatekeeper.py) applies deterministic regular-expression policies to the sanitized directive:

| Decision | Example triggers | Result |
| --- | --- | --- |
| `ALLOW` | Standard questions and status requests | Passed to the brain router. |
| `APPROVE` | Recursive file deletion, `git reset --hard`, `git push --force`, package/service changes, piping downloads into a shell, outbound email/webhook phrasing | Saved to `approval_queue.json` with an ID and paused for review. |
| `BLOCK` | Disk-wipe patterns, fork bombs, privilege-escalation wipes, system credential paths (such as `.ssh/id_rsa` or `.env` strings) | Refused immediately without reaching the router. |

Policy decisions, redactions, approval resolutions, and persona changes are appended to `.ultron/audit.jsonl`. These rules are transparent guardrails — not an operating-system sandbox.

### 3. Cyber Sentry

[`CyberSentry`](ultron/security/sentry.py) inspects source, config, Markdown, shell, and environment files (up to 200 matching text/config files per scan), skipping `.git`, virtual environments, `node_modules`, `.ultron`, caches, and build directories.

It flags:

- `.env` files present in the workspace (`HIGH`, `+20` risk points)
- PEM private-key headers (`HIGH`, `+20`)
- OpenAI-style API keys, GitHub tokens, and AWS access key patterns (`CRITICAL`, `+35` each)

Total risk is capped at `100`:

| Posture | Risk score | Suggested action |
| --- | --- | --- |
| `NOMINAL` | `0–14` | Posture looks clear. |
| `GUARDED` | `15–49` | Review findings — even a single unignored `.env` file produces `GUARDED`. |
| `ELEVATED` | `50–100` | Treat as elevated exposure and remediate reported files promptly. |

For intentional synthetic tokens in tests only, append `# ultron-sentry: ignore` on the same line so the scanner ignores that match.

---

## Architecture

Both front doors call the same `UltronEngine`, keeping security checks, persona profiles, and local storage paths consistent by design.

```mermaid
flowchart TD
    CLI["Terminal CLI<br/>python -m ultron"] --> E["UltronEngine"]
    API["FastAPI Service<br/>REST and OpenAPI"] --> E

    E --> R["1. Secret Redactor"]
    R --> G{"2. Safety Gatekeeper"}
    G -->|ALLOW| B["Brain Router<br/>Offline Fast-Path"]
    G -->|APPROVE| Q["Approval Queue"]
    G -->|BLOCK| X["Directive Refused"]

    E --- P["Persona Manager"]
    E --- S["Cyber Sentry"]
    E --- V["Version Manager"]
    Q --> L[(".ultron/<br/>local state and audit log")]
    G --> L
    V --> L
```

### Codebase map

```text
ultron/
├── core/
│   ├── engine.py             # UltronEngine: single source of truth for command orchestration
│   └── config.py             # StoragePaths and .ultron directory layout
├── cli.py                    # Scriptable CLI and interactive REPL
├── api/
│   └── app.py                # FastAPI app factory (create_app) and REST routes
├── brain/
│   └── router.py             # Provider availability detection and offline fast-path logic
├── persona/
│   └── manager.py            # Persona definitions and active-profile management
├── security/
│   ├── redactor.py           # Secret, token, card, and OTP redaction
│   ├── gatekeeper.py         # Policy evaluation, approvals, and JSONL audit log
│   └── sentry.py             # Workspace scanner and posture scoring
└── versioning/
    └── manager.py            # SemVer info, feature flags, snapshots, and rollback
```

All persistent runtime files stay in **`.ultron/`** (already excluded in `.gitignore`):

| Path | Contents |
| --- | --- |
| `.ultron/version_state.json` | Active persona, active snapshot ID, and feature flags. |
| `.ultron/snapshots/snap-*.json` | Point-in-time persona and feature-flag snapshots. |
| `.ultron/approval_queue.json` | Pending and resolved approval requests. |
| `.ultron/audit.jsonl` | Append-only JSON Lines event log. |
| `.ultron/memory/` | Directory reserved for upcoming memory features (`v0.2.0`). |

### Brain router today

[`HybridBrainRouter`](ultron/brain/router.py) checks environment variables to report availability for **Google Gemini**, **Groq**, **OpenRouter**, and local **Ollama**, alongside an always-available `offline-fast-path`. In `v0.1.0`, `generate()` handles clock/date, status, security scan, version/roadmap, and greeting intents deterministically and uses `offline-fast-path` for responses — keeping local runs private, fast, and dependency-light.

---

## Roadmap

Ultron's milestones target **consumer-grade hardware** — CPU-only laptops, modest GPUs (`4–12 GB` VRAM), and Apple Silicon Macs. See [`docs/ROADMAP.md`](docs/ROADMAP.md) for detailed specifications and exit criteria.

| Version | Codename | Status | Key deliverables |
| --- | --- | --- | --- |
| `v0.1.0` | **Sentry Core** | **Current** | Version system and rollback, secret redactor, Gatekeeper, Cyber Sentry, persona switcher, router foundation, Terminal CLI, and FastAPI service. |
| `v0.2.0` | **Dual Memory Vault** | Planned | Two-tier memory with a recent-turn JSONL buffer and durable SQLite store, view/edit/delete controls, and cloud-context consent preview. |
| `v0.3.0` | **Workspace RAG** | Planned | Local SQLite FTS5 + vector retrieval with reciprocal rank fusion, optional AST weighting, and `.gitignore`/folder exclusions. |
| `v0.4.0` | **Toolbelt + MCP** | Planned | Local `stdio` MCP tool servers, server-enforced confirmations, 45-second expiring approval tokens, and soft-delete undo. |
| `v0.5.0` | **Voice Matrix** | Planned | Push-to-talk streaming voice pipeline, Echo Guard, optional wake word, and an upgraded **Rich/Textual CLI/TUI**. |
| `v0.6.0` | **Mood Engine** | Planned | Local urgency/context scoring with opt-in persona handover and focus workspace profiles. |
| `v0.7.0` | **Agent Loop** | Planned | Bounded `inspect → act → observe` loop, composable primitives, and latency/token/tool telemetry. |
| `v0.8.0` | **Self-Evolve** | Planned | Isolated Git worktree proposals, automated test and regression gates, human approval, and rollback. |
| `v0.9.0` | **Integrations** | Planned | Opt-in Gmail, Calendar, and Telegram connectors with egress logging and outbound secret scanning. |
| `v1.0.0` | **Ascension** | Planned | Compact Spotlight/Alfred-style **Tauri** overlay over FastAPI, one-command installer, and cross-platform security audit. |

---

## Development

### Run tests

```bash
python -m pytest -q
```

The [`tests/test_ultron_v01.py`](tests/test_ultron_v01.py) suite verifies secret and OTP redaction, `BLOCK`/`APPROVE` policies, snapshot rollback, workspace secret detection, and core REST routes.

### Project conventions

Contributions should follow [`AGENTS.md`](AGENTS.md), especially:

- Keep shared behavior in `UltronEngine` and preserve **engine ↔ CLI ↔ API** parity.
- Store runtime data only through `.ultron/` (`StoragePaths`), never inside source packages.
- Keep redaction before model/log boundaries and route risky actions through the Gatekeeper.
- Follow SemVer and keep `VERSION`, `CHANGELOG.md`, and the roadmap registry in `ultron/versioning/manager.py` synchronized.

### Further reading

- [`CHANGELOG.md`](CHANGELOG.md) — release notes and milestone history
- [`docs/ROADMAP.md`](docs/ROADMAP.md) — detailed technical roadmap and exit criteria
- [`docs/HUD_PLAN.md`](docs/HUD_PLAN.md) — TUI-first UX philosophy and future compact desktop overlay plan
- [`AGENTS.md`](AGENTS.md) — engineering rules and locked design decisions
- [GitHub Issues](https://github.com/migneh/Ultron/issues) — report bugs, suggest features, and track planned work

---

<div align="center">
  <sub><a href="#top">Back to top ↑</a> &nbsp;·&nbsp; Ultron is an independent project inspired by fictional AI personas and is not affiliated with Marvel.</sub>
</div>
