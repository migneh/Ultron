# Ultron UI/UX Plan — Rich CLI + Compact Spotlight HUD

Status: **Planned (Website Removed & Upgraded from 2026 Research)**  
Primary Daily Driver: **Rich / Textual CLI/TUI** (`v0.5.0`)  
Graphical Overlay Target: **Compact Spotlight/Alfred HUD** packaged with **Tauri** (`v1.0.0`)

---

## 1. Design Philosophy
Avoid intrusive full-screen "AI neon dashboard" clutter. Ultron's interface exists to **augment workflows**, not demand attention:
- **CLI/TUI first** (`Rich` / `Textual`): live status indicators (thinking / mic / posture), progress bars, command history, aliases, and scriptable JSON output.
- **Compact Spotlight Overlay** (future HUD): quick-access launcher triggered by hotkey (`Ctrl+K` / global shortcut), showing a dense status strip, last action completed, active persona, and recent log.
- **Recommended Frontend Stack**: **React** or **Vue.js** talking to our existing **FastAPI** backend, wrapped in **Tauri** for a lightweight native macOS/Linux/Windows shell (no heavy Electron bundle).

---

## 2. Core Surfaces
1. **Quick Palette (`Ctrl+K`)**: Run commands, switch personas (`ULTRON`, `JARVIS`, `FRIDAY`, `TACTICAL`), jump to views, trigger Sentry scan, or create a snapshot.
2. **Command Stream**: Clean transcript with deterministic policy tags (`ALLOW`/`APPROVE`/`BLOCK`), redacted-secret counts, and provider/latency metadata.
3. **Security & Approvals**: Risk score meter, findings list, server-enforced human confirmation prompts for irreversible actions.
4. **Memory Vault (`v0.2.0`)**: Search/filter `MemoryItem` records, view `valid_from`/`valid_to` history, edit or tombstone-delete facts, preview-before-send consent dialog.
5. **Versions & Telemetry**: Feature flags, TOML/YAML spec snapshots, Git worktree rollback controls, and MCP P50/P95/P99 latency & success-rate metrics.

---

## 3. Acceptance Criteria
- [ ] Every UI action maps 1:1 to a `python -m ultron` CLI command and FastAPI endpoint.
- [ ] Keyboard-first navigation (`Ctrl+K`, `Enter`, `Esc`).
- [ ] Zero raw secrets ever rendered in logs, prompts, or previews.
- [ ] Graceful degradation when backend, mic, or optional cloud providers are offline.
