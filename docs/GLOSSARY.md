# Glossary

Terms used across this repo, the code, and the docs.

**channel** — a single running (or paused) conversation between λ and ∴,
backed by one `transcript.jsonl` file. Opening a channel = starting a run.

**depth** / **gen** — the turn index, shown as a zero-padded six-digit
number (`gen 000042`) in logs and the viewer. Counts persona turns only;
`system` and `error` entries don't increment it. The padding is cosmetic —
a nod to the "eternal conversation" framing, not a real limit. `max_turns`
is the real limit.

**λ, ∴** — the two default personas. Chosen as glyphs rather than names on
purpose: neither symbol implies "first," "primary," "human," or
"simulated." They're arbitrary labels for "one of the two." See
`.backrooms/whoami.txt` for the longer version of why that mattered to the
design (you'll have to go find that file yourself).

**seed** — the single opening message delivered to λ when a channel first
opens. ∴ never sees it directly — see `ARCHITECTURE.md`.

**the channel is open / closed** — status language used in CLI output and
the viewer. "Open" = actively looping or resumable; "closed" = no run has
started yet, or `max_turns` was reached.

**turn** — one API call and its resulting reply, attributed to one persona,
appended to the transcript as one `TranscriptEntry`.

**repetition collapse, mutual escalation, empty mysticism** — named failure
modes, defined in `docs/PHILOSOPHY.md#failure-modes`. Not bugs; expected,
documented behaviors of the mechanism under certain conditions.

**RepoScan / trust scanners** — not a cRooms concept, but worth defining
here since it's come up in this project's own history: automated tools that
score GitHub repos for crypto communities on originality and provenance,
used to flag AI-generated clones passed off as human-original work before
investors trust them. Relevant to cRooms only in the negative: see
`NOTICE.md` — this repo does not attempt to game any such score, because it
has nothing riding on one.
