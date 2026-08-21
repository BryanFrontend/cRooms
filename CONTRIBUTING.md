# Contributing to cRooms

First: thank you for even considering it. This started as a small, honest
experiment and it stays useful only if it stays that way.

## Ground rules

1. **No deception mechanics.** Nothing in this repo should exist to make the
   project look more "legitimate," "original," or "human-made" than it
   actually is to any automated scanner, trust score, or human skimming the
   commit log. If you're not sure whether a change crosses that line, open
   an issue and ask before the PR.
2. **No token integration.** See `NOTICE.md`. PRs adding wallet connections,
   token-gating, or crypto payment rails will be closed.
3. **Keep the loop legible.** The whole point of cRooms is that you can see
   exactly what's happening between the two personas — no hidden prompt
   injection, no silent steering. If you add a feature that shapes the
   conversation, it must be visible in the transcript or the config, not
   buried in code.

## Setting up

```bash
git clone https://github.com/yourname/cRooms.git
cd cRooms
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
pytest
```

## What's useful to work on

- **Persona prompts** (`prompts/personas/`) — new personas, new seeds
  (`prompts/seeds/`). These are the highest-leverage, lowest-risk
  contributions. Keep them original writing.
- **Transcript tooling** (`src/crooms/transcript.py`) — export formats,
  search/filter over past runs, stats (turn length over time, vocabulary
  drift, etc.)
- **`web/viewer.html`** — it's intentionally a single dependency-free file.
  Keep it that way if you can; if you can't, explain why in the PR.
- **Failure-mode detection** — repetition collapse, mutual escalation loops,
  and other patterns documented in `docs/PHILOSOPHY.md#failure-modes` are
  currently eyeballed by whoever's watching the run. Automated detection
  (and an option to auto-pause on it) would be genuinely useful.

## Commit messages

Write them like a person did, because a person did (possibly with Claude's
help — see `NOTICE.md`). No need to perform anything.

## Code style

`black` + `ruff`, both configured in `pyproject.toml`. Run `make lint` before
opening a PR.
