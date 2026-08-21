"""Thin wrapper around the Anthropic Messages API.

Kept deliberately small — cRooms doesn't need streaming, tool use, or
multimodal input for the core loop. If you want to extend it (vision-seeded
conversations, tool-using personas, etc.) this is the file to start from.
"""

from __future__ import annotations

import os
from dataclasses import dataclass

from anthropic import Anthropic, APIError, APIStatusError


class CroomsAPIError(RuntimeError):
    """Raised when the Anthropic API call fails in a way the loop can't recover from."""


@dataclass
class TurnResult:
    text: str
    stop_reason: str | None
    input_tokens: int
    output_tokens: int


class ClaudeClient:
    """Wraps a single Anthropic client and exposes a `speak` method the loop calls per turn."""

    def __init__(self, api_key: str | None = None):
        key = api_key or os.environ.get("ANTHROPIC_API_KEY")
        if not key:
            raise CroomsAPIError(
                "No ANTHROPIC_API_KEY found. Set it in .env or your environment. "
                "See .env.example."
            )
        self._client = Anthropic(api_key=key)

    def speak(
        self,
        *,
        model: str,
        system: str,
        messages: list[dict],
        max_tokens: int,
    ) -> TurnResult:
        """Make one Messages API call and return the persona's reply."""
        try:
            response = self._client.messages.create(
                model=model,
                system=system,
                messages=messages,
                max_tokens=max_tokens,
            )
        except APIStatusError as e:
            raise CroomsAPIError(f"API error {e.status_code}: {e.message}") from e
        except APIError as e:
            raise CroomsAPIError(f"API error: {e}") from e

        text_blocks = [b.text for b in response.content if getattr(b, "type", None) == "text"]
        text = "\n".join(text_blocks).strip() or "[empty response]"

        return TurnResult(
            text=text,
            stop_reason=response.stop_reason,
            input_tokens=response.usage.input_tokens,
            output_tokens=response.usage.output_tokens,
        )
