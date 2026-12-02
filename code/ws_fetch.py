#!/usr/bin/env python3
"""Fetch Wikisource wikitext for a list of titles, batched, rate-limit aware.

Usage: python3 ws_fetch.py <cache_dir> <titles_file>

Titles file: one page title per line. Results are cached as
<cache_dir>/<title with / and space replaced>.wikitext; progress is recorded
in <titles_file>.done so re-runs only fetch what is missing.
"""
import json
import os
import sys
import time
import urllib.parse
import urllib.request

API = "https://zh.wikisource.org/w/api.php"
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"


def fetch_batch(titles, max_tries=8):
    data = urllib.parse.urlencode({
        "action": "query",
        "prop": "revisions",
        "rvprop": "content",
        "rvslots": "main",
        "format": "json",
        "redirects": "1",
        "titles": "|".join(titles),
    }).encode()
    for attempt in range(max_tries):
        req = urllib.request.Request(API, data=data, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=90) as r:
            body = r.read().decode()
        if "too many requests" in body.lower():
            wait = min(300, 20 * (2 ** attempt))
            print(f"  rate-limited, waiting {wait}s (attempt {attempt+1})", flush=True)
            time.sleep(wait)
            continue
        d = json.loads(body)
        out, missing = {}, []
        for p in d["query"]["pages"].values():
            if "missing" in p:
                missing.append(p["title"])
                continue
            try:
                out[p["title"]] = p["revisions"][0]["slots"]["main"]["*"]
            except (KeyError, IndexError):
                missing.append(p["title"])
        return out, missing
    raise RuntimeError("gave up after retries")


def safe_name(title):
    return title.replace("/", "__").replace(" ", "_")


def main(cache_dir, title_file):
    os.makedirs(cache_dir, exist_ok=True)
    titles = [l.strip() for l in open(title_file) if l.strip()]
    done = set()
    if os.path.exists(f"{title_file}.done"):
        done = set(open(f"{title_file}.done").read().splitlines())
    todo = [t for t in titles if t not in done]
    for i in range(0, len(todo), 50):
        batch = todo[i:i + 50]
        print(f"batch {i//50+1}: {len(batch)} titles", flush=True)
        got, missing = fetch_batch(batch)
        for title, wikitext in got.items():
            with open(os.path.join(cache_dir, safe_name(title) + ".wikitext"), "w") as f:
                f.write(wikitext)
        with open(f"{title_file}.done", "a") as f:
            for title in got:
                f.write(title + "\n")
        if missing:
            print("  MISSING:", missing, flush=True)
        print(f"  ok: {len(got)}", flush=True)
        if i + 50 < len(todo):
            time.sleep(30)
    print("ALL DONE", flush=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
