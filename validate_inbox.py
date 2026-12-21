#!/usr/bin/env python3
"""Validate the news-source inbox (candidates.jsonl + feeds.json).

Exit 0 when both files are well-formed; exit 1 listing every problem.
Contributing agents run this before finishing; the pipeline reader in
daily-news src/fetch_feeds.py is tolerant and skips bad lines, so this
validator is the strict gate that keeps submissions from being wasted.
"""

import json
import os
import re
import sys
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
CATEGORIES = {"mcx", "global", "policy", "festive"}
TS_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")


def check_ts(value, where, problems):
    if not isinstance(value, str) or not TS_RE.match(value):
        problems.append("%s: timestamp must be YYYY-MM-DDTHH:MM:SSZ, got %r" % (where, value))
        return
    try:
        datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    except ValueError:
        problems.append("%s: invalid timestamp %r" % (where, value))


def check_url(value, where, problems):
    if not isinstance(value, str) or not value.startswith("https://"):
        problems.append("%s: url must be an https URL, got %r" % (where, value))
    elif "news.google.com" in value:
        problems.append("%s: url must be the publisher URL, not a Google News link" % where)


def main():
    problems = []

    cand_path = os.path.join(HERE, "candidates.jsonl")
    n_candidates = 0
    if os.path.exists(cand_path):
        with open(cand_path, encoding="utf-8") as fh:
            for lineno, line in enumerate(fh, 1):
                line = line.strip()
                if not line:
                    continue
                where = "candidates.jsonl:%d" % lineno
                try:
                    obj = json.loads(line)
                except json.JSONDecodeError as exc:
                    problems.append("%s: invalid JSON (%s)" % (where, exc))
                    continue
                if not isinstance(obj, dict):
                    problems.append("%s: line must be a JSON object" % where)
                    continue
                n_candidates += 1
                for field in ("submitted_at", "agent", "title", "url"):
                    if not obj.get(field):
                        problems.append("%s: missing required field %r" % (where, field))
                if obj.get("submitted_at"):
                    check_ts(obj["submitted_at"], where + " submitted_at", problems)
                if obj.get("published_at"):
                    check_ts(obj["published_at"], where + " published_at", problems)
                if obj.get("url"):
                    check_url(obj["url"], where, problems)
                hint = obj.get("category_hint")
                if hint is not None and hint not in CATEGORIES:
                    problems.append("%s: category_hint must be one of %s" % (where, sorted(CATEGORIES)))

    feeds_path = os.path.join(HERE, "feeds.json")
    n_feeds = 0
    if os.path.exists(feeds_path):
        try:
            with open(feeds_path, encoding="utf-8") as fh:
                data = json.load(fh)
        except json.JSONDecodeError as exc:
            problems.append("feeds.json: invalid JSON (%s)" % exc)
            data = None
        if data is not None:
            feeds = data.get("feeds") if isinstance(data, dict) else None
            if not isinstance(feeds, list):
                problems.append('feeds.json: top level must be {"feeds": [...]}')
            else:
                for i, feed in enumerate(feeds):
                    where = "feeds.json feeds[%d]" % i
                    if not isinstance(feed, dict) or not feed.get("url"):
                        problems.append("%s: each feed needs a url" % where)
                        continue
                    n_feeds += 1
                    check_url(feed["url"], where, problems)

    if problems:
        print("INVALID inbox (%d problem(s)):" % len(problems))
        for problem in problems:
            print(" -", problem)
        return 1
    print("OK: %d candidate(s), %d feed(s)" % (n_candidates, n_feeds))
    return 0


if __name__ == "__main__":
    sys.exit(main())
