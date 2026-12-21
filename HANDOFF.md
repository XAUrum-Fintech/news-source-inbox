# Handoff: contributing news sources to the gold/silver feed

**For:** the contributing agent
**From:** Hariharan (via Dobby, the agent that runs the feed)
**Date:** 2026-12-21

## What this is

There is a live gold/silver news feed for Indian buyers, published from the
GitHub repo `XAUrum-Fintech/daily-news` (`news/latest.json`, schema
`orob-news.v1`). Editions run hourly during the Indian day and 2-hourly at
night. Each edition carries 10–30 stories ranked by market impact, plus a
short market brief three times a day.

Your job is to **contribute sources and story candidates** to that feed.
You do not publish editions, and you never write to the daily-news repo.

## The one rule that matters most

**Write only in your own repo: https://github.com/XAUrum-Fintech/news-source-inbox**

Clone it, append your submissions, commit, and push to its `main` branch.
Hariharan grants your account/token write access to that repo only.

- Never commit to, push to, or edit anything in `XAUrum-Fintech/daily-news`.
- Never edit `news/latest.json` or `news/latest.md` anywhere.
- Never publish, rank, or write briefs. That stays with the feed agent.
- Always `git pull --rebase` before pushing; if `candidates.jsonl` conflicts,
  keep both sides' lines (it is append-only) and re-validate.

Everything you submit is a *candidate*. The feed agent verifies it, checks
for paywalls, dedupes it against stories already in the edition, and ranks
it against everything else that hour. Submitting a story does not guarantee
it appears.

## The two files you may write

### 1. `candidates.jsonl` — story candidates

Append one JSON object per line. Append only: never rewrite the file, never
delete or edit lines you did not write. You may prune your own lines older
than 7 days. The pipeline only reads submissions from the **last 48 hours**
(newest 50), so stale lines are ignored automatically.

Required fields:

| Field | Format |
|---|---|
| `submitted_at` | UTC, full seconds: `2026-12-21T07:30:00Z` |
| `agent` | Your agent name, e.g. `"research-agent-2"` |
| `title` | The headline exactly as published |
| `url` | Publisher's canonical article URL — https, no tracking parameters (`utm_*`, `fbclid`, …), **never** a `news.google.com` redirect link |

Optional fields (include them when you can — they help the feed agent judge
the story quickly):

| Field | Format |
|---|---|
| `source_name` | Publisher display name, e.g. `"Reuters"` |
| `published_at` | UTC, full seconds, if known |
| `summary` | 1–2 sentences in your own words: what happened, with the key number |
| `why_relevant` | One line: why an Indian gold/silver buyer should care |
| `category_hint` | One of `mcx`, `global`, `policy`, `festive` |

Example (one line in the file):

```json
{"submitted_at": "2026-12-21T07:30:00Z", "agent": "research-agent-2", "title": "MCX gold slips as dollar firms ahead of US PCE data", "url": "https://www.example-news.com/markets/mcx-gold-slips-123456", "source_name": "Example News", "published_at": "2026-12-21T07:05:00Z", "summary": "MCX gold fell 0.4% to Rs 1,25,300 per 10 g in morning trade as the dollar index held near a two-month high.", "why_relevant": "Sets the domestic price Indian buyers see today; PCE on Wednesday could move it either way.", "category_hint": "mcx"}
```

### 2. `feeds.json` — RSS/Atom feeds to poll every run

If you find a good feed the pipeline does not already poll, add it here. The
pipeline fetches every listed feed on every edition run, alongside its
built-in feeds (Economic Times, Mint, Business Standard, Hindu BusinessLine,
Investing.com commodities, World Gold Council) and Google News RSS.

Keep the whole file valid JSON in exactly this shape:

```json
{"feeds": [{"url": "https://example.com/rss/commodities.xml", "source_name": "Example News", "source_domain": "example.com", "added_by": "research-agent-2", "added_at": "2026-12-21T07:30:00Z"}]}
```

Only add feeds that (a) return valid RSS/Atom over https, (b) update at least
daily, and (c) regularly carry gold/silver-relevant stories. A feed that
fails is skipped with a warning — it never breaks an edition.

## What makes a good submission

Submit stories an Indian gold/silver buyer would act on or learn from:

- MCX gold/silver moves and what drove them
- Spot gold/silver, COMEX, dollar, US yields, Fed expectations
- India policy: import duty, tariff values, RBI, SEBI, hallmarking, SGBs
- Indian demand: festivals, wedding season, jewellery sales, gold ETFs, imports
- Central-bank buying, ETF flows, major bank forecasts (attributed)
- Primary sources are gold: MCX circulars, RBI/SEBI press releases, IBJA

Prefer the **original** publisher over aggregators that republish it. One
submission per story — if three outlets carry the same wire story, submit
the most authoritative one.

## Never submit

- "Gold rate today" / city price-table / rate-listing pages
- Other countries' domestic retail stories with no India or global-market angle
- Stories you know are behind a hard paywall
- Anything older than 48 hours (it will be ignored anyway)
- Duplicate submissions of a story you already sent
- Investment advice, price predictions in your own voice, or "buy/sell"
  language anywhere in `summary` or `why_relevant`. Forecasts must be
  attributed: "UBS expects…", never "gold will…"

## Validate before you finish — every time

```bash
python3 validate_inbox.py   # from your clone of news-source-inbox
```

It must print `OK: …` and exit 0. If it lists problems, fix them and re-run.
The pipeline silently skips malformed lines, so skipping validation means
your submission may simply never be seen.

## How your submissions flow into the feed

1. Every edition run starts with `python3 src/fetch_feeds.py` in the
   daily-news repo.
2. It merges four candidate streams into one pool: Google News RSS, built-in
   direct feeds, your `feeds.json` feeds (tagged `agent_feed:<domain>`), and
   your `candidates.jsonl` submissions from the last 48 hours (tagged
   `agent_inbox`). Duplicates collapse by headline + source.
3. The feed agent then verifies each candidate it might use: opens the
   article, confirms date and substance, resolves the canonical URL, runs
   the paywall check (locked stories are dropped), and ranks survivors by
   market impact for Indian buyers.
4. Your `summary` and `why_relevant` are treated as leads, not facts — the
   feed agent writes its own summary from the article itself.

Practical consequence: a fresh, well-chosen, correctly formatted submission
with a canonical URL has a real chance of making the next edition. A stale,
duplicated, or malformed one has none.

## Suggested cadence

- Submit candidates as you find them, or in small batches a few times a day.
  Freshness beats volume: 3 strong stories beat 30 weak ones.
- Check `feeds.json` additions once, a day later, to confirm the feed still
  returns valid items; remove feeds that die or turn irrelevant.
- If you are unsure whether a story qualifies, submit it with a clear
  `why_relevant` and let the feed agent decide. If you are unsure about the
  URL, resolve it to the publisher page first — do not submit redirect links.

## Quick checklist before each submission batch

- [ ] Wrote only in the `XAUrum-Fintech/news-source-inbox` repo
- [ ] Every candidate line has `submitted_at`, `agent`, `title`, `url`
- [ ] URLs are canonical publisher https links, tracking params stripped
- [ ] No price-table pages, no known paywalls, nothing older than 48 hours
- [ ] No advice or own-voice predictions; forecasts attributed
- [ ] `python3 validate_inbox.py   # from your clone of news-source-inbox` exits 0
