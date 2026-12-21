"""SemVer version registry, feature flags, config snapshots, and rollback."""

from __future__ import annotations

import json
import uuid
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class RoadmapMilestone:
    version: str
    codename: str
    status: str
    summary: str


ROADMAP: list[RoadmapMilestone] = [
    RoadmapMilestone("0.1.0", "Sentry Core", "current", "Version system, Safety Gatekeeper, Secret Redactor, Cyber Sentry, Hybrid Router, Multi-Persona, Web HUD & Terminal CLI."),
    RoadmapMilestone("0.2.0", "Dual Memory Vault", "planned", "Model-independent portable vault (session + long-term facts), preview-before-send consent, and HUD/CLI inspector."),
    RoadmapMilestone("0.3.0", "Workspace RAG", "planned", "Local code/docs indexing (Markdown, Python, JS/TS, PDF) with fast semantic retrieval and folder exclusions."),
    RoadmapMilestone("0.4.0", "Toolbelt + MCP", "planned", "Safe file/git/test/task tools, 45s expiring confirmation tokens, soft-delete, and MCP adapter support."),
    RoadmapMilestone("0.5.0", "Voice Matrix", "planned", "Push-to-talk default, Web Speech API, CPU-friendly faster-whisper/Piper, Echo Guard, and optional Voice ID."),
    RoadmapMilestone("0.6.0", "Mood Engine", "planned", "Automatic stress/context detection with optional persona handover and workspace profiles."),
    RoadmapMilestone("0.7.0", "Agent Loop", "planned", "Composable 5-primitive spec, strict JSON tool schemas, inspect -> act -> observe loop, and latency/cost telemetry."),
    RoadmapMilestone("0.8.0", "Self-Evolve", "planned", "Guarded 5-stage self-change in isolated Git worktrees with a 1% regression gate and rollback."),
    RoadmapMilestone("0.9.0", "Integrations", "planned", "Optional Gmail, Calendar, Telegram remote bot, and morning brief connectors."),
    RoadmapMilestone("1.0.0", "Ascension", "planned", "Cross-platform desktop wrapper, floating neural orb, compact Spotlight mode, hardened security audit."),
]

DEFAULT_FLAGS: dict[str, bool] = {
    "cyber_sentry": True,
    "secret_redaction": True,
    "approval_gates": True,
    "audit_logging": True,
    "hybrid_cloud_router": False,
    "offline_fast_path": True,
    "cli_rich_colors": True,
    "hud_neural_orb": True,
}


class VersionManager:
    """Manages Ultron's version metadata, feature flags, and config snapshots."""

    def __init__(self, root_dir: Path, data_dir: Path) -> None:
        self.root_dir = root_dir
        self.data_dir = data_dir
        self.snapshots_dir = data_dir / "snapshots"
        self.state_file = data_dir / "version_state.json"
        self.snapshots_dir.mkdir(parents=True, exist_ok=True)
        self._state = self._load_state()

    @property
    def current_version(self) -> str:
        version_file = self.root_dir / "VERSION"
        if version_file.exists():
            return version_file.read_text(encoding="utf-8").strip()
        return "0.1.0"

    def _load_state(self) -> dict[str, Any]:
        if self.state_file.exists():
            try:
                data = json.loads(self.state_file.read_text(encoding="utf-8"))
                flags = {**DEFAULT_FLAGS, **data.get("feature_flags", {})}
                return {
                    "version": self.current_version,
                    "feature_flags": flags,
                    "active_persona": data.get("active_persona", "ultron"),
                    "active_snapshot": data.get("active_snapshot"),
                }
            except (json.JSONDecodeError, OSError):
                pass
        state = {
            "version": self.current_version,
            "feature_flags": dict(DEFAULT_FLAGS),
            "active_persona": "ultron",
            "active_snapshot": None,
        }
        self._save_state(state)
        return state

    def _save_state(self, state: dict[str, Any]) -> None:
        self.state_file.parent.mkdir(parents=True, exist_ok=True)
        self.state_file.write_text(json.dumps(state, indent=2), encoding="utf-8")

    def get_info(self) -> dict[str, Any]:
        return {
            "version": self.current_version,
            "codename": self._current_codename(),
            "active_persona": self._state["active_persona"],
            "active_snapshot": self._state.get("active_snapshot"),
            "feature_flags": dict(self._state["feature_flags"]),
            "roadmap": [asdict(m) for m in ROADMAP],
            "snapshot_count": len(self.list_snapshots()),
        }

    def _current_codename(self) -> str:
        for m in ROADMAP:
            if m.version == self.current_version:
                return m.codename
        return "Custom"

    def is_enabled(self, flag: str) -> bool:
        return bool(self._state["feature_flags"].get(flag, False))

    def set_flag(self, flag: str, enabled: bool) -> dict[str, Any]:
        if flag not in DEFAULT_FLAGS:
            raise ValueError(f"Unknown feature flag: {flag}")
        self._state["feature_flags"][flag] = bool(enabled)
        self._save_state(self._state)
        return {"flag": flag, "enabled": self._state["feature_flags"][flag]}

    def set_active_persona(self, persona_id: str) -> None:
        self._state["active_persona"] = persona_id
        self._save_state(self._state)

    def get_active_persona(self) -> str:
        return str(self._state.get("active_persona", "ultron"))

    def create_snapshot(self, label: str = "manual-snapshot") -> dict[str, Any]:
        snap_id = f"snap-{uuid.uuid4().hex[:8]}"
        timestamp = datetime.now(timezone.utc).isoformat()
        payload = {
            "id": snap_id,
            "label": label.strip() or "manual-snapshot",
            "version": self.current_version,
            "created_at": timestamp,
            "state": {
                "feature_flags": dict(self._state["feature_flags"]),
                "active_persona": self._state["active_persona"],
            },
        }
        snap_path = self.snapshots_dir / f"{snap_id}.json"
        snap_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        self._state["active_snapshot"] = snap_id
        self._save_state(self._state)
        return payload

    def list_snapshots(self) -> list[dict[str, Any]]:
        items: list[dict[str, Any]] = []
        for path in sorted(self.snapshots_dir.glob("snap-*.json"), reverse=True):
            try:
                items.append(json.loads(path.read_text(encoding="utf-8")))
            except (json.JSONDecodeError, OSError):
                continue
        items.sort(key=lambda x: x.get("created_at", ""), reverse=True)
        return items

    def rollback(self, snap_id: str) -> dict[str, Any]:
        snap_path = self.snapshots_dir / f"{snap_id}.json"
        if not snap_path.exists():
            raise FileNotFoundError(f"Snapshot not found: {snap_id}")
        payload = json.loads(snap_path.read_text(encoding="utf-8"))
        saved_state = payload.get("state", {})
        self._state["feature_flags"] = {**DEFAULT_FLAGS, **saved_state.get("feature_flags", {})}
        self._state["active_persona"] = saved_state.get("active_persona", "ultron")
        self._state["active_snapshot"] = snap_id
        self._save_state(self._state)
        return payload
