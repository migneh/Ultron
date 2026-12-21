"""Cyber Security Sentry — workspace scanner and posture scorer."""

from __future__ import annotations

import re
from datetime import datetime, timezone
from pathlib import Path

SKIP_DIRS = {
    ".git", ".venv", "venv", "node_modules", "__pycache__",
    ".pytest_cache", ".ultron", "dist", "build", ".next",
}
SCAN_EXTS = {".py", ".js", ".ts", ".json", ".yaml", ".yml", ".sh", ".env", ".txt", ".md", ".toml"}

SECRET_SCAN_REGEXES: list[tuple[str, str, re.Pattern[str]]] = [
    ("Hardcoded OpenAI-style key", "CRITICAL", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b")),
    ("Hardcoded GitHub token", "CRITICAL", re.compile(r"\b(?:ghp|gho|ghu|ghs)_[A-Za-z0-9]{20,}\b")),
    ("Hardcoded AWS access key", "CRITICAL", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("Hardcoded private key block", "HIGH", re.compile(r"-----BEGIN [A-Z ]+PRIVATE KEY-----")),
]


class CyberSentry:
    """Scans the workspace for exposed secrets and risky patterns."""

    def __init__(self, root_dir: Path) -> None:
        self.root_dir = root_dir
        self._last_scan: dict | None = None

    def scan(self, max_files: int = 200) -> dict:
        findings: list[dict] = []
        scanned_files = 0

        for path in self.root_dir.rglob("*"):
            if scanned_files >= max_files:
                break
            if not path.is_file():
                continue
            if any(part in SKIP_DIRS for part in path.parts):
                continue

            rel = str(path.relative_to(self.root_dir))
            if path.name == ".env" or path.name.startswith(".env."):
                findings.append({
                    "severity": "HIGH",
                    "category": "ENV_EXPOSURE",
                    "file": rel,
                    "detail": "Environment file present in workspace; verify it is git-ignored.",
                })

            if path.suffix.lower() not in SCAN_EXTS and path.name != ".env":
                continue

            scanned_files += 1
            try:
                content = path.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue

            for title, severity, pattern in SECRET_SCAN_REGEXES:
                for match in pattern.finditer(content):
                    line_start = content.rfind("\n", 0, match.start()) + 1
                    line_end = content.find("\n", match.end())
                    line = content[line_start : len(content) if line_end == -1 else line_end]
                    if "ultron-sentry: ignore" in line:
                        continue
                    findings.append({
                        "severity": severity,
                        "category": "SECRET_LEAK",
                        "file": rel,
                        "detail": title,
                    })
                    break

        risk_score = 0
        for f in findings:
            risk_score += {"CRITICAL": 35, "HIGH": 20, "MEDIUM": 10, "LOW": 5}.get(f["severity"], 5)
        risk_score = min(100, risk_score)

        if risk_score >= 50:
            posture = "ELEVATED"
        elif risk_score >= 15:
            posture = "GUARDED"
        else:
            posture = "NOMINAL"

        result = {
            "scanned_at": datetime.now(timezone.utc).isoformat(),
            "scanned_files": scanned_files,
            "risk_score": risk_score,
            "posture": posture,
            "findings_count": len(findings),
            "findings": findings,
        }
        self._last_scan = result
        return result

    @property
    def last_scan(self) -> dict:
        if self._last_scan is None:
            return self.scan()
        return self._last_scan
