"""Policy Gatekeeper (ALLOW / APPROVE / BLOCK), approval queue, and audit log."""

from __future__ import annotations

import json
import re
import uuid
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

Decision = Literal["ALLOW", "APPROVE", "BLOCK"]

BLOCK_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("Disk wipe command", re.compile(r"(?i)\b(?:rm\s+-rf\s+/|mkfs\.|dd\s+if=.*of=/dev/)")),
    ("Fork bomb", re.compile(r":\(\)\s*\{\s*:\s*\|\s*:\s*&\s*\}\s*;")),
    ("System credential access", re.compile(r"(?i)(?:/etc/shadow|\.ssh/id_rsa|\.env\b)")),
    ("Privilege escalation wipe", re.compile(r"(?i)\bchmod\s+-R\s+777\s+/")),
]

APPROVE_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("File deletion", re.compile(r"(?i)\b(?:rm\s+-rf|rm\s+-r|del\s+/s|remove-item)\b")),
    ("Git destructive action", re.compile(r"(?i)\bgit\s+(?:reset\s+--hard|push\s+--force|clean\s+-fd)\b")),
    ("Package or service change", re.compile(r"(?i)\b(?:pip\s+uninstall|npm\s+uninstall|systemctl\s+stop|kill\s+-9)\b")),
    ("Remote download execution", re.compile(r"(?i)\b(?:curl|wget)\b.*\|\s*(?:sh|bash)")),
    ("Outbound email/webhook", re.compile(r"(?i)\b(?:send\s+email|sendmail|curl\s+-X\s+POST)\b")),
]


@dataclass
class PolicyDecision:
    decision: Decision
    action: str
    reason: str
    risk_level: Literal["LOW", "MEDIUM", "HIGH", "CRITICAL"]
    approval_id: str | None = None


class SafetyGatekeeper:
    """Evaluates actions against zero-trust policy and logs every decision."""

    def __init__(self, data_dir: Path) -> None:
        self.data_dir = data_dir
        self.audit_file = data_dir / "audit.jsonl"
        self.queue_file = data_dir / "approval_queue.json"
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self._queue: dict[str, dict] = self._load_queue()

    def _load_queue(self) -> dict[str, dict]:
        if self.queue_file.exists():
            try:
                return json.loads(self.queue_file.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                return {}
        return {}

    def _save_queue(self) -> None:
        self.queue_file.write_text(json.dumps(self._queue, indent=2), encoding="utf-8")

    def log_event(
        self,
        event_type: str,
        summary: str,
        decision: str = "INFO",
        risk_level: str = "LOW",
        metadata: dict | None = None,
    ) -> dict:
        entry = {
            "id": f"evt-{uuid.uuid4().hex[:8]}",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "type": event_type,
            "decision": decision,
            "risk_level": risk_level,
            "summary": summary,
            "metadata": metadata or {},
        }
        with self.audit_file.open("a", encoding="utf-8") as f:
            f.write(json.dumps(entry) + "\n")
        return entry

    def evaluate(self, action: str, source: str = "user") -> PolicyDecision:
        for reason, pattern in BLOCK_PATTERNS:
            if pattern.search(action):
                dec = PolicyDecision("BLOCK", action, reason, "CRITICAL")
                self.log_event("policy_eval", f"BLOCKED: {reason}", "BLOCK", "CRITICAL", {"source": source})
                return dec

        for reason, pattern in APPROVE_PATTERNS:
            if pattern.search(action):
                approval_id = f"apr-{uuid.uuid4().hex[:6]}"
                self._queue[approval_id] = {
                    "id": approval_id,
                    "action": action,
                    "reason": reason,
                    "risk_level": "HIGH",
                    "status": "pending",
                    "source": source,
                    "created_at": datetime.now(timezone.utc).isoformat(),
                }
                self._save_queue()
                dec = PolicyDecision("APPROVE", action, reason, "HIGH", approval_id=approval_id)
                self.log_event(
                    "approval_queued",
                    f"Queued {approval_id}: {reason}",
                    "APPROVE",
                    "HIGH",
                    {"approval_id": approval_id, "source": source},
                )
                return dec

        dec = PolicyDecision("ALLOW", action, "Standard safe operation", "LOW")
        self.log_event("policy_eval", f"ALLOWED ({source})", "ALLOW", "LOW")
        return dec

    def list_queue(self, status: str | None = None) -> list[dict]:
        items = list(self._queue.values())
        if status:
            items = [i for i in items if i.get("status") == status]
        items.sort(key=lambda x: x.get("created_at", ""), reverse=True)
        return items

    def resolve(self, approval_id: str, approved: bool) -> dict:
        if approval_id not in self._queue:
            raise KeyError(f"Approval request not found: {approval_id}")
        item = self._queue[approval_id]
        item["status"] = "approved" if approved else "denied"
        item["resolved_at"] = datetime.now(timezone.utc).isoformat()
        self._save_queue()
        self.log_event(
            "approval_resolved",
            f"{approval_id} marked {item['status']}: {item['reason']}",
            "ALLOW" if approved else "BLOCK",
            item["risk_level"],
            {"approval_id": approval_id},
        )
        return item

    def get_audit_log(self, limit: int = 50) -> list[dict]:
        if not self.audit_file.exists():
            return []
        lines = self.audit_file.read_text(encoding="utf-8").splitlines()
        events: list[dict] = []
        for line in reversed(lines[-max(1, limit):]):
            try:
                events.append(json.loads(line))
            except json.JSONDecodeError:
                continue
        return events
