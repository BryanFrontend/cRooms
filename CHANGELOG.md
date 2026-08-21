# Changelog

All notable changes to this project are documented here.
Format loosely follows [Keep a Changelog](https://keepachangelog.com/).

## [0.1.0] — initial channel open

### Added
- Core loop engine (`src/crooms/loop.py`): alternates two personas, builds
  each one's message history from its own point of view, enforces
  `max_turns` and per-call `max_tokens`.
- CLI (`python -m crooms`) with `run`, `resume`, `export`, and `personas`
  subcommands.
- Append-only `.jsonl` transcript format plus rendered Markdown export.
- Two default personas (`λ` and `∴`) and three seed prompts, all original
  writing for this repo.
- `web/viewer.html` — static, dependency-free transcript replayer with
  optional bring-your-own-key live mode.
- Docs: `ARCHITECTURE.md`, `PHILOSOPHY.md`, `PROMPTING_GUIDE.md`,
  `GLOSSARY.md`, `FAQ.md`.
- Test suite covering transcript round-tripping and per-persona history
  construction.

### Notes
- No token. No plans for one. See `NOTICE.md`.
