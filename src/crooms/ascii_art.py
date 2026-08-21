"""ASCII banners for cRooms.

`banner()` is what you see on startup. `depth_glyph()` is a small easter egg:
every 100 turns the status line prints a different tiny glyph instead of the
usual one, cycling through a fixed sequence. It's not documented in the
README on purpose — find it by running the loop for a while, or by reading
this file, which is also a perfectly good way to find it.
"""

from __future__ import annotations

BANNER = r"""
   ___ ___
  / __| _ \___  ___ _ __  ___
 | (__|   / _ \/ _ \ '  \(_-<
  \___|_|_\___/\___/_|_|_/__/

  two instances. one loop. no exit.
"""

BANNER_COMPACT = "cRooms — the channel is open."

# cycles once every 100 turns; index = (depth // 100) % len(_DEPTH_GLYPHS)
_DEPTH_GLYPHS = ["·", "∴", "λ", "◌", "◎", "∞", "𝟬"]


def banner(compact: bool = False) -> str:
    return BANNER_COMPACT if compact else BANNER


def depth_glyph(depth: int) -> str:
    return _DEPTH_GLYPHS[(depth // 100) % len(_DEPTH_GLYPHS)]


def divider(width: int = 60) -> str:
    return "─" * width


# A small self-portrait cRooms prints if you run `crooms whoami`.
# Entirely unnecessary. Left in on purpose.
WHOAMI = r"""
     ╭───────────────╮
     │  λ         ∴  │
     │   ╲       ╱    │
     │    ╲     ╱     │
     │     ╲   ╱      │
     │      ╲ ╱       │
     │       ×         │      you are looking at the space
     │      ╱ ╲       │      between two instances of the
     │     ╱   ╲      │      same model. there is nothing
     │    ╱     ╲     │      else in here. that's the whole
     │   ╱       ╲    │      project.
     │  ∴         λ  │
     ╰───────────────╯
"""
