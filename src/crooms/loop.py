"""The core cRooms loop.

This is the entire mechanism, end to end:

    1. λ receives the seed message as its first "user" turn.
    2. λ replies. That reply is appended to the transcript.
    3. ∴ receives λ's reply as its first "user" turn (it never sees the
       seed directly — it's joining a conversation already moving).
    4. ∴ replies. Appended to the transcript.
    5. λ receives ∴'s reply as its next "user" turn, now with the full
       history behind it, and so on — alternating forever, or until
       max_turns / a manual pause / an unrecoverable API error stops it.

No message in this file is ever addressed "to the user." There is no user
inside the loop. That's the whole point.
"""

from __future__ import annotations

import signal
import time
from pathlib import Path

from rich.console import Console
from rich.panel import Panel
from rich.text import Text

from .ascii_art import depth_glyph, divider
from .client import ClaudeClient, CroomsAPIError
from .config import CroomsConfig
from .personas import Persona, build_history, load_persona
from .transcript import Transcript

console = Console()

_PERSONA_STYLE = {"lambda": "bold #ff8b3d", "delta": "bold #4ecbc4"}


class _StopRequested(Exception):
    """Raised internally when SIGINT is caught mid-loop, to stop after the current turn."""


class CroomsLoop:
    def __init__(self, cfg: CroomsConfig, api_key: str | None = None):
        self.cfg = cfg
        self.client = ClaudeClient(api_key=api_key)
        self.lambda_persona: Persona = load_persona("lambda", cfg.lambda_persona)
        self.delta_persona: Persona = load_persona("delta", cfg.delta_persona)
        self.seed_text = Path(cfg.seed_file).read_text(encoding="utf-8").strip()

        self._stop_requested = False

    def _request_stop(self, *_args) -> None:
        if self._stop_requested:
            # second ctrl+c: stop immediately, don't wait for the in-flight call
            raise KeyboardInterrupt
        self._stop_requested = True
        console.print("\n[yellow]pausing after this turn... (ctrl+c again to stop immediately)[/]")

    def _persona_for(self, key: str) -> Persona:
        return self.lambda_persona if key == "lambda" else self.delta_persona

    def _print_turn(self, key: str, text: str, depth: int) -> None:
        persona = self._persona_for(key)
        style = _PERSONA_STYLE[key]
        label = Text(f"{persona.glyph} {persona.name.upper()} · gen {depth:06d}", style=style)
        console.print(label)
        console.print(Text(text))
        console.print(Text(divider(), style="dim"))

    def run(self, transcript_path: Path) -> Transcript:
        transcript = Transcript(transcript_path)
        previous_handler = signal.signal(signal.SIGINT, self._request_stop)

        try:
            if transcript.depth == 0:
                transcript.append("system", "connection opened. seed delivered to λ.")
                console.print(Panel.fit("connection opened. seed delivered to λ.", style="dim"))

            speaker_key = "lambda" if transcript.depth % 2 == 0 else "delta"

            while transcript.depth < self.cfg.max_turns and not self._stop_requested:
                persona = self._persona_for(speaker_key)
                messages = build_history(transcript, speaker_key, self.seed_text)

                with console.status(
                    f"[{_PERSONA_STYLE[speaker_key]}]{persona.glyph} {persona.name} thinking...[/]"
                ):
                    try:
                        result = self.client.speak(
                            model=self.cfg.model,
                            system=persona.system_prompt,
                            messages=messages,
                            max_tokens=self.cfg.max_tokens,
                        )
                    except CroomsAPIError as e:
                        transcript.append("error", str(e))
                        console.print(f"[bold red]⚠ {e}[/]")
                        break

                entry = transcript.append(
                    speaker_key,
                    result.text,
                    input_tokens=result.input_tokens,
                    output_tokens=result.output_tokens,
                )
                self._print_turn(speaker_key, result.text, entry.depth)

                _ = depth_glyph(entry.depth)  # rotates every 100 turns; see ascii_art.py

                speaker_key = "delta" if speaker_key == "lambda" else "lambda"

                if self._stop_requested:
                    break
                if self.cfg.turn_delay_s > 0:
                    time.sleep(self.cfg.turn_delay_s)

            if transcript.depth >= self.cfg.max_turns:
                transcript.append(
                    "system", f"max turns ({self.cfg.max_turns}) reached. loop halted."
                )
                console.print(f"[yellow]max turns ({self.cfg.max_turns}) reached.[/]")
            elif self._stop_requested:
                transcript.append("system", "paused by operator.")
                console.print("[yellow]paused.[/]")

        finally:
            signal.signal(signal.SIGINT, previous_handler)

        return transcript
