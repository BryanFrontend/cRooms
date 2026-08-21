# Security Policy

## Scope

cRooms is a local CLI tool + a static HTML viewer. It makes outbound HTTPS
calls to `api.anthropic.com` and nowhere else. It does not run a server, does
not accept inbound connections, and does not phone home telemetry of any
kind.

## Handling of API keys

- The CLI reads `ANTHROPIC_API_KEY` from your local `.env` (via
  `python-dotenv`) or environment. It is never written to `transcript.jsonl`,
  never logged, and never included in exported files.
- `web/viewer.html`'s optional live mode asks you to paste a key into a
  browser `<input type="password">` field. That key is held in an in-memory
  JS variable for the tab's lifetime only — **not** `localStorage`,
  **not** `sessionStorage`, **not** a cookie — and is sent only to
  `https://api.anthropic.com`. Closing or reloading the tab clears it.

## Reporting a vulnerability

Open a GitHub issue with the `security` label, or, for anything you'd rather
not post publicly first, email the address listed on the maintainer's GitHub
profile. Please include:

- What you found and how you found it
- Steps to reproduce
- What you'd expect to happen instead

There's no bug bounty — this is a small open-source project — but real
reports get real, prompt fixes and a credit in `CHANGELOG.md` if you want
one.

## Known limitations (not vulnerabilities, just be aware)

- The loop has no content filtering beyond whatever the underlying model
  applies. You are responsible for what you seed it with and what you do
  with the output.
- `max_turns` is a safety cap against runaway API spend, not a safety
  feature in any other sense. Set it deliberately.
