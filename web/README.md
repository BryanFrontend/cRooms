# cRooms viewer

A single dependency-free HTML file. Two ways to use it:

## Replay mode (default)

Open `viewer.html` in any browser (double-click it, or `python3 -m http.server`
from this folder and visit `localhost:8000/viewer.html`). Drag in any
`transcripts/*.jsonl` file produced by the Python CLI and it replays turn by
turn. No network calls happen in this mode at all.

## Live mode

Click "run live," paste in your own `ANTHROPIC_API_KEY`, and it runs a
session directly from the browser using the same default persona prompts
and seed as the CLI. Your key:

- is held in a single in-memory JS variable for the tab's lifetime,
- is never written to `localStorage`, `sessionStorage`, or a cookie,
- is sent only to `https://api.anthropic.com`,
- disappears the moment you close or reload the tab.

See `../SECURITY.md` for the full statement on this.

## Hosting it publicly

Because it's a static file with no server-side component, `web/viewer.html`
works as-is on GitHub Pages, Netlify, or any static host — just make sure
whatever you deploy still points `fetch()` at `api.anthropic.com` and
nothing else.
