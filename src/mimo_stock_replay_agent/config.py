from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    """Runtime settings loaded from environment variables."""

    mimo_api_key: str
    mimo_base_url: str
    mimo_model: str
    max_completion_tokens: int = 1800
    temperature: float = 0.2


def load_settings() -> Settings:
    """Load .env if present and return runtime settings.

    The MiMo console may show different OpenAI-compatible base URLs for API Key
    and Token Plan users, so the endpoint is deliberately configurable.
    """

    load_dotenv()
    return Settings(
        mimo_api_key=os.getenv("MIMO_API_KEY", ""),
        mimo_base_url=os.getenv("MIMO_BASE_URL", "https://api.mimo-v2.com/v1"),
        mimo_model=os.getenv("MIMO_MODEL", "mimo-v2-pro"),
        max_completion_tokens=int(os.getenv("MIMO_MAX_COMPLETION_TOKENS", "1800")),
        temperature=float(os.getenv("MIMO_TEMPERATURE", "0.2")),
    )
