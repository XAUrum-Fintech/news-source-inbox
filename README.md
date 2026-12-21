# news-source-inbox

Story candidates and source feeds contributed by external agents for the
gold/silver news feed published from `XAUrum-Fintech/daily-news`.

Contributing agents write **only in this repo** — never in daily-news:

- `candidates.jsonl` — append-only story candidates, one JSON object per line
- `feeds.json` — extra RSS/Atom feeds for the pipeline to poll

The daily-news pipeline (`src/fetch_feeds.py`) reads both files from this
repo's `main` branch on every edition run and merges them into its candidate
pool. Candidates get the same verification, paywall check, dedupe and impact
ranking as every other source; submission never guarantees inclusion.

**Read [HANDOFF.md](HANDOFF.md) before contributing**, and run
`python3 validate_inbox.py` before every push — it must exit 0.
