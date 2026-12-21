"""Zero-trust secret, token, OTP, and payment card redactor."""

from __future__ import annotations

import re
from dataclasses import dataclass, field


SECRET_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("OPENAI_KEY", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b")),
    ("GITHUB_TOKEN", re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{20,}\b")),
    ("AWS_ACCESS_KEY", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("GOOGLE_API_KEY", re.compile(r"\bAIza[0-9A-Za-z_-]{30,}\b")),
    ("JWT_TOKEN", re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b")),
    ("BEARER_TOKEN", re.compile(r"(?i)\bBearer\s+[A-Za-z0-9._~+/=-]{20,}")),
    ("PRIVATE_KEY_HEADER", re.compile(r"-----BEGIN [A-Z ]+PRIVATE KEY-----")),
    ("CREDIT_CARD", re.compile(r"\b(?:\d[ -]*?){13,16}\b")),
    ("OTP_CODE", re.compile(r"(?i)\b(?:otp|one[- ]time(?: password)?|verification code)(?:\s+is\s+|[:=\s]+)(\d{4,8})\b")),
]


@dataclass
class RedactionResult:
    sanitized_text: str
    redacted_count: int
    categories: list[str] = field(default_factory=list)


class SecretRedactor:
    """Scrubs sensitive credentials before text hits any LLM or log."""

    def redact(self, text: str) -> RedactionResult:
        sanitized = text
        count = 0
        categories: list[str] = []

        for label, pattern in SECRET_PATTERNS:
            matches = list(pattern.finditer(sanitized))
            if not matches:
                continue
            count += len(matches)
            if label not in categories:
                categories.append(label)
            if label == "OTP_CODE":
                sanitized = pattern.sub(lambda m: m.group(0).replace(m.group(1), "[REDACTED:OTP]"), sanitized)
            else:
                sanitized = pattern.sub(f"[REDACTED:{label}]", sanitized)

        return RedactionResult(
            sanitized_text=sanitized,
            redacted_count=count,
            categories=categories,
        )
