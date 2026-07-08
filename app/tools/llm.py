"""
LLM Tool: a thin, reusable wrapper around the Groq chat-completions API.

This is the ONLY module in the project that talks to Groq directly.
Every other component (planner, executor, reflection) goes through
`LLMClient` so the model provider could be swapped without touching
the rest of the agent.
"""

from __future__ import annotations

import json
import re
from typing import Any, Dict, Optional

import httpx

from app.config import settings
from app.logger import get_logger

logger = get_logger(__name__)


class LLMError(Exception):
    """Raised when the LLM cannot produce a usable response after retries."""


class LLMClient:
    """Reusable client for calling the Groq-hosted Llama model."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
        max_retries: Optional[int] = None,
    ) -> None:
        self.api_key = api_key or settings.GROQ_API_KEY
        self.model = model or settings.GROQ_MODEL
        self.max_retries = max_retries if max_retries is not None else settings.LLM_MAX_RETRIES
        self.api_url = settings.GROQ_API_URL
        self.call_count: int = 0
        # Number of logical generate()/generate_json() invocations (retries don't
        # count extra -- they're error recovery for the same logical step). Used
        # for the demo-facing 'llm_call_count' metric.

    def _headers(self) -> Dict[str, str]:
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

    def _call(self, messages: list[Dict[str, str]], json_mode: bool = False) -> str:
        """Perform a single HTTP call to the Groq API and return raw text content."""
        if not self.api_key:
            raise LLMError("GROQ_API_KEY is not configured.")

        payload: Dict[str, Any] = {
            "model": self.model,
            "messages": messages,
            "temperature": settings.LLM_TEMPERATURE,
            "max_tokens": settings.LLM_MAX_TOKENS,
        }
        if json_mode:
            payload["response_format"] = {"type": "json_object"}

        with httpx.Client(timeout=60.0) as client:
            response = client.post(self.api_url, headers=self._headers(), json=payload)
        response.raise_for_status()
        data = response.json()
        return data["choices"][0]["message"]["content"]

    def generate(self, prompt: str, system: Optional[str] = None) -> str:
        """
        Generate free-form text from a prompt.

        Retries once (or `max_retries` times) on failure. If all attempts
        fail, raises `LLMError` with a structured message rather than
        crashing the whole request.
        """
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        attempts = self.max_retries + 1
        last_error: Optional[Exception] = None
        self.call_count += 1

        for attempt in range(1, attempts + 1):
            try:
                logger.info("LLM generate() attempt %s/%s", attempt, attempts)
                return self._call(messages)
            except Exception as exc:  # noqa: BLE001 - we want to catch and retry broadly
                last_error = exc
                logger.warning("LLM generate() attempt %s failed: %s", attempt, exc)

        raise LLMError(f"LLM generate() failed after {attempts} attempts: {last_error}")

    def generate_json(self, prompt: str, system: Optional[str] = None) -> Dict[str, Any]:
        """
        Generate a response and parse it as JSON.

        Uses Groq's JSON mode when available and falls back to extracting
        the first `{...}` or `[...]` block from the raw text if parsing
        fails, before giving up and raising `LLMError`.
        """
        json_system = (
            (system + "\n\n" if system else "")
            + "You must respond with ONLY valid JSON. No markdown fences, no prose, no explanation."
        )
        messages = [
            {"role": "system", "content": json_system},
            {"role": "user", "content": prompt},
        ]

        attempts = self.max_retries + 1
        last_error: Optional[Exception] = None
        self.call_count += 1

        for attempt in range(1, attempts + 1):
            try:
                logger.info("LLM generate_json() attempt %s/%s", attempt, attempts)
                raw = self._call(messages, json_mode=True)
                return self._parse_json(raw)
            except Exception as exc:  # noqa: BLE001
                last_error = exc
                logger.warning("LLM generate_json() attempt %s failed: %s", attempt, exc)

        raise LLMError(f"LLM generate_json() failed after {attempts} attempts: {last_error}")

    @staticmethod
    def _parse_json(raw: str) -> Dict[str, Any]:
        """Parse JSON from raw text, tolerating markdown fences or stray prose."""
        cleaned = raw.strip()
        cleaned = re.sub(r"^```(json)?", "", cleaned).strip()
        cleaned = re.sub(r"```$", "", cleaned).strip()

        try:
            return json.loads(cleaned)
        except json.JSONDecodeError:
            pass

        match = re.search(r"(\{.*\}|\[.*\])", cleaned, re.DOTALL)
        if match:
            return json.loads(match.group(1))

        raise ValueError(f"Could not parse JSON from LLM response: {raw[:200]}")
