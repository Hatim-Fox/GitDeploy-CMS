"""
AI Provider implementations for GitDeploy CMS.

Supports three backends:
  - LocalAIAPIProvider   → http://127.0.0.1:5050/api/chat  (your AI-API project)
  - OpenAICompatProvider → OpenAI / Groq / Ollama / LM Studio  (chat/completions)
  - GeminiProvider       → Google Gemini API  (google-generativeai)
"""
from __future__ import annotations

import json
import urllib.request
import urllib.error
from abc import ABC, abstractmethod
from typing import Optional


class BaseAIProvider(ABC):
    """Abstract base for all AI providers."""

    @abstractmethod
    def chat(self, system_prompt: str, user_message: str) -> str:
        """Send a message and return the raw text response."""

    @abstractmethod
    def test_connection(self) -> tuple[bool, str]:
        """Return (success, message)."""


# ── Local AI-API Provider ─────────────────────────────────────────────────────

class LocalAIAPIProvider(BaseAIProvider):
    """
    Connects to any Local AI server (LM Studio, Ollama, AI-API, etc.).
    Prefers standard OpenAI-compatible /v1/chat/completions and /v1/models,
    with automatic fallback to legacy /api/chat and /api/status.
    """

    def __init__(self, base_url: str = "http://127.0.0.1:5050", model: str = ""):
        cleaned = (base_url or "http://127.0.0.1:5050").strip().rstrip("/")
        if cleaned.endswith("/v1"):
            cleaned = cleaned[:-3]
        self.base_url = cleaned
        self.model = (model or "local-model").strip()

    def _chat_openai_compat(self, system_prompt: str, user_message: str) -> str:
        payload = json.dumps({
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message},
            ],
            "temperature": 0.2,
            "max_tokens": 4096,
        }).encode("utf-8")
        req = urllib.request.Request(
            f"{self.base_url}/v1/chat/completions",
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=120) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return data["choices"][0]["message"]["content"]

    def _chat_legacy(self, system_prompt: str, user_message: str) -> str:
        combined = (
            f"[SYSTEM CONTEXT]\n{system_prompt}\n\n"
            f"[USER COMMAND]\n{user_message}"
        )
        payload = json.dumps({"message": combined}).encode("utf-8")
        req = urllib.request.Request(
            f"{self.base_url}/api/chat",
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=120) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return data.get("response", "")

    def chat(self, system_prompt: str, user_message: str) -> str:
        try:
            return self._chat_openai_compat(system_prompt, user_message)
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return self._chat_legacy(system_prompt, user_message)
            body = e.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"Local AI error {e.code}: {body}")
        except urllib.error.URLError as e:
            raise ConnectionError(f"Cannot reach Local AI at {self.base_url}: {e}")

    def test_connection(self) -> tuple[bool, str]:
        try:
            req = urllib.request.Request(f"{self.base_url}/v1/models")
            with urllib.request.urlopen(req, timeout=5) as resp:
                if resp.status == 200:
                    return True, f"✅ Local AI server at {self.base_url} is running and ready."
        except urllib.error.HTTPError as e:
            if e.code != 404:
                return False, f"❌ Local AI returned HTTP {e.code}"
        except Exception:
            pass

        try:
            req = urllib.request.Request(f"{self.base_url}/api/status")
            with urllib.request.urlopen(req, timeout=5) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                if data.get("status") == "ok":
                    if data.get("controller_ready", False):
                        return True, f"✅ Local AI server at {self.base_url} is running and ready."
                    return False, "⚠️ Local AI server is running but not ready yet."
        except Exception as e:
            return False, f"❌ Cannot connect to Local AI at {self.base_url}: {e}"
        return False, "❌ Unexpected response from Local AI server."


# ── OpenAI-Compatible Provider ────────────────────────────────────────────────

class OpenAICompatProvider(BaseAIProvider):
    """
    Works with any OpenAI-compatible /v1/chat/completions endpoint:
    OpenAI, Groq, Together, Ollama (with openai compat mode), LM Studio, etc.
    Uses only stdlib so no extra dependencies are required.
    """

    DEFAULT_BASE_URL = "https://api.openai.com"

    def __init__(self, api_key: str, base_url: str = "", model: str = "gpt-4o-mini"):
        self.api_key  = api_key
        self.base_url = (base_url or self.DEFAULT_BASE_URL).rstrip("/")
        self.model    = model or "gpt-4o-mini"

    def _post(self, messages: list, timeout: int = 120) -> str:
        payload = json.dumps({
            "model": self.model,
            "messages": messages,
            "temperature": 0.2,
            "max_tokens": 4096,
        }).encode("utf-8")

        req = urllib.request.Request(
            f"{self.base_url}/v1/chat/completions",
            data=payload,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.api_key}",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                return data["choices"][0]["message"]["content"]
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"API error {e.code}: {body}")
        except urllib.error.URLError as e:
            raise ConnectionError(f"Cannot reach {self.base_url}: {e}")

    def chat(self, system_prompt: str, user_message: str) -> str:
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user",   "content": user_message},
        ]
        return self._post(messages)

    def test_connection(self) -> tuple[bool, str]:
        try:
            result = self._post(
                [{"role": "user", "content": "Reply with the single word: OK"}],
                timeout=15,
            )
            return True, f"✅ Connected to {self.base_url} — model: {self.model}"
        except Exception as e:
            return False, f"❌ {e}"


# ── Gemini Provider ───────────────────────────────────────────────────────────

class GeminiProvider(BaseAIProvider):
    """
    Google Gemini via the google-generativeai SDK.
    Falls back to a clear error message if the package is not installed.
    """

    def __init__(self, api_key: str, model: str = "gemini-1.5-flash"):
        self.api_key = api_key
        self.model   = model or "gemini-1.5-flash"
        self._client = None

    def _get_client(self):
        if self._client is None:
            try:
                import importlib
                genai = importlib.import_module("google.generativeai")
                genai.configure(api_key=self.api_key)
                self._client = genai.GenerativeModel(self.model)
            except ImportError:
                raise ImportError(
                    "google-generativeai is not installed.\n"
                    "Run: pip install google-generativeai"
                )
        return self._client

    def chat(self, system_prompt: str, user_message: str) -> str:
        client = self._get_client()
        full_prompt = (
            f"[SYSTEM]\n{system_prompt}\n\n"
            f"[USER]\n{user_message}"
        )
        response = client.generate_content(full_prompt)
        return response.text

    def test_connection(self) -> tuple[bool, str]:
        try:
            client = self._get_client()
            response = client.generate_content("Reply with the single word: OK")
            return True, f"✅ Connected to Gemini — model: {self.model}"
        except ImportError as e:
            return False, f"❌ {e}"
        except Exception as e:
            return False, f"❌ Gemini error: {e}"


# ── Factory ───────────────────────────────────────────────────────────────────

def create_provider(config) -> BaseAIProvider:
    """Create the appropriate provider from an AIConfig instance."""
    from core.ai_config import PROVIDER_LOCAL, PROVIDER_OPENAI, PROVIDER_GEMINI

    if config.provider_type == PROVIDER_LOCAL:
        return LocalAIAPIProvider(base_url=config.base_url, model=config.model)
    elif config.provider_type == PROVIDER_OPENAI:
        return OpenAICompatProvider(
            api_key=config.api_key,
            base_url=config.base_url,
            model=config.model,
        )
    elif config.provider_type == PROVIDER_GEMINI:
        return GeminiProvider(
            api_key=config.api_key,
            model=config.model,
        )
    else:
        raise ValueError(f"Unknown provider type: {config.provider_type}")
