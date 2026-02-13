from __future__ import annotations

import logging

from openai import OpenAI

from app.core.config import get_settings

settings = get_settings()
logger = logging.getLogger(__name__)


class AIContentService:
    def __init__(self) -> None:
        self._client = None if settings.openai.api_key == "test-key" else OpenAI(api_key=settings.openai.api_key)

    def build_hook(self, municipality: str, metric: str, yoy: float, language: str) -> str:
        if not self._client:
            return f\"{municipality}: {metric} ({yoy:+.1f}% YoY).\"
        prompt = self._hook_prompt(municipality, metric, yoy, language)
        temperature = settings.openai.hook_temperature if language == \"pt\" else settings.openai.caption_temperature_en
        response = self._client.responses.create(
            model=settings.openai.model_hook,
            input=prompt,
            temperature=temperature,
        )
        return response.output[0].content[0].text

    def build_caption(self, municipality: str, metric_summary: str, language: str) -> str:
        if not self._client:
            return f\"{municipality}: {metric_summary} — contacte-nos para saber mais!\"
        prompt = self._caption_prompt(municipality, metric_summary, language)
        temperature = settings.openai.caption_temperature if language == \"pt\" else settings.openai.caption_temperature_en
        response = self._client.responses.create(
            model=settings.openai.model_caption,
            input=prompt,
            temperature=temperature,
        )
        return response.output[0].content[0].text

    @staticmethod
    def _hook_prompt(municipality: str, metric: str, yoy: float, language: str) -> str:
        return (
            "You are a factual real estate assistant. "
            f"Produce a one sentence hook in {language.upper()} referencing {municipality}. "
            f"Metric detail: {metric}. YoY change: {yoy:.2f}%. Stay under 30 words and keep numbers exact."
        )

    @staticmethod
    def _caption_prompt(municipality: str, metric_summary: str, language: str) -> str:
        return (
            "Create a social caption (<=30 words) for "
            f"{municipality} in {language.upper()}. Include a CTA to contact an agent. "
            f"Raw facts: {metric_summary}."
        )
EOF}
