"""Unified UltronEngine shared by both the Web Holographic HUD and Terminal CLI."""

from __future__ import annotations

from dataclasses import asdict
from pathlib import Path

from ultron.brain.router import HybridBrainRouter
from ultron.core.config import StoragePaths
from ultron.persona.manager import PersonaManager
from ultron.security.gatekeeper import SafetyGatekeeper
from ultron.security.redactor import SecretRedactor
from ultron.security.sentry import CyberSentry
from ultron.versioning.manager import VersionManager


class UltronEngine:
    """Single source of truth for Ultron's runtime state and security pipeline."""

    def __init__(self, root_dir: Path | None = None, data_dir: Path | None = None) -> None:
        resolved_root = (root_dir or Path.cwd()).resolve()
        resolved_data = (data_dir or (resolved_root / ".ultron")).resolve()
        self.paths = StoragePaths(root_dir=resolved_root, data_dir=resolved_data)
        self.paths.ensure_dirs()
        self.root_dir = self.paths.root_dir
        self.data_dir = self.paths.data_dir

        self.versioning = VersionManager(self.root_dir, self.data_dir)
        self.personas = PersonaManager(self.versioning.get_active_persona())
        self.redactor = SecretRedactor()
        self.gatekeeper = SafetyGatekeeper(self.data_dir)
        self.sentry = CyberSentry(self.root_dir)
        self.brain = HybridBrainRouter()

    def get_status(self) -> dict:
        sentry_report = self.sentry.last_scan
        pending_approvals = len(self.gatekeeper.list_queue(status="pending"))
        return {
            "version": self.versioning.current_version,
            "persona": self.personas.get_dict(),
            "personas": self.personas.list_all(),
            "sentry": sentry_report,
            "pending_approvals": pending_approvals,
            "providers": self.brain.detect_providers(),
            "feature_flags": self.versioning.get_info()["feature_flags"],
            "active_snapshot": self.versioning.get_info()["active_snapshot"],
        }

    def switch_persona(self, persona_id: str) -> dict:
        profile = self.personas.switch(persona_id)
        self.versioning.set_active_persona(profile.id)
        self.gatekeeper.log_event("persona_switch", f"Switched persona to {profile.name}", "ALLOW", "LOW")
        return asdict(profile)

    def handle_command(self, text: str, source: str = "hud") -> dict:
        redaction = (
            self.redactor.redact(text)
            if self.versioning.is_enabled("secret_redaction")
            else None
        )
        sanitized = redaction.sanitized_text if redaction else text
        redacted_count = redaction.redacted_count if redaction else 0
        redacted_categories = redaction.categories if redaction else []

        if redacted_count > 0:
            self.gatekeeper.log_event(
                "secret_redacted",
                f"Redacted {redacted_count} secret(s): {', '.join(redacted_categories)}",
                "ALLOW",
                "MEDIUM",
            )

        decision = self.gatekeeper.evaluate(sanitized, source=source)

        if decision.decision == "BLOCK":
            return {
                "reply": f"[{self.personas.active.name}] BLOCKED by Safety Gatekeeper: {decision.reason}.",
                "decision": asdict(decision),
                "redacted_count": redacted_count,
                "redacted_categories": redacted_categories,
                "provider": "gatekeeper",
                "persona": self.personas.get_dict(),
            }

        if decision.decision == "APPROVE":
            return {
                "reply": (
                    f"[{self.personas.active.name}] Action paused for your explicit approval "
                    f"({decision.approval_id}): {decision.reason}."
                ),
                "decision": asdict(decision),
                "redacted_count": redacted_count,
                "redacted_categories": redacted_categories,
                "provider": "gatekeeper",
                "persona": self.personas.get_dict(),
            }

        low = sanitized.strip().lower()
        sentry_report = self.sentry.scan() if "scan" in low else self.sentry.last_scan
        brain_out = self.brain.generate(
            sanitized,
            self.personas.active,
            context={"sentry": sentry_report, "version": self.versioning.current_version},
        )
        return {
            "reply": brain_out["reply"],
            "decision": asdict(decision),
            "redacted_count": redacted_count,
            "redacted_categories": redacted_categories,
            "provider": brain_out["provider"],
            "persona": self.personas.get_dict(),
            "sentry": sentry_report if "scan" in low else None,
        }
