# Ultron

Autonomous desktop intelligence with **MCU Ultron persona**, **multi-persona switching**, **cyber security sentry**, **versioned snapshot/rollback system**, **Web Holographic HUD**, and **Terminal CLI**.

Current Version: **`v0.1.0` — Sentry Core**

---

## Quick Start

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 1. Terminal CLI
```bash
python -m ultron repl                        # Interactive terminal assistant
python -m ultron status                      # System, persona, and sentry posture
python -m ultron chat "status report"        # Single command
python -m ultron persona set jarvis          # Switch persona (ultron|jarvis|friday|tactical)
python -m ultron sentry scan                 # Run Cyber Security Sentry scan
python -m ultron version snapshot "baseline" # Save config snapshot
python -m ultron version rollback <snap-id>  # Rollback to snapshot
python -m ultron approve list                # Inspect approval queue
```

### 2. Web Holographic HUD
```bash
python -m ultron serve --host 0.0.0.0 --port 8000
```
Open `http://localhost:8000` in your browser. Both the **Web Holographic HUD** and **Terminal CLI** share the exact same `UltronEngine`, `.ultron/` state, audit log, and snapshot history.

---

## Expanded Version Roadmap (`v0.1.0` → `v1.0.0`)

| Version | Codename | Status | Key Deliverables |
| --- | --- | --- | --- |
| `v0.1.0` | **Sentry Core** | Current | Version system & rollback, Secret Redactor, Safety Gatekeeper (`ALLOW`/`APPROVE`/`BLOCK`), Cyber Sentry scanner, Hybrid Router, Multi-Persona (`ULTRON`, `JARVIS`, `FRIDAY`, `TACTICAL`), Web Holographic HUD + Terminal CLI |
| `v0.2.0` | **Dual Memory Vault** | Planned | Model-independent portable vault (session + long-term facts), preview-before-send consent, HUD/CLI inspector |
| `v0.3.0` | **Workspace RAG** | Planned | Local code/docs indexing (Markdown, Python, JS/TS, PDF) with semantic search and folder exclusions |
| `v0.4.0` | **Toolbelt + MCP** | Planned | Safe file/git/test/task tools, 45s expiring confirmation tokens, soft-delete, and MCP adapter support |
| `v0.5.0` | **Voice Matrix** | Planned | Push-to-talk default, Web Speech API, CPU-friendly `faster-whisper`/Piper, Echo Guard, optional Voice ID |
| `v0.6.0` | **Mood Engine** | Planned | Stress/context detection with optional persona handover and workspace profiles |
| `v0.7.0` | **Agent Loop** | Planned | Composable 5-primitive spec, strict JSON tool schemas, `inspect → act → observe` loop, latency/cost telemetry |
| `v0.8.0` | **Self-Evolve** | Planned | Guarded 5-stage self-change in isolated Git worktrees with a 1% regression gate and rollback |
| `v0.9.0` | **Integrations** | Planned | Optional Gmail, Calendar, Telegram remote bot, and morning brief connectors |
| `v1.0.0` | **Ascension** | Planned | Cross-platform desktop wrapper, floating neural orb, compact Spotlight mode, hardened security audit |

---

## Run Tests
```bash
pytest -q
```
