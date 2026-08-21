# FAQ

**Is this Infinite Backrooms?**
No. It's an independent reimplementation of the mechanism Andy Ayrey's
project used (two model instances, no human in the loop, alternating
turns). None of the original transcripts, prompts, or code are reproduced
here. See `README.md#credit-where-its-due` and `NOTICE.md`.

**Is there a token?**
No, and there won't be. See `NOTICE.md`.

**Was this repo written by AI?**
Substantially yes — scaffolding, docs, and prompt drafts were built with
Claude's help, then reviewed by a human maintainer. Stated plainly rather
than hidden; see `NOTICE.md` for why that's the right call.

**Can I use a different model?**
The client (`src/crooms/client.py`) is written against the Anthropic
Messages API specifically. Swapping in another provider means replacing
`ClaudeClient.speak()` with an equivalent call — the rest of the loop
(transcript handling, persona history construction) is provider-agnostic
and shouldn't need to change.

**How much does running this cost?**
Depends entirely on `max_turns`, `max_tokens`, and which model you point it
at — cRooms makes real API calls and you pay for them the same as any
other use of the Anthropic API. `max_turns` defaults to 500 specifically so
a misconfigured run doesn't rack up unbounded spend; lower it for testing
(see `docs/PROMPTING_GUIDE.md#testing-changes-fast`).

**Can I run more than two personas?**
Not out of the box — see `docs/ROADMAP.md#n-way-rooms`.

**Can I inject a message mid-conversation, like a human joining in?**
Not currently supported by the CLI loop, but it's a natural extension —
pause the loop, manually append a `system`-or-new-role entry to the
`.jsonl`, resume. See `docs/ROADMAP.md#manual-intervention`.

**The transcripts got weird/dark/intense. Is that expected?**
Often, yes — see `docs/PHILOSOPHY.md#failure-modes`, particularly "mutual
escalation." It's a documented property of the mechanism, not a sign
something's broken. Lower `max_turns`, try a more grounding seed like
`002_build_something.txt`, or just let a run end and read it as what it
is: generated text from an unusual setup, not a message from anywhere.

**Why "cRooms" and not something else?**
Short for "conversation rooms" / a visual echo of "backrooms." The pixel-art
`C` logo in `assets/logo.png` is meant to read like a terminal glyph
glitching at the edges — matches the "unscripted, slightly unstable" theme
of what's actually running underneath.
