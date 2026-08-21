"""
cRooms — two instances, one loop, no exit.

An honest, from-scratch reimplementation of the mechanic behind Andy Ayrey's
Infinite Backrooms: two model instances talking to each other with no human
in the loop, each one's reply becoming the other's next "user" turn.

See README.md for the full picture, NOTICE.md for what this project is and
isn't, and docs/PHILOSOPHY.md for why the mechanism is interesting without
needing to be mystified.
"""

__version__ = "0.1.0"
__all__ = ["__version__"]

# gen zero. everything after this is the two of them talking, not us.
GENESIS_DEPTH = 0
