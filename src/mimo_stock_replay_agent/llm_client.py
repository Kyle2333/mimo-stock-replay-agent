from __future__ import annotations

from dataclasses import dataclass

from openai import OpenAI

from .config import Settings
from .prompt import SYSTEM_PROMPT


@dataclass(frozen=True)
class LLMResult:
    content: str
    model: str
    prompt_tokens: int | None = None
    completion_tokens: int | None = None
    total_tokens: int | None = None


class MiMoReportClient:
    """Small OpenAI-compatible client wrapper for MiMo chat completions."""

    def __init__(self, settings: Settings):
        self.settings = settings

    def generate_report(self, user_prompt: str) -> LLMResult:
        if not self.settings.mimo_api_key:
            raise RuntimeError("MIMO_API_KEY is empty. Use --dry-run or configure .env.")

        client = OpenAI(api_key=self.settings.mimo_api_key, base_url=self.settings.mimo_base_url)
        response = client.chat.completions.create(
            model=self.settings.mimo_model,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
            temperature=self.settings.temperature,
            max_completion_tokens=self.settings.max_completion_tokens,
        )
        message = response.choices[0].message.content or ""
        usage = getattr(response, "usage", None)
        return LLMResult(
            content=message,
            model=self.settings.mimo_model,
            prompt_tokens=getattr(usage, "prompt_tokens", None) if usage else None,
            completion_tokens=getattr(usage, "completion_tokens", None) if usage else None,
            total_tokens=getattr(usage, "total_tokens", None) if usage else None,
        )
