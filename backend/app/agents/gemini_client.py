"""Shared Google Gemini API client wrapper with structured JSON output support."""

import logging
from typing import Optional, Type, TypeVar

from google import genai
from google.genai import types
from pydantic import BaseModel

from app.core.config import get_settings

logger = logging.getLogger(__name__)
T = TypeVar("T", bound=BaseModel)


class GeminiClient:
    """Thin, safe wrapper around the official google-genai SDK."""

    def __init__(self) -> None:
        self.settings = get_settings()

    @property
    def is_available(self) -> bool:
        return self.settings.has_gemini_key

    def generate_structured(
        self,
        prompt: str,
        response_schema: Type[T],
        system_instruction: Optional[str] = None,
        temperature: float = 0.2,
    ) -> Optional[T]:
        """Generate a Pydantic-validated structured JSON response via Gemini, or return None on fallback."""
        if not self.is_available:
            return None

        try:
            client = genai.Client(
                api_key=self.settings.GEMINI_API_KEY,
                http_options=types.HttpOptions(timeout=35000),
            )
            config = types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=response_schema,
                temperature=temperature,
                system_instruction=system_instruction,
            )
            response = client.models.generate_content(
                model=self.settings.GEMINI_MODEL,
                contents=prompt,
                config=config,
            )
            if getattr(response, "parsed", None) is not None:
                return response.parsed
            if getattr(response, "text", None):
                return response_schema.model_validate_json(response.text)
        except Exception as exc:
            logger.warning("Gemini structured generation failed, using fallback: %s", exc)
            return None
        return None

    def generate_text(
        self,
        prompt: str,
        system_instruction: Optional[str] = None,
        temperature: float = 0.3,
    ) -> Optional[str]:
        """Generate grounded plain text/markdown via Gemini, or return None if unavailable."""
        if not self.is_available:
            return None
        try:
            client = genai.Client(
                api_key=self.settings.GEMINI_API_KEY,
                http_options=types.HttpOptions(timeout=35000),
            )
            config = types.GenerateContentConfig(
                temperature=temperature,
                system_instruction=system_instruction,
            )
            response = client.models.generate_content(
                model=self.settings.GEMINI_MODEL,
                contents=prompt,
                config=config,
            )
            return (getattr(response, "text", None) or "").strip() or None
        except Exception as exc:
            logger.warning("Gemini text generation failed, using fallback: %s", exc)
            return None
