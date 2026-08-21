"""Transcript persistence — append-only JSONL, plus rendering to Markdown.

Why JSONL and not a single JSON array: cRooms sessions are meant to be
long-running and interruptible. Appending one line per turn means a crashed
or killed process never corrupts previous turns, and `tail -f` on a running
transcript just works.
"""

from __future__ import annotations

import json
import time
from collections.abc import Iterator
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Literal

Speaker = Literal["lambda", "delta", "system", "error"]


@dataclass(frozen=True)
class TranscriptEntry:
    speaker: Speaker
    text: str
    ts: float
    depth: int
    input_tokens: int = 0
    output_tokens: int = 0

    def to_json(self) -> str:
        return json.dumps(asdict(self), ensure_ascii=False)

    @classmethod
    def from_json(cls, line: str) -> TranscriptEntry:
        return cls(**json.loads(line))


class Transcript:
    """An append-only, file-backed sequence of turns."""

    def __init__(self, path: Path):
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._entries: list[TranscriptEntry] = []
        if self.path.exists():
            self._entries = [
                TranscriptEntry.from_json(line)
                for line in self.path.read_text(encoding="utf-8").splitlines()
                if line.strip()
            ]

    def __len__(self) -> int:
        return len(self._entries)

    @property
    def depth(self) -> int:
        """Number of persona turns so far (excludes system/error entries)."""
        return sum(1 for e in self._entries if e.speaker in ("lambda", "delta"))

    def turns(self) -> Iterator[TranscriptEntry]:
        """Iterate only the persona turns, in order — what build_history() consumes."""
        for e in self._entries:
            if e.speaker in ("lambda", "delta"):
                yield e

    def all_entries(self) -> list[TranscriptEntry]:
        return list(self._entries)

    def append(
        self,
        speaker: Speaker,
        text: str,
        input_tokens: int = 0,
        output_tokens: int = 0,
    ) -> TranscriptEntry:
        entry = TranscriptEntry(
            speaker=speaker,
            text=text,
            ts=time.time(),
            depth=self.depth,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
        )
        self._entries.append(entry)
        with open(self.path, "a", encoding="utf-8") as f:
            f.write(entry.to_json() + "\n")
        return entry

    def render_markdown(self, title: str = "cRooms transcript") -> str:
        lines = [f"# {title}", ""]
        labels = {"lambda": "PERSONA λ", "delta": "PERSONA ∴", "system": "SYSTEM", "error": "ERROR"}
        for e in self._entries:
            lines.append(f"**[{labels.get(e.speaker, e.speaker.upper())} · gen {e.depth:06d}]**")
            lines.append("")
            lines.append(e.text)
            lines.append("")
            lines.append("---")
            lines.append("")
        return "\n".join(lines)

    def export_markdown(self, out_path: Path, title: str = "cRooms transcript") -> Path:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(self.render_markdown(title=title), encoding="utf-8")
        return out_path
