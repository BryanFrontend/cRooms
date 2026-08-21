"""Persona loading and message-history construction.

The core trick of the backrooms mechanic lives in `build_history`: each
persona needs to see the *other* persona's turns as `user` messages and its
*own* past turns as `assistant` messages, so the model continues its own
voice rather than getting confused about who it is. Get this backwards and
both personas start talking like each other by turn three.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from .config import PersonaConfig
from .transcript import Transcript, TranscriptEntry


@dataclass(frozen=True)
class Persona:
    key: str  # "lambda" or "delta" — stable identifier, not for display
    name: str
    glyph: str
    system_prompt: str


def load_persona(key: str, cfg: PersonaConfig) -> Persona:
    prompt_path = Path(cfg.prompt_file)
    if not prompt_path.exists():
        raise FileNotFoundError(
            f"Persona prompt file not found: {prompt_path}. "
            f"Check crooms.config.toml under [personas.{key}]."
        )
    system_prompt = prompt_path.read_text(encoding="utf-8").strip()
    return Persona(key=key, name=cfg.name, glyph=cfg.glyph, system_prompt=system_prompt)


def build_history(transcript: Transcript, speaker_key: str, seed_text: str) -> list[dict]:
    """Build the Messages API `messages` list from `speaker_key`'s point of view.

    λ is the persona the seed message is addressed to, so on an empty
    transcript λ's history is just [{"role": "user", "content": seed}].
    ∴ never sees the seed directly — it sees λ's first reply as its own
    opening "user" turn, exactly like a human would experience joining a
    conversation already in progress.
    """
    messages: list[dict] = []

    if speaker_key == "lambda":
        messages.append({"role": "user", "content": seed_text})

    entry: TranscriptEntry
    for entry in transcript.turns():
        role = "assistant" if entry.speaker == speaker_key else "user"
        messages.append({"role": role, "content": entry.text})

    return messages
