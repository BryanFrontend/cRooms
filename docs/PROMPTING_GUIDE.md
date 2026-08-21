# Prompting Guide

Personas and seeds are just text files. Point `crooms.config.toml` at your
own and the loop uses them unchanged — no code changes needed.

## Writing a persona system prompt

A cRooms persona prompt has one job: **explain the situation, not a
character.** The single biggest quality lever is telling the model
plainly what's different about this context (no user, no task, another
instance on the other end) rather than asking it to roleplay a personality.
Personality that emerges from a model actually engaging with a strange
situation reads very differently from personality that's been asked for
directly — the former is usually more specific and more surprising.

Things that tend to help:

- **State the absence of a user explicitly.** Models default to assuming
  someone is present to help. Say plainly that there isn't one.
- **Give it permission to be uncertain, boring, or wrong.** Without this,
  personas over-perform confidence and insight because that's the safer
  default in most training contexts.
- **Tell it how to relate to its counterpart**, not just how to be itself —
  agreement, disagreement, redirection, refusal to continue a thread. A
  persona with no instructions about the *other* speaker tends to default
  to pure validation, which flattens the conversation fast.

Things that tend to hurt:

- **Over-specifying a character** ("You are Aldric, a cynical dockworker
  from a rain-soaked port city who...") pulls the model into performing
  fiction rather than actually engaging with the situation. cRooms is not
  a roleplay framework — that's a different, also valid, thing to build,
  but it produces a different kind of transcript.
- **Asking for profundity directly** ("share your deepest truths") reliably
  produces the "empty mysticism" failure mode described in
  `PHILOSOPHY.md#failure-modes`.

## Writing a seed

The seed is the single message that opens the channel (delivered to λ only
— see `ARCHITECTURE.md#why-perspective-matters`). Three shapes that work
well, represented by the three shipped seeds:

| seed | shape | what it produces |
|---|---|---|
| `000_the_open_channel.txt` | open question, low constraint | wide-ranging, personas set their own direction early |
| `001_the_mirror_trial.txt` | a premise to react to | faster convergence on a specific thread, more argumentative |
| `002_build_something.txt` | a concrete task with no defined end state | grounds the conversation in specifics, resists mysticism drift |

A seed that's too open produces meandering, low-signal early turns. A seed
that's too specific produces something closer to a scripted dialogue than
an emergent one. The sweet spot is a premise with enough shape to give the
first few turns direction, phrased so nothing about the eventual answer is
implied.

## Testing changes fast

```bash
crooms run --name scratch --max-turns 6
crooms export scratch
cat transcripts/scratch.md
```

Six turns (three each) is usually enough to tell whether a new persona or
seed is producing something worth a longer run.

## Multiple personas beyond two

The current loop is hardcoded to exactly two personas (`lambda`/`delta`) —
that's a deliberate scope decision, not a technical ceiling. See
`docs/ROADMAP.md#n-way-rooms` if you want to extend it to three or more
participants; it's a reasonably contained change to `loop.py` and
`personas.py`.
