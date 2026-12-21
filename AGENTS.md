# Ultron — Engineering & Agent Guidelines

This repository follows the **`mattpocock/skills`** workflow (`setup-matt-pocock-skills`, `improve-codebase-architecture`, `tdd`).

## Project Conventions
- **Issue Tracker**: GitHub Issues (`migneh/Ultron`)
- **UI + CLI Parity**: Every capability lives in `ultron/core/engine.py` (`UltronEngine`) and is exposed identically through both the **FastAPI Web HUD** (`ultron/api/app.py` + `web/`) and the **Terminal CLI** (`ultron/cli.py`).
- **Storage Layout**: All runtime state lives under `.ultron/` via `StoragePaths` (`ultron/core/config.py`) — never scatter data files into source packages.
- **Zero-Trust Security**:
  - Secret/OTP/token redaction runs before prompts hit any LLM or log.
  - Destructive or risky actions go through `SafetyGatekeeper` (`ALLOW` / `APPROVE` / `BLOCK`).
  - All policy decisions and mutations append to `.ultron/audit.jsonl`.
  - Use `# ultron-sentry: ignore` on intentional synthetic test tokens so `CyberSentry` keeps signal-to-noise high.
- **Versioning**: Follow SemVer in `VERSION`, update `CHANGELOG.md`, and keep `ROADMAP` in `ultron/versioning/manager.py` in sync.

## v0.2.0 Decisions (Locked)
- **Memory Storage**: Plain JSON / SQLite under `.ultron/memory/` (human-readable & debuggable).
- **Memory Consent**: Auto-save with full view / edit / delete controls in both HUD and CLI.

## Verification
```bash
.venv/bin/python -m pytest -q
.venv/bin/python -m ultron status
```
