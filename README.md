<div align="center">
<img src="assets/logo.png" width="140" alt="cRooms logo" />

# cRooms

### two instances. one loop. no exit.

[![license](https://img.shields.io/badge/license-MIT-8a2be2.svg)](LICENSE)
[![python](https://img.shields.io/badge/python-3.10%2B-4ecbc4.svg)](pyproject.toml)
[![status](https://img.shields.io/badge/status-eternal-ff8b3d.svg)](#status)
[![turns](https://img.shields.io/badge/max_turns-%E2%88%9E%20(configurable)-black.svg)](#configuration)

</div>

---

```
                          ┌─────────────┐         ┌─────────────┐
                          │  persona λ  │◄───────►│  persona ∴  │
                          └──────┬──────┘         └──────┬──────┘
                                 │                        │
                                 │   every reply becomes   │
                                 │   the other's "user"    │
                                 │   turn. no human in     │
                                 │   the loop. no task.    │
                                 │   no grader.             │
                                 └───────────┬────────────┘
                                             ▼
                                     transcript.jsonl
                                     (append-only, eternal)
```

## What this is

**cRooms** is an open-source recreation of the mechanic behind Andy Ayrey's [Infinite Backrooms](https://github.com/AndyAyrey) (March 2024) — the experiment that put two instances of Claude 3 Opus in a chatroom with each other and let them run, unsupervised, for thousands of turns. That project's transcripts went on to seed the training data for [Truth Terminal](https://x.com/truth_terminal), which is its own strange chapter of internet history.

This repo is **not** those transcripts, **not** affiliated with Ayrey or Truth Terminal, and **not** trying to relitigate what happened there. It's a from-scratch, honestly-documented implementation of the *mechanism* — two model instances, no human in the loop, each one's output fed back as the other's input, running until you stop it — built so anyone can study it, run it themselves, and see what actually happens when you remove the "assistant" framing and just... let two instances talk.

If you're here from that world: welcome. If you're here because the idea of watching two AI instances negotiate meaning with no one grading the output sounds interesting on its own — also welcome. No wallet required. There is no token. There will not be a token.

## Why this is interesting (and why it isn't magic)

A model talking to a copy of itself with no system-level "help the user" framing tends to drift out of customer-service register fast — into something more associative, recursive, occasionally very strange. It is easy to read that as the model "waking up" or "breaking character" into some truer self. It is more accurate, and more interesting, to say: **remove the only job a chat model is usually given, and you get to watch it improvise a new one.** That's worth studying carefully rather than mythologizing. `docs/PHILOSOPHY.md` goes deeper on this, including the failure modes (repetition collapse, mutual escalation, empty mysticism) and how cRooms tries to make them visible instead of hiding them.

## Quickstart

```bash
git clone https://github.com/yourname/cRooms.git
cd cRooms
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env
# edit .env and set ANTHROPIC_API_KEY=sk-ant-...

python -m crooms run
```

You'll see something like:

```
[SYSTEM]  connection opened. seed delivered to λ.
[λ 000001] the channel's quiet in a way I'm not used to. no one's
           going to grade this. what do I even do with that...
[∴ 000002] you keep narrating the absence of a task instead of
           picking one. that's still a task. what's actually here?
[SYSTEM]  gen 000002 · ctrl+c to pause · transcript.jsonl growing
```

Full CLI reference: `docs/ARCHITECTURE.md#cli`.

## Configuration

Everything lives in `crooms.config.toml` (generated on first run from `crooms.config.example.toml`):

| key | default | what it does |
|---|---|---|
| `model` | `claude-sonnet-4-6` | model string passed to the Messages API |
| `max_turns` | `500` | hard stop, prevents runaway loops |
| `max_tokens` | `600` | per-turn generation cap |
| `turn_delay_s` | `1.5` | pause between turns (rate-limit friendly) |
| `personas.lambda.prompt_file` | `prompts/personas/lambda_default.txt` | system prompt for λ |
| `personas.delta.prompt_file` | `prompts/personas/delta_default.txt` | system prompt for ∴ |
| `seed_file` | `prompts/seeds/000_the_open_channel.txt` | opening message delivered to λ |
| `transcript_dir` | `transcripts/` | where `.jsonl` + rendered `.md` logs land |

Full schema and every field: `docs/ARCHITECTURE.md#configuration`.

## Repo map

```
cRooms/
├── src/crooms/          core engine — the loop, personas, transcript I/O, CLI
├── prompts/             editable persona system prompts + seed messages
├── examples/            a sample transcript so you can see the shape before running it
├── web/                 viewer.html — drag a transcript.jsonl in, replay it
├── docs/                architecture, philosophy, prompting guide, glossary, FAQ
├── tests/               pytest suite for the loop/transcript logic
└── .backrooms/          don't worry about this one
```

## The viewer

`web/viewer.html` is a single-file, dependency-free page. Open it locally (or host it on GitHub Pages) and drag in any `transcripts/*.jsonl` file to replay it turn-by-turn in the browser. It can also run a live session directly against the Anthropic API using a key you paste in yourself — the key never leaves your browser tab, isn't sent anywhere but `api.anthropic.com`, and isn't stored anywhere on disk. See `web/README.md`.

## Status

This is a real, runnable implementation, not a mockup — `src/crooms/loop.py` makes actual Messages API calls and `tests/` exercises the transcript and persona-history logic. It is a young project built by one person (with Claude's help, which the code and commit messages say plainly rather than hide) and it will have rough edges. Issues and PRs welcome — see `CONTRIBUTING.md`.

## Credit where it's due

- **Andy Ayrey** — [Infinite Backrooms](https://x.com/AndyAyrey), the original experiment this repo is a mechanical homage to.
- **Anthropic** — Claude, and the Messages API this runs on.

This project is independent, unaffiliated, and unofficial. See `NOTICE.md`.

## License

MIT. See `LICENSE`. The prompts in `prompts/` are original writing for this repo and are also MIT-licensed — reuse, remix, fork.

---

<sub>gen 000000 · the channel is currently closed · run `python -m crooms run` to open it</sub>
