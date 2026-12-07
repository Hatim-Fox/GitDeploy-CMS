"""
AI Configuration Manager for GitDeploy CMS.
Persists AI provider settings to a local JSON file alongside the app data.
"""
import json
import os
from typing import Optional


# Config file stored next to the executable / project root
_CONFIG_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                            "ai_config.json")

PROVIDER_LOCAL    = "local_api"       # Local AI (http://127.0.0.1:5050 / LM Studio / Ollama)
PROVIDER_OPENAI   = "openai_compat"   # OpenAI / Groq / Ollama / LM Studio
PROVIDER_GEMINI   = "gemini"          # Google Gemini API


class AIConfig:
    """Holds and persists AI provider configuration."""

    def __init__(self):
        self.provider_type: str = PROVIDER_LOCAL
        self.api_key: str = ""
        self.base_url: str = "http://127.0.0.1:5050"
        self.model: str = ""
        self.auto_confirm_safe: bool = False   # Auto-confirm add-only operations

    # ── Serialization ─────────────────────────────────────────────────────────

    def to_dict(self) -> dict:
        return {
            "provider_type": self.provider_type,
            "api_key": self.api_key,
            "base_url": self.base_url,
            "model": self.model,
            "auto_confirm_safe": self.auto_confirm_safe,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "AIConfig":
        cfg = cls()
        cfg.provider_type      = data.get("provider_type", PROVIDER_LOCAL)
        cfg.api_key            = data.get("api_key", "")
        cfg.base_url           = data.get("base_url", "http://127.0.0.1:5050")
        cfg.model              = data.get("model", "")
        cfg.auto_confirm_safe  = data.get("auto_confirm_safe", False)
        return cfg

    # ── Persistence ───────────────────────────────────────────────────────────

    def save(self) -> None:
        try:
            with open(_CONFIG_PATH, "w", encoding="utf-8") as f:
                json.dump(self.to_dict(), f, indent=2)
        except Exception as e:
            print(f"[AIConfig] Could not save config: {e}")

    @classmethod
    def load(cls) -> "AIConfig":
        try:
            if os.path.exists(_CONFIG_PATH):
                with open(_CONFIG_PATH, "r", encoding="utf-8") as f:
                    return cls.from_dict(json.load(f))
        except Exception as e:
            print(f"[AIConfig] Could not load config: {e}")
        return cls()   # Return defaults

    # ── Helpers ───────────────────────────────────────────────────────────────

    def is_configured(self) -> bool:
        """Returns True if minimum required settings are present."""
        if self.provider_type == PROVIDER_LOCAL:
            return bool(self.base_url)
        elif self.provider_type == PROVIDER_OPENAI:
            return bool(self.api_key and self.base_url)
        elif self.provider_type == PROVIDER_GEMINI:
            return bool(self.api_key)
        return False

    def display_name(self) -> str:
        names = {
            PROVIDER_LOCAL:  "Local AI",
            PROVIDER_OPENAI: "OpenAI Compatible",
            PROVIDER_GEMINI: "Google Gemini",
        }
        return names.get(self.provider_type, self.provider_type)
