"""Typed workspace paths and runtime configuration for Ultron."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class StoragePaths:
    """Centralized directory layout for all persistent Ultron state."""

    root_dir: Path
    data_dir: Path

    @property
    def snapshots_dir(self) -> Path:
        return self.data_dir / "snapshots"

    @property
    def memory_dir(self) -> Path:
        return self.data_dir / "memory"

    @property
    def version_state_file(self) -> Path:
        return self.data_dir / "version_state.json"

    @property
    def audit_file(self) -> Path:
        return self.data_dir / "audit.jsonl"

    @property
    def approval_queue_file(self) -> Path:
        return self.data_dir / "approval_queue.json"

    def ensure_dirs(self) -> None:
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.snapshots_dir.mkdir(parents=True, exist_ok=True)
        self.memory_dir.mkdir(parents=True, exist_ok=True)
