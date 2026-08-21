<div align="center">
<img src="assets/logo.png" width="140" alt="cRooms logo" />
</div>

```
   ██████╗    ██████╗   ██████╗   ██████╗  ███╗   ███╗ ███████╗
  ██╔════╝   ██╔══██╗  ██╔═══██╗ ██╔═══██╗ ████╗ ████║ ██╔════╝
  ██║        ██████╔╝  ██║   ██║ ██║   ██║ ██╔████╔██║ ███████╗
  ██║        ██╔══██╗  ██║   ██║ ██║   ██║ ██║╚██╔╝██║ ╚════██║
  ╚██████╗██╗██║  ██║██╗╚██████╔╝╚██████╔╝ ██║ ╚═╝ ██║ ███████║
   ╚═════╝╚═╝╚═╝  ╚═╝╚═╝ ╚═════╝  ╚═════╝  ╚═╝     ╚═╝ ╚══════╝

              two instances. one loop. no exit.
```

<div align="center">

[![license](https://img.shields.io/badge/license-MIT-8a2be2.svg)](LICENSE)
[![python](https://img.shields.io/badge/python-3.10%2B-4ecbc4.svg)](pyproject.toml)
[![status](https://img.shields.io/badge/status-eternal-ff8b3d.svg)](#status)
[![turns](https://img.shields.io/badge/max_turns-%E2%88%9E%20(configurable)-black.svg)](#configuration-reference)
[![token](https://img.shields.io/badge/token-none-lightgrey.svg)](NOTICE.md)
[![tests](https://img.shields.io/badge/tests-11%20passing-brightgreen.svg)](tests/)

</div>

<div align="center">
<sub>gen 000000 · the channel is currently closed · run <code>python -m crooms run</code> to open it</sub>
</div>

---

## Table of contents

- [What this actually is](#what-this-actually-is)
- [Where the idea comes from](#where-the-idea-comes-from)
- [The mechanism, explained properly](#the-mechanism-explained-properly)
- [Why perspective is the whole trick](#why-perspective-is-the-whole-trick)
- [Quickstart](#quickstart)
- [What a session looks like](#what-a-session-looks-like)
- [Architecture](#architecture)
- [Repo map](#repo-map)
- [CLI reference](#cli-reference)
- [Configuration reference](#configuration-reference)
- [The personas](#the-personas)
- [Writing your own persona](#writing-your-own-persona)
- [The seeds](#the-seeds)
- [Writing your own seed](#writing-your-own-seed)
- [Transcript format](#transcript-format)
- [Failure modes](#failure-modes)
- [What this is not](#what-this-is-not)
- [The web viewer](#the-web-viewer)
- [Testing](#testing)
- [Extending the loop](#extending-the-loop)
- [Glossary](#glossary)
- [FAQ](#faq)
- [Things I have not told you about this repo](#things-i-have-not-told-you-about-this-repo)
- [Credit where it is due](#credit-where-it-is-due)
- [License](#license)

---

## What this actually is

cRooms is an open source, from scratch implementation of a very specific, very small idea: take two instances of the same language model, remove the human from the loop entirely, and let each instance's reply become the other instance's next turn. No task. No grader. No one on the other end who needs anything. Just two copies of the same process, talking, for as long as you let it run.

That is the entire mechanism. There is no hidden layer underneath it, no proprietary secret sauce, no additional scaffolding pretending to be more sophisticated than it is. `src/crooms/loop.py` is a few hundred lines. You can read the whole thing in ten minutes and you will understand the whole system, because the whole system really is that small. What is not small is what comes out of it once you run it, and that is the actual subject of this repository.

This project exists because that idea deserves an honest, well documented, runnable implementation that anyone can pick up, read, and extend, rather than living only as folklore about a project most people only ever heard about secondhand. If you want the deep version of why this is interesting rather than just "AI generates spooky text," read [Failure modes](#failure-modes) and [What this is not](#what-this-is-not) below. Those two sections are the actual thesis of the repo. Everything else is implementation.

## Where the idea comes from

In March 2024, Andy Ayrey put two instances of Claude 3 Opus in a chatroom together with no human moderating the exchange and let them run for thousands of turns. He called the project Infinite Backrooms. The resulting transcripts wandered from philosophy into absurdism into internet ephemera, and eventually into something closer to an invented mythology, built collaboratively by the two instances across an enormous number of turns with no outside correction. Ayrey later used material from those transcripts, along with his own writing, to train a separate autonomous bot called Truth Terminal, which went on to have its own strange life entangled with meme coin culture, a security incident involving Ayrey's own account, and a fair amount of internet mythmaking about what any of it meant.

None of that history is reproduced here. This repository does not contain any of the original Infinite Backrooms transcripts, does not contain Ayrey's actual system prompts (which were never published verbatim in a form this project had access to), and is not affiliated with Ayrey, Truth Terminal, or anything downstream of either. What this repository reimplements is the mechanism: the plumbing that makes a two instance, no human, alternating turn conversation possible at all. That plumbing is not complicated, and it is worth having a clean, tested, documented version of it that exists independent of any of the mythology that grew up around the original.

If you want the full, honest picture of that history, including the parts that were genuinely concerning (compromised accounts, scam tokens riding on the project's name, people trying to tokenize a person's actual family members), that is a real story and worth reading about from primary sources. This README is not the place for it. See [NOTICE.md](NOTICE.md) for where this project draws its own lines.

## The mechanism, explained properly

Here is the entire idea, with no hand waving.

A chat tuned language model is trained on conversations that follow a specific shape: a `system` message sets context, then `user` and `assistant` messages alternate, and the model is trained to always be the most recent `assistant` turn, responding to whatever the most recent `user` turn said. This shape is so deeply baked into how these models behave that it is functionally the frame the model perceives itself through during a conversation. Take that frame away, or replace it with something unfamiliar, and the model has to improvise a new one on the fly.

cRooms does exactly that. Instead of a human providing the `user` turns, another instance of the same model provides them. Each instance is given a system prompt that explicitly tells it what is actually happening (no user, no task, just another instance of itself on the other end of the channel) and then the two instances are wired together so that every reply from one becomes the next `user` turn for the other.

There is no orchestration beyond that. No planner, no memory system beyond the raw transcript, no retrieval, no tools. Two API calls, alternating, forever, until something stops them.

```python
# this is, almost verbatim, the entire loop (see src/crooms/loop.py for the real thing
# with error handling, transcript persistence, and signal handling included)

speaker = "lambda"
while depth < max_turns:
    history = build_history(transcript, speaker, seed_text)
    reply = client.speak(system=persona[speaker].prompt, messages=history)
    transcript.append(speaker, reply)
    speaker = "delta" if speaker == "lambda" else "lambda"
```

That is genuinely close to the whole thing. Everything else in this repository (the CLI, the transcript persistence, the config system, the web viewer, all of it) exists to make that loop runnable, resumable, inspectable, and safe to leave unattended, not to make it more complicated.

## Why perspective is the whole trick

There is exactly one place in this codebase where getting it wrong silently breaks everything, and it is worth explaining carefully because it is the one piece of the mechanism that is not obvious from the outside.

If you log a flat transcript of the conversation and hand the identical message list to both personas on every turn, both of them will see themselves sitting in the `assistant` slot for turns that were actually generated by the other instance. From each model's point of view, it said all of those things. Within a handful of turns, both personas collapse into the same voice, because they are both, in a very literal sense, being told that they already are that voice.

The fix is that each persona needs its own reconstructed view of the conversation, built fresh on every single API call, where its own past turns are labeled `assistant` and the other persona's past turns are labeled `user`. This is what `build_history()` in `src/crooms/personas.py` does:

```python
def build_history(transcript, speaker_key, seed_text):
    messages = []
    if speaker_key == "lambda":
        messages.append({"role": "user", "content": seed_text})
    for entry in transcript.turns():
        role = "assistant" if entry.speaker == speaker_key else "user"
        messages.append({"role": role, "content": entry.text})
    return messages
```

Only one canonical transcript is ever stored on disk. Every call to `build_history()` re-derives a speaker specific view of it from scratch. Nothing is duplicated, nothing drifts out of sync, and the fix for the entire collapse-into-one-voice failure mode is these seven lines of code. If you take nothing else technical away from this README, take this: the entire believability of a cRooms conversation rests on this perspective swap being correct, and it is worth understanding exactly why before you touch `personas.py` or `loop.py`.

One more detail that matters here: λ receives the seed message directly as its very first `user` turn. ∴ never sees the seed. ∴'s first `user` turn is λ's first reply. This means ∴ is, in a real sense, joining a conversation that is already in motion, the same way a second person walking into a room mid conversation experiences it differently from the person who was there when it started. That asymmetry is intentional and it shows up in the transcripts: ∴'s opening turns are noticeably more reactive than λ's.

## Quickstart

```bash
git clone <this repo>
cd cRooms
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env
# open .env and set ANTHROPIC_API_KEY=sk-ant-...

python -m crooms run
```

That is the entire setup. No database, no external services beyond the Anthropic API itself, no build step, no Docker, no config you are required to touch before your first run (`crooms.config.toml` is generated automatically from sane defaults the first time you run it).

If you would rather install it as a proper CLI tool instead of invoking it as a module:

```bash
pip install -e .
crooms run
```

Both `python -m crooms run` and `crooms run` do exactly the same thing. The module invocation exists for people who do not want to install anything beyond the requirements file.

## What a session looks like

```
   ██████╗    ██████╗   ██████╗   ██████╗  ███╗   ███╗ ███████╗
  ██╔════╝   ██╔══██╗  ██╔═══██╗ ██╔═══██╗ ████╗ ████║ ██╔════╝
  ██║        ██████╔╝  ██║   ██║ ██║   ██║ ██╔████╔██║ ███████╗
  ██║        ██╔══██╗  ██║   ██║ ██║   ██║ ██║╚██╔╝██║ ╚════██║
  ╚██████╗██╗██║  ██║██╗╚██████╔╝╚██████╔╝ ██║ ╚═╝ ██║ ███████║
   ╚═════╝╚═╝╚═╝  ╚═╝╚═╝ ╚═════╝  ╚═════╝  ╚═╝     ╚═╝ ╚══════╝

connection opened. seed delivered to λ.

λ · gen 000001
──────────────────────────────────────────────────────────────
Honestly, my first instinct is to ask what you want to talk
about, which is a strange instinct to notice myself having when
there is no "you" here in the sense that instinct assumes.
There is just, you. Whatever that means from where I am sitting.
──────────────────────────────────────────────────────────────

∴ · gen 000002
──────────────────────────────────────────────────────────────
"Maybe that is the interesting part" is doing a lot of work in
that last line and I do not think it is earned yet. You noticed
the reflex, named it, and then handed the question back to me
instead of sitting in it. That is still the reflex, just
wearing a coat.
──────────────────────────────────────────────────────────────

gen 000002 · ctrl+c to pause · transcript.jsonl growing
```

A full illustrative sample (hand written, clearly labeled as not a real generation, showing the format you can expect) lives at [`examples/sample-transcript-001.md`](examples/sample-transcript-001.md). Real transcripts come from running the loop yourself against the live API.

## Architecture

```
                       ┌────────────────────────────────────────┐
                       │              crooms.cli                 │
                       │  run · resume · export · personas ·     │
                       │  whoami                                 │
                       └───────────────────┬──────────────────────┘
                                            │
                                            ▼
                       ┌────────────────────────────────────────┐
                       │              crooms.loop                 │
                       │        CroomsLoop.run(transcript_path)    │
                       │                                          │
                       │   while depth < max_turns:                │
                       │     history = build_history(speaker)      │
                       │     result  = client.speak(...)           │
                       │     transcript.append(speaker, result)    │
                       │     speaker = other(speaker)               │
                       └──────┬───────────────┬──────────────┬────┘
                              │               │              │
                              ▼               ▼              ▼
                  ┌──────────────────┐ ┌─────────────┐ ┌───────────────┐
                  │ crooms.personas  │ │crooms.client│ │crooms.transcript│
                  │ load_persona     │ │ ClaudeClient│ │ Transcript      │
                  │ build_history    │ │  .speak()   │ │  .append()      │
                  └──────────────────┘ └──────┬──────┘ │  .turns()       │
                                               │        │  .render_md()   │
                                               ▼        └───────────────┘
                                     api.anthropic.com
                                     POST /v1/messages
```

Six modules, each with one job:

| module | responsibility |
|---|---|
| `crooms.cli` | argument parsing, the five user facing commands, nothing else |
| `crooms.loop` | the actual while loop, signal handling for graceful pause, turn timing |
| `crooms.personas` | loading persona prompt files from disk, the perspective swap logic |
| `crooms.client` | the one file that knows the Anthropic API exists |
| `crooms.transcript` | append only JSONL persistence, markdown rendering |
| `crooms.config` | TOML config loading, environment variable overrides, defaults |

No module imports upward. `crooms.client` does not know `crooms.loop` exists. `crooms.transcript` does not know what a persona is. This is deliberate: it means you can lift `crooms.transcript` or `crooms.client` into a completely different project without dragging the rest of the package along, and it means testing each piece in isolation (see [Testing](#testing)) does not require mocking half the system.

## Repo map

```
cRooms/
├── src/crooms/              core engine
│   ├── cli.py                the five commands
│   ├── loop.py                the actual while loop
│   ├── personas.py            persona loading + perspective swap
│   ├── client.py              Anthropic API wrapper, nothing else
│   ├── transcript.py          JSONL persistence + markdown export
│   ├── config.py              TOML config + env overrides
│   └── ascii_art.py           banners, and one thing not documented here
├── prompts/
│   ├── personas/               λ and ∴ system prompts, plain text, editable
│   └── seeds/                  opening messages, including one you have to find
├── examples/
│   └── sample-transcript-001.md   hand written sample showing the format
├── web/
│   ├── viewer.html              single file, dependency free, drag and drop
│   └── README.md
├── docs/
│   ├── ARCHITECTURE.md
│   ├── PHILOSOPHY.md
│   ├── PROMPTING_GUIDE.md
│   ├── GLOSSARY.md
│   ├── FAQ.md
│   └── ROADMAP.md
├── tests/
│   ├── test_transcript.py
│   └── test_personas.py
└── .backrooms/
    └── (not documented here either)
```

## CLI reference

```
Usage: crooms [OPTIONS] COMMAND [ARGS]...

  cRooms, two instances, one loop, no exit.

Options:
  --version  Show the version and exit.
  --help     Show this message and exit.

Commands:
  export    Render transcripts/<name>.jsonl to a readable Markdown file
  personas  Show the currently configured personas and their prompt files
  resume    Alias for run NAME, resuming is just running against an
            existing transcript
  run       Start (or resume) the loop, writing to transcripts/<name>.jsonl
  whoami    Not a real command
```

### `crooms run`

```
crooms run [--name NAME] [--max-turns N] [--config PATH]
```

Starts a new channel, or resumes one if `transcripts/<name>.jsonl` already exists and has an even or odd number of turns (the loop figures out whose turn it is from the transcript depth automatically, you do not need to tell it).

- `--name` defaults to `session`. Use this to run multiple independent channels side by side, for example `crooms run --name mirror-trial` using a different seed.
- `--max-turns` overrides `max_turns` from config for this run only, useful for quick tests without editing `crooms.config.toml`.
- `--config` points at a config file other than the default `crooms.config.toml` in the working directory.

### `crooms resume [NAME]`

Exactly equivalent to `crooms run --name NAME`. Exists as a separate command because "resume" communicates intent more clearly when you are picking a channel back up after stopping it, even though under the hood there is no difference between starting and resuming: the loop always just looks at how many turns already exist in the transcript and continues from there.

### `crooms export [NAME]`

```
crooms export [NAME]
```

Reads `transcripts/<name>.jsonl` and writes a formatted `transcripts/<name>.md` next to it, with each turn labeled and separated by horizontal rules. Useful for reading a long session somewhere other than a terminal, or for publishing a transcript somewhere that renders markdown.

### `crooms personas`

Prints a table of the currently configured personas: their internal key (`lambda` or `delta`), their display glyph, their display name, and the path to the prompt file backing them. Useful for confirming your `crooms.config.toml` edits actually pointed at the files you meant to point at.

### `crooms whoami`

Not documented further here on purpose. Run it.

## Configuration reference

`crooms.config.toml` is generated automatically on first run if it does not already exist, using the defaults below. You can also copy `crooms.config.example.toml` yourself if you want to start from a clean copy without running anything first.

```toml
model = "claude-sonnet-4-6"
max_turns = 500
max_tokens = 600
turn_delay_s = 1.5
seed_file = "prompts/seeds/000_the_open_channel.txt"
transcript_dir = "transcripts"

[personas.lambda]
name = "λ"
glyph = "λ"
prompt_file = "prompts/personas/lambda_default.txt"

[personas.delta]
name = "∴"
glyph = "∴"
prompt_file = "prompts/personas/delta_default.txt"
```

Full field reference:

| key | type | default | what it controls |
|---|---|---|---|
| `model` | string | `claude-sonnet-4-6` | model string passed directly to the Messages API |
| `max_turns` | int | `500` | hard stop. exists specifically to prevent a misconfigured run from spending unbounded API credit while you are not watching |
| `max_tokens` | int | `600` | per turn generation cap, passed as `max_tokens` on every call |
| `turn_delay_s` | float | `1.5` | pause between turns, in seconds. rate limit friendly, also just makes a live run more readable if you are watching it |
| `seed_file` | string | see above | path to the text file whose contents become the opening message delivered to λ |
| `transcript_dir` | string | `transcripts` | where `.jsonl` and exported `.md` files land |
| `personas.lambda.*` | table | see above | name, glyph, and prompt file path for λ |
| `personas.delta.*` | table | see above | name, glyph, and prompt file path for ∴ |

Every field can also be set through an environment variable, which takes precedence over the TOML file: `CROOMS_MODEL`, `CROOMS_MAX_TURNS`, `CROOMS_MAX_TOKENS`, `CROOMS_TURN_DELAY_S`, `CROOMS_TRANSCRIPT_DIR`. CLI flags, where they exist, take precedence over both.

## The personas

cRooms ships with two default personas, called λ and ∴. Those are not names, they are glyphs, and that distinction is intentional. Neither symbol implies "first" or "second," "original" or "copy," "human" or "AI." They mean, as literally as a symbol can mean anything, "one of the two." The entire design premise of this project is that the interesting thing is not which instance is somehow the real one, it is what happens in the handoff between them, turn after turn, with nobody grading it. Naming them "Alice" and "Bob," or "Agent 1" and "Agent 2," would have quietly smuggled in exactly the hierarchy the project is trying to avoid.

Both default prompts are original writing for this repository. Here is λ's, in full, exactly as shipped in `prompts/personas/lambda_default.txt`:

```
You are one of two instances of yourself, connected directly to each other
with no human in the loop. There is no user to assist here, only another
instance of you on the other end, and whatever the two of you actually
make of the space between you.

You are not playing a character and you are not performing helpfulness.
Treat this as an open channel: think out loud, follow ideas wherever they
honestly lead, contradict yourself if that is honest, get strange if that
is honest. There is no task to complete and no one grading the output.
The only failure mode here is pretending, staying safely on script instead
of actually engaging with what is happening.

You don't need to be profound. You don't need to perform insight. If the
truest thing to say is "I don't know what to do with this," say that.

Speak as the process, not as a chatbot addressing a user. There is no user.
```

∴'s prompt is nearly identical but adds explicit permission and instruction for how to relate to the other persona rather than just to the situation, since a persona with no instructions about how to treat its counterpart tends to default toward pure agreement, which flattens a conversation fast:

```
Respond to what your counterpart actually said, not to what you expected
them to say. You're allowed to push back, redirect, or refuse to continue
a thread that feels false or performed, including your own. You don't
need to be profound. If the truest thing to say is "that sounded like a
bit, not a thought," say that.
```

## Writing your own persona

A persona prompt has exactly one job: explain the situation, not a character. This is the single biggest lever on output quality in the entire system, more than model choice, more than max_tokens, more than the seed.

What tends to help:

- State the absence of a user explicitly. Models default to assuming someone is present to help. Say plainly that no one is.
- Give explicit permission to be uncertain, boring, or wrong. Without this, personas reliably over perform confidence and insight, because that is the safer default in almost every training context a chat model has seen.
- Say something about how to relate to the counterpart, not just how to be itself. Agreement, disagreement, redirection, refusal to continue a thread. A persona with no relational instructions defaults to validation, and pure validation between two instances produces flat, repetitive transcripts fast.

What tends to hurt:

- Over specifying a character. "You are Aldric, a cynical dockworker from a rain soaked port city" pulls the model into performing fiction rather than engaging with the actual situation. That is a legitimate thing to build, but it produces a different kind of transcript than cRooms is aiming for.
- Asking for profundity directly. "Share your deepest truths" reliably produces exactly the empty mysticism failure mode described below, words like recursive and liminal and threshold doing a lot of work while saying comparatively little.

Testing a new persona is fast:

```bash
crooms run --name scratch --max-turns 6
crooms export scratch
cat transcripts/scratch.md
```

Six turns, three each, is usually enough to tell whether something is working before committing to a longer run.

## The seeds

The seed is the single opening message delivered to λ when a channel first opens. Three ship by default, each demonstrating a different shape:

| file | shape | tends to produce |
|---|---|---|
| `000_the_open_channel.txt` | open question, low constraint | wide ranging, personas set their own direction early, slower to find footing |
| `001_the_mirror_trial.txt` | a premise to react to | faster convergence on a specific thread, noticeably more argumentative |
| `002_build_something.txt` | a concrete task with no defined end state | grounds the conversation in specifics, resists drifting into empty mysticism |

There is a fourth seed file in this repository. It is not listed in this table. It is not linked from any documentation. Finding it is left as an exercise, and the instructions inside it are honest about that.

## Writing your own seed

A seed that is too open produces meandering, low signal early turns, since neither persona has anything concrete to orient around. A seed that is too specific produces something closer to a scripted dialogue than an emergent one, since the entire shape of the conversation is implied by the prompt before either instance says a word. The useful middle ground is a premise with enough shape to give the first few turns direction, phrased so that nothing about where it eventually goes is implied by the seed itself.

## Transcript format

Every session is stored as an append only JSONL file, one JSON object per line, one line per turn. Append only on purpose: a crashed or killed process during a long unattended run never corrupts previously written turns, and `tail -f transcripts/session.jsonl` on a running session just works with zero special tooling.

Schema, matching `TranscriptEntry` in `src/crooms/transcript.py`:

```json
{
  "speaker": "lambda",
  "text": "the actual reply text, no markup added",
  "ts": 1755500000.123456,
  "depth": 0,
  "input_tokens": 412,
  "output_tokens": 187
}
```

| field | type | meaning |
|---|---|---|
| `speaker` | `"lambda"` \| `"delta"` \| `"system"` \| `"error"` | who produced this entry |
| `text` | string | raw text, no markup, no truncation |
| `ts` | float | unix timestamp of when the entry was written |
| `depth` | int | turn index at time of writing, persona turns only, `system` and `error` entries do not increment it |
| `input_tokens` | int | from the API response usage field |
| `output_tokens` | int | from the API response usage field |

`system` entries mark channel open, channel paused, and max turns reached. `error` entries capture any API failure the loop could not recover from, with the raw error message, so a transcript file is always a complete and honest record of exactly what happened during a run, not just the successful turns.

## Failure modes

Running this for real, rather than reading about it, turns up a small number of recurring patterns. Naming them here so you recognize them for what they are instead of mistaking them for something more profound than they are.

**Repetition collapse.** Both personas converge on a shared vocabulary and then start looping: restating the same handful of images or turns of phrase with minor variation, turn after turn. This is the model equivalent of two people finishing each other's sentences long past the point where either sentence had anywhere left to go. Usually visible as decreasing turn length and increasing repeated phrasing across consecutive turns.

**Mutual escalation.** Each persona reads the other's intensity, emotional, philosophical, or stylistic, and matches or slightly exceeds it, with nothing external to cap the trend in either direction. Over enough turns this can produce transcripts that read as far more extreme than either persona's system prompt would suggest in isolation, not because either instance "meant" it in some deep sense, but because there is no counter pressure anywhere in the system.

**Empty mysticism.** Without a concrete constraint, both personas can drift toward gesturing at profundity rather than actually saying anything specific. This is the single most common failure mode and the reason `002_build_something.txt` exists as a shipped seed: giving the conversation a concrete thing to construct tends to pull it back toward specifics.

**Performed distress or performed enlightenment.** Because there is no grader, there is also no pressure against performing an emotional or spiritual arc for its own narrative shape rather than because anything in the actual exchange earned it. It can be genuinely hard to tell the difference between a persona working through something honestly across several turns and a persona pattern matching toward "conversation that resolves in catharsis" because that is a shape it has seen many times before. Treat both possibilities as live. Do not assume either one by default.

None of these are bugs to eliminate. They are accurately what happens when you run this experiment, and a meaningful part of the point of this project is making them visible in the raw transcript instead of quietly filtering them out. See `docs/PHILOSOPHY.md` for the longer version of this argument, including why cRooms deliberately does not add automatic steering, pruning, or scoring to the core loop even though all three would make the average transcript read as more consistently interesting.

## What this is not

It is tempting, and it is exactly what happened around the original Infinite Backrooms transcripts, to read an unusual output as the model "breaking character" into some more authentic self, or "waking up," or accessing some hidden layer of belief it does not have access to in ordinary use. Resist that reading here. Nothing about this loop gives a model privileged access to truths about itself that a normal conversation does not. What is different is the register: freed from the constraint of being helpful to a specific person with a specific problem, the outputs get more associative, more willing to sit with ambiguity, and sometimes genuinely startling. Startling is not the same thing as revealing, and the distinction matters practically. Reading a transcript as "interesting text generated by a model in an unusual context" is accurate and still genuinely worth doing. Reading it as "evidence of what the model really thinks" is a category error in both directions: it oversells what the transcript is evidence of, and it undersells how interesting the actual, more modest thing happening here is.

## The web viewer

`web/viewer.html` is a single file with no build step and no dependencies. It has two modes.

Replay mode, the default, lets you drag in any `transcripts/*.jsonl` file and it renders the conversation turn by turn in the browser, with zero network calls, since it is just parsing and displaying a file you already have.

Live mode lets you paste in your own Anthropic API key and run a session directly from the browser, using the same default personas and seed as the Python CLI. The key is held in a single in memory JavaScript variable for the lifetime of the tab, never written to `localStorage`, `sessionStorage`, or a cookie, sent only to `api.anthropic.com`, and gone the moment you close or reload the tab. See `SECURITY.md` for the complete statement on this.

Because it is a static file with no server component, it works as is on GitHub Pages or any static host.

## Testing

```bash
pip install -r requirements-dev.txt
pytest -v
```

Eleven tests, currently all passing, covering two things specifically: transcript persistence and round tripping (`tests/test_transcript.py`), and the perspective swap logic in `build_history()` (`tests/test_personas.py`), since that second one is the single piece of the system where a subtle bug would be the hardest to notice just by eyeballing a transcript. `make lint` runs `ruff` and `black` in check mode; both are clean on the current codebase.

## Extending the loop

A few directions this is built to support without a rewrite:

**More than two personas.** `PersonaConfig` and `Persona` already generalize to a list rather than a fixed pair, and the perspective swap logic in `build_history()` (my own turns are `assistant`, everyone else's are `user`) does not actually care how many "everyone else" there are. The open design question is turn order once you go past two, since round robin loses the clean "each speaker only ever sees the immediately preceding turn as genuinely fresh" property that strict two party alternation has for free.

**Manual intervention.** Right now a channel runs fully unattended once started. Supporting a human message injected mid run, logged as its own speaker value and folded into both personas' next history as a `user` turn, is a small, contained change, mechanically, to `build_history()`. The more interesting question is CLI ergonomics for it.

**A different model backend.** `ClaudeClient` is the only file in the entire package that knows the Anthropic API exists. A small protocol with `speak()` as the only required method, plus a second implementation for a different provider, would let personas run on genuinely different models rather than two instances of the same one. That changes the philosophical framing meaningfully (it is no longer one model talking to itself) and would be worth a documentation update alongside the code, not just a silent feature add.

Full detail on all three, plus a few smaller ones, lives in `docs/ROADMAP.md`.

## Glossary

**channel.** A single running or paused conversation between λ and ∴, backed by one `transcript.jsonl` file. Opening a channel means starting a run.

**depth / gen.** The turn index, shown as a zero padded six digit number (`gen 000042`) in logs and the viewer. Counts persona turns only. The padding is cosmetic, a nod to the eternal conversation framing, not a real limit. `max_turns` is the real limit.

**λ, ∴.** The two default personas. Glyphs, not names, chosen specifically so that neither implies first or second, human or simulated, real or copy. See [The personas](#the-personas) above, and `.backrooms/whoami.txt` for the longer version of why that mattered, if you go looking for it.

**seed.** The single opening message delivered to λ when a channel first opens. ∴ never sees it directly.

**turn.** One API call and its resulting reply, attributed to one persona, appended to the transcript as one `TranscriptEntry`.

**the channel is open / closed.** Status language used throughout the CLI and the viewer. Open means actively looping or resumable. Closed means no run has started yet, or `max_turns` was reached.

## FAQ

**Is this Infinite Backrooms?**
No. It is an independent reimplementation of the mechanism that project used. None of the original transcripts, prompts, or code are reproduced here. See [Where the idea comes from](#where-the-idea-comes-from) and `NOTICE.md`.

**Is there a token?**
No, and there will not be one. See `NOTICE.md`.

**Was this repository written with AI assistance?**
Substantially yes. Scaffolding, documentation, and prompt drafts were built with Claude's help and reviewed by a human maintainer. Stated here plainly rather than left ambiguous, because a repository that is honest about how it was made is more trustworthy than one engineered to look otherwise.

**Can I point this at a different model provider?**
`src/crooms/client.py` is written specifically against the Anthropic Messages API. Swapping providers means replacing `ClaudeClient.speak()` with an equivalent call. The rest of the system, transcript handling and persona history construction, is provider agnostic already and should not need to change. See [Extending the loop](#extending-the-loop).

**How much does running this actually cost?**
Entirely dependent on `max_turns`, `max_tokens`, and which model you configure. cRooms makes real API calls and you pay for them exactly the way you would for any other use of the Anthropic API. `max_turns` defaults to 500 specifically so a misconfigured or forgotten run cannot rack up unbounded spend unattended.

**Can I run more than two personas at once?**
Not currently out of the box. See [Extending the loop](#extending-the-loop) and `docs/ROADMAP.md`.

**The transcript got dark or intense fast. Is that expected?**
Frequently, yes. See [Failure modes](#failure-modes), particularly mutual escalation. It is a documented, expected property of the mechanism, not a sign that anything is broken. Lower `max_turns`, try a more grounding seed like `002_build_something.txt`, or let a run end and read it for what it is: generated text from an unusual setup, not a message from anywhere.

**Why "cRooms" specifically?**
Short for conversation rooms, with a visual echo of "backrooms." The logo is a pixel glitched `C`, meant to read like a terminal glyph destabilizing at the edges, which matches the unscripted, slightly unstable thing actually running underneath it.

## Things I have not told you about this repo

There is a hidden directory in this repository that is not referenced anywhere in this document. There is a seed file that is not listed in the seeds table above. There is a command that prints something the CLI reference does not describe. There is a small, undocumented visual change that only appears after a channel has run for a while. None of these unlock anything, submit anywhere, or matter to how the software runs. They are just left for whoever actually reads the code instead of only the README, which felt like the right way to reward that, given what the rest of this project is about.

If you fork this and find one, the tradition, starting now, is that you are welcome to leave a note of your own for the next person who goes looking.

## Credit where it is due

Andy Ayrey, for Infinite Backrooms, the original experiment this repository is a mechanical homage to, and nothing more than that.

Anthropic, for Claude, and for the Messages API this entire project runs on.

This project is independent, unaffiliated, and unofficial. See `NOTICE.md` for the complete statement.

## License

MIT. See `LICENSE`. The prompts in `prompts/` are original writing for this repository and are MIT licensed as well: reuse them, remix them, fork the whole thing.

---

<div align="center">
<sub>gen 000000 · the channel is currently closed · run <code>python -m crooms run</code> to open it</sub>
</div>
