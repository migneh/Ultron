# Changelog

Version identifiers follow the stable MAJOR.MINOR.PATCH policy in docs/VERSIONING.md.
Entries describe development work, not publication or native-platform certification.

## [Unreleased]

### Changed

- Unsafe autonomous surfaces have been narrowed or disabled; see the privileged-path tracker.
- Remaining native validation, global coverage and compatibility gates stay open.

## [0.1.1]

### Added

- Canonical `ultron` runtime package and configurable local wake model.
- Scoped operation approvals for selected privileged paths, with fake-adapter tests.
- Two-stage download receipt/publication approval and checked session inverses.
- Single-source package/CLI version reporting and preview-first release preparation.
- Windows `.cmd` shortcuts: `ultron.cmd`, `ultron-doctor.cmd`, `ultron-update.cmd`,
  `ultron-version.cmd`, `ultron-wake-config.cmd`.
- Conventional `ultron` CLI commands for starting, settings, status, diagnostics,
  version, and safe update check/preview/apply workflows; provider/API-key and wake-word
  configuration are grouped in the assistant GUI.
- `python -m ultron update` self-update command backed by `scripts/update.py`, with
  install-mode detection (editable/package/source) and semver comparison.

### Changed

- `scripts/update.py` now exposes `--dry-run`, reporting the detected install mode and
  the exact commands an update would run without applying anything.
- `ultron/__main__.py` inserts the repository root on `sys.path` for the update command,
  so `scripts.update` resolves from any working directory instead of only the repo root.
- Repository hygiene: `.gitignore` covers `.claude/`, `.claude-flow/` and the generated
  `reports/MERGED_REPORT.md`; 16 tracked `.claude-flow/` tool-state files were untracked
  so tool session state no longer changes the repository on every run.
- Removed the duplicate `ultron/dashboard/static/ultron_avatar.png`; the dashboard
  `/avatar.png` route falls back to `ultron/assets/ultron_avatar.png`.

## [0.1.0]

- Existing project version baseline retained. This entry does not assert a published release.
