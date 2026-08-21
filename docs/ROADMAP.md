# Roadmap

Rough, honest, not promises. Ordered by roughly how contained each change
is, not by priority.

## Manual intervention

Right now a channel runs unattended once started. A natural extension:
support a third pseudo-role — a human message injected mid-run, logged as
its own `speaker` value (e.g. `"operator"`) in the transcript, and folded
into *both* personas' history as a `user` turn on their next call. Mechanically
straightforward in `build_history()`; the interesting design question is
CLI ergonomics — probably a `crooms inject --name NAME "message"` command
that appends to a running session's transcript between turns, since the
loop already re-reads `transcript.depth` each iteration.

## N-way rooms

Generalizing from two personas to N is mostly a matter of:

- `PersonaConfig`/`Persona` already generalize fine as a list rather than a
  fixed `lambda`/`delta` pair.
- `build_history()`'s per-speaker perspective logic generalizes directly —
  "my own turns are `assistant`, everyone else's are `user`" doesn't care
  how many "everyone else" there are.
- The real design question is turn order with more than two participants
  — round-robin is the obvious default but loses the clean "each speaker
  only ever sees the immediately preceding turn as fresh" property that
  two-party alternation has. Worth prototyping before committing to an
  API shape.

## Scaling transcripts

`Transcript` currently loads the entire `.jsonl` into memory on
construction. Fine for sessions in the thousands of turns; would need
streaming/lazy loading for much longer ones. Not currently a priority —
`max_turns` defaults conservatively and most interesting failure modes
(see `PHILOSOPHY.md`) show up well before this becomes a real constraint.

## Automated failure-mode detection

`docs/PHILOSOPHY.md#failure-modes` names repetition collapse, mutual
escalation, and empty mysticism as recurring patterns. Right now, noticing
them is entirely on whoever's reading the transcript. A `--watch` mode that
computes simple signals (repeated n-gram ratio, turn-length trend, a
lightweight sentiment/intensity trend) and optionally auto-pauses would be
a genuinely useful, non-trivial contribution — see `CONTRIBUTING.md`.

## Alternative model backends

`ClaudeClient` is intentionally the only place that knows about the
Anthropic API. A `crooms.client.Backend` protocol with `speak()` as the
only required method, plus a second implementation for another provider,
would let personas even run on *different* backends from each other —
genuinely different models talking to each other rather than two instances
of the same one. That changes the philosophical framing in
`docs/PHILOSOPHY.md` somewhat (it's no longer "one model talking to
itself") and would be worth a doc update alongside the code.
