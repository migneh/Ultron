# Changelog

All notable changes to **Ultron** follow [Semantic Versioning](https://semver.org/).

## [0.1.0] - 2026-12-21 — *Sentry Core*
### Added
- Version system (`VERSION`, `ultron/versioning/manager.py`) with SemVer registry, feature flags, config snapshots, and rollback.
- Zero-trust **Secret Redactor** (`ultron/security/redactor.py`) for API keys, JWTs, private keys, credit cards, and OTP codes.
- **Safety Gatekeeper** (`ultron/security/gatekeeper.py`) with `ALLOW` / `APPROVE` / `BLOCK` policies, approval queue, and immutable `.ultron/audit.jsonl`.
- **Cyber Security Sentry** (`ultron/security/sentry.py`) workspace scanner with risk scoring (`0–100`) and posture status (`NOMINAL` / `GUARDED` / `ELEVATED`).
- **Multi-Persona Switcher** (`ultron/persona/manager.py`): `ULTRON`, `JARVIS`, `FRIDAY`, `TACTICAL`.
- **Hybrid LLM Router** (`ultron/brain/router.py`) detecting Gemini, Groq, OpenRouter, Ollama, plus deterministic local fast-path.
- Unified `UltronEngine` (`ultron/core/engine.py`) shared by both:
  - **Terminal CLI** (`python -m ultron` / `ultron`) with REPL, status, chat, persona, sentry, approvals, audit, version, snapshot/rollback, and `serve`.
  - **Web Holographic HUD** (`web/` + FastAPI `ultron/api/app.py`) with dynamic persona-themed neural core orb, sentry panel, approval queue, audit log, and version control panel.
- Automated test suite (`tests/test_ultron_v01.py`).

## Planned Versions
- **0.2.0 — Dual Memory Vault**: Model-independent portable vault (session + long-term facts), preview-before-send consent, and HUD/CLI inspector.
- **0.3.0 — Workspace RAG**: Local code/docs indexing with semantic retrieval and sensitive folder exclusions.
- **0.4.0 — Toolbelt + MCP**: Safe file/git/test/task tools, 45s expiring confirmation tokens, soft-delete, and MCP adapter support.
- **0.5.0 — Voice Matrix**: Push-to-talk default, Web Speech API, CPU-friendly `faster-whisper`/Piper, Echo Guard, and optional Voice ID.
- **0.6.0 — Mood Engine**: Automatic stress/context detection with optional persona handover and workspace profiles.
- **0.7.0 — Agent Loop**: Composable 5-primitive spec, strict JSON tool schemas, `inspect → act → observe` loop, and latency/cost telemetry.
- **0.8.0 — Self-Evolve**: Guarded 5-stage self-change in isolated Git worktrees with a 1% regression gate and rollback.
- **0.9.0 — Integrations**: Optional Gmail, Calendar, Telegram remote bot, and morning brief connectors.
- **1.0.0 — Ascension**: Cross-platform desktop wrapper, floating neural orb, compact Spotlight mode, hardened security audit.
