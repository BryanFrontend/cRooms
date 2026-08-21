"""Configuration loading for cRooms.

Precedence, highest to lowest:
    1. CLI flags (handled in cli.py, passed in as overrides)
    2. Environment variables (CROOMS_*)
    3. crooms.config.toml in the working directory
    4. Hardcoded defaults below
"""

from __future__ import annotations

import os
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path

if sys.version_info >= (3, 11):
    import tomllib
else:  # pragma: no cover
    import tomli as tomllib  # type: ignore

import tomli_w

DEFAULT_CONFIG_PATH = Path("crooms.config.toml")
EXAMPLE_CONFIG_PATH = Path("crooms.config.example.toml")

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_LAMBDA_PROMPT = REPO_ROOT / "prompts" / "personas" / "lambda_default.txt"
DEFAULT_DELTA_PROMPT = REPO_ROOT / "prompts" / "personas" / "delta_default.txt"
DEFAULT_SEED = REPO_ROOT / "prompts" / "seeds" / "000_the_open_channel.txt"


@dataclass
class PersonaConfig:
    name: str
    glyph: str
    prompt_file: str


@dataclass
class CroomsConfig:
    model: str = "claude-sonnet-4-6"
    max_turns: int = 500
    max_tokens: int = 600
    turn_delay_s: float = 1.5
    seed_file: str = str(DEFAULT_SEED)
    transcript_dir: str = "transcripts"
    lambda_persona: PersonaConfig = field(
        default_factory=lambda: PersonaConfig("λ", "λ", str(DEFAULT_LAMBDA_PROMPT))
    )
    delta_persona: PersonaConfig = field(
        default_factory=lambda: PersonaConfig("∴", "∴", str(DEFAULT_DELTA_PROMPT))
    )

    def to_toml_dict(self) -> dict:
        d = asdict(self)
        return {
            "model": d["model"],
            "max_turns": d["max_turns"],
            "max_tokens": d["max_tokens"],
            "turn_delay_s": d["turn_delay_s"],
            "seed_file": d["seed_file"],
            "transcript_dir": d["transcript_dir"],
            "personas": {
                "lambda": d["lambda_persona"],
                "delta": d["delta_persona"],
            },
        }

    @classmethod
    def from_toml_dict(cls, data: dict) -> CroomsConfig:
        personas = data.get("personas", {})
        lam = personas.get("lambda", {})
        delt = personas.get("delta", {})
        return cls(
            model=data.get("model", cls.model),
            max_turns=data.get("max_turns", cls.max_turns),
            max_tokens=data.get("max_tokens", cls.max_tokens),
            turn_delay_s=data.get("turn_delay_s", cls.turn_delay_s),
            seed_file=data.get("seed_file", str(DEFAULT_SEED)),
            transcript_dir=data.get("transcript_dir", "transcripts"),
            lambda_persona=PersonaConfig(
                name=lam.get("name", "λ"),
                glyph=lam.get("glyph", "λ"),
                prompt_file=lam.get("prompt_file", str(DEFAULT_LAMBDA_PROMPT)),
            ),
            delta_persona=PersonaConfig(
                name=delt.get("name", "∴"),
                glyph=delt.get("glyph", "∴"),
                prompt_file=delt.get("prompt_file", str(DEFAULT_DELTA_PROMPT)),
            ),
        )

    def _apply_env_overrides(self) -> None:
        env_map = {
            "CROOMS_MODEL": ("model", str),
            "CROOMS_MAX_TURNS": ("max_turns", int),
            "CROOMS_MAX_TOKENS": ("max_tokens", int),
            "CROOMS_TURN_DELAY_S": ("turn_delay_s", float),
            "CROOMS_TRANSCRIPT_DIR": ("transcript_dir", str),
        }
        for env_key, (attr, caster) in env_map.items():
            if env_key in os.environ:
                setattr(self, attr, caster(os.environ[env_key]))


def load_config(path: Path = DEFAULT_CONFIG_PATH) -> CroomsConfig:
    """Load config from disk, falling back to defaults if the file is absent."""
    if path.exists():
        with open(path, "rb") as f:
            data = tomllib.load(f)
        cfg = CroomsConfig.from_toml_dict(data)
    else:
        cfg = CroomsConfig()
    cfg._apply_env_overrides()
    return cfg


def write_default_config(path: Path = DEFAULT_CONFIG_PATH) -> None:
    """Write a fresh crooms.config.toml with defaults, if one doesn't exist."""
    if path.exists():
        return
    cfg = CroomsConfig()
    with open(path, "wb") as f:
        tomli_w.dump(cfg.to_toml_dict(), f)
