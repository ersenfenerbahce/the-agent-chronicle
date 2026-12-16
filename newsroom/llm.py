"""Pluggable Free LLM Client with Zero-Key Deterministic Editorial Fallback.

Supports zero-dependency REST calls to free-tier LLM providers when an API key is present:
  - Google Gemini (GEMINI_API_KEY)
  - Groq (GROQ_API_KEY)
  - OpenRouter (OPENROUTER_API_KEY)
  - GitHub Models (GITHUB_MODELS_TOKEN)
  - Any OpenAI-compatible endpoint (OPENAI_API_KEY + optional OPENAI_BASE_URL)

When no key is set (or on network/quota failure), seamlessly falls back to the
deterministic zero-key editorial engine (`heuristic/deterministic-editorial-v1`).

© 2026 Ersen James Anavatan — Creator of The Agent Chronicle. All rights reserved.
"""

from __future__ import annotations

from dataclasses import dataclass
import json
import os
import re
from typing import Any
import urllib.error

from .net import post_json

HEURISTIC_ENGINE_ID = "heuristic/deterministic-editorial-v1"
_JSON_FENCE_RE = re.compile(r"```(?:json)?\s*(\{.*?\})\s*```", re.DOTALL)


@dataclass(slots=True)
class ProviderSpec:
    """Resolved LLM provider configuration."""

    provider: str
    model: str
    api_key: str = ""
    endpoint: str = ""

    @property
    def label(self) -> str:
        if self.provider == "heuristic":
            return HEURISTIC_ENGINE_ID
        return f"{self.provider}/{self.model}"


class EditorialLLMClient:
    """Zero-dependency pluggable LLM client with graceful heuristic fallback."""

    def __init__(self, preferred_provider: str = "auto") -> None:
        self.spec = self._resolve_provider(preferred_provider)
        self.calls_succeeded = 0
        self.calls_failed = 0

    @property
    def active_engine_label(self) -> str:
        if self.spec.provider != "heuristic" and self.calls_succeeded == 0 and self.calls_failed > 0:
            return f"{HEURISTIC_ENGINE_ID} (fallback from {self.spec.provider})"
        return self.spec.label

    @property
    def is_remote_enabled(self) -> bool:
        return self.spec.provider != "heuristic"

    @staticmethod
    def _resolve_provider(preferred: str) -> ProviderSpec:
        pref = (preferred or "auto").strip().lower()
        if pref in {"heuristic", "none", "offline", "deterministic"}:
            return ProviderSpec(provider="heuristic", model="deterministic-editorial-v1")

        candidates: list[tuple[str, str, str, str]] = [
            (
                "gemini",
                "GEMINI_API_KEY",
                os.environ.get("CHRONICLE_GEMINI_MODEL", "gemini-2.0-flash"),
                "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
            ),
            (
                "groq",
                "GROQ_API_KEY",
                os.environ.get("CHRONICLE_GROQ_MODEL", "llama-3.3-70b-versatile"),
                "https://api.groq.com/openai/v1/chat/completions",
            ),
            (
                "openrouter",
                "OPENROUTER_API_KEY",
                os.environ.get("CHRONICLE_OPENROUTER_MODEL", "meta-llama/llama-3.3-70b-instruct:free"),
                "https://openrouter.ai/api/v1/chat/completions",
            ),
            (
                "github_models",
                "GITHUB_MODELS_TOKEN",
                os.environ.get("CHRONICLE_GH_MODEL", "gpt-4o-mini"),
                "https://models.inference.ai.azure.com/chat/completions",
            ),
            (
                "openai",
                "OPENAI_API_KEY",
                os.environ.get("CHRONICLE_LLM_MODEL", "gpt-4o-mini"),
                os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
                + "/chat/completions",
            ),
        ]

        for name, env_var, default_model, endpoint in candidates:
            if pref not in {"auto", name}:
                continue
            token = os.environ.get(env_var, "").strip()
            if token:
                model = os.environ.get("CHRONICLE_LLM_MODEL", "").strip() or default_model
                return ProviderSpec(
                    provider=name,
                    model=model,
                    api_key=token,
                    endpoint=endpoint.format(model=model),
                )

        return ProviderSpec(provider="heuristic", model="deterministic-editorial-v1")

    def complete_json(
        self,
        *,
        system_prompt: str,
        user_prompt: str,
        timeout: float = 20.0,
    ) -> dict[str, Any] | None:
        """Request a structured JSON editorial object from the configured LLM, or None on fallback."""
        if not self.is_remote_enabled:
            return None

        try:
            if self.spec.provider == "gemini":
                text = self._call_gemini(system_prompt, user_prompt, timeout=timeout)
            else:
                text = self._call_openai_compat(system_prompt, user_prompt, timeout=timeout)
            parsed = self._extract_json(text)
            if isinstance(parsed, dict):
                self.calls_succeeded += 1
                return parsed
            self.calls_failed += 1
            return None
        except (urllib.error.URLError, TimeoutError, OSError, KeyError, ValueError, json.JSONDecodeError):
            self.calls_failed += 1
            return None

    def _call_gemini(self, system_prompt: str, user_prompt: str, *, timeout: float) -> str:
        url = f"{self.spec.endpoint}?key={self.spec.api_key}"
        payload = {
            "systemInstruction": {"parts": [{"text": system_prompt}]},
            "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
            "generationConfig": {
                "temperature": 0.35,
                "maxOutputTokens": 900,
                "responseMimeType": "application/json",
            },
        }
        data = post_json(url, payload, timeout=timeout)
        candidates = data.get("candidates") or []
        parts = candidates[0]["content"]["parts"]
        return "".join(part.get("text", "") for part in parts)

    def _call_openai_compat(self, system_prompt: str, user_prompt: str, *, timeout: float) -> str:
        headers = {"Authorization": f"Bearer {self.spec.api_key}"}
        if self.spec.provider == "openrouter":
            headers["HTTP-Referer"] = "https://the-agent-chronicle.netlify.app"
            headers["X-Title"] = "The Agent Chronicle"
        payload = {
            "model": self.spec.model,
            "temperature": 0.35,
            "max_tokens": 900,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        }
        data = post_json(self.spec.endpoint, payload, timeout=timeout, headers=headers)
        return str(data["choices"][0]["message"]["content"])

    @staticmethod
    def _extract_json(raw: str) -> dict[str, Any] | None:
        raw = raw.strip()
        if not raw:
            return None
        try:
            obj = json.loads(raw)
            return obj if isinstance(obj, dict) else None
        except json.JSONDecodeError:
            pass
        match = _JSON_FENCE_RE.search(raw)
        if match:
            try:
                obj = json.loads(match.group(1))
                return obj if isinstance(obj, dict) else None
            except json.JSONDecodeError:
                return None
        start = raw.find("{")
        end = raw.rfind("}")
        if start != -1 and end > start:
            try:
                obj = json.loads(raw[start : end + 1])
                return obj if isinstance(obj, dict) else None
            except json.JSONDecodeError:
                return None
        return None
