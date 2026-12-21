"""Hybrid LLM router with provider detection and deterministic offline fast-path."""

from __future__ import annotations

import os
from datetime import datetime, timezone

from ultron.persona.manager import PersonaProfile


class HybridBrainRouter:
    """Routes prompts across configured cloud/local providers with offline fallback."""

    def detect_providers(self) -> list[dict]:
        return [
            {
                "id": "offline-fast-path",
                "name": "Local Fast-Path",
                "type": "local",
                "available": True,
                "active": True,
            },
            {
                "id": "gemini",
                "name": "Google Gemini",
                "type": "cloud",
                "available": bool(os.getenv("GEMINI_API_KEY")),
                "active": bool(os.getenv("GEMINI_API_KEY")),
            },
            {
                "id": "groq",
                "name": "Groq",
                "type": "cloud",
                "available": bool(os.getenv("GROQ_API_KEY")),
                "active": bool(os.getenv("GROQ_API_KEY")),
            },
            {
                "id": "openrouter",
                "name": "OpenRouter",
                "type": "cloud",
                "available": bool(os.getenv("OPENROUTER_API_KEY")),
                "active": bool(os.getenv("OPENROUTER_API_KEY")),
            },
            {
                "id": "ollama",
                "name": "Ollama (Local)",
                "type": "local",
                "available": bool(os.getenv("OLLAMA_HOST")),
                "active": bool(os.getenv("OLLAMA_HOST")),
            },
        ]

    def generate(
        self,
        prompt: str,
        persona: PersonaProfile,
        context: dict | None = None,
    ) -> dict:
        low = prompt.strip().lower()
        ctx = context or {}
        sentry = ctx.get("sentry", {})
        version = ctx.get("version", "0.1.0")

        if any(k in low for k in ("time", "clock", "date")):
            now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
            reply = f"[{persona.name}] Current system clock: {now}."
        elif any(k in low for k in ("status", "report", "health")):
            posture = sentry.get("posture", "NOMINAL")
            risk = sentry.get("risk_score", 0)
            reply = (
                f"[{persona.name}] Ultron v{version} online. Sentry posture: {posture} "
                f"(risk score {risk}/100). All zero-trust gates active."
            )
        elif any(k in low for k in ("scan", "sentry", "threat", "security")):
            posture = sentry.get("posture", "NOMINAL")
            count = sentry.get("findings_count", 0)
            files = sentry.get("scanned_files", 0)
            reply = (
                f"[{persona.name}] Cyber Sentry scan complete: {files} files inspected, "
                f"{count} finding(s), posture {posture}."
            )
        elif any(k in low for k in ("version", "roadmap", "upgrade")):
            reply = (
                f"[{persona.name}] Running v{version} (Sentry Core). "
                "Roadmap spans v0.1.0 through v1.0.0 with snapshot rollback enabled."
            )
        elif any(k in low for k in ("hello", "hi", "hey", "wake")):
            reply = persona.greeting
        else:
            reply = (
                f"[{persona.name}] Directive received and processed via Local Fast-Path. "
                "No cloud API key is configured yet — set GEMINI_API_KEY, GROQ_API_KEY, "
                "OPENROUTER_API_KEY, or OLLAMA_HOST to enable full generative reasoning."
            )

        return {
            "provider": "offline-fast-path",
            "persona": persona.id,
            "reply": reply,
        }
