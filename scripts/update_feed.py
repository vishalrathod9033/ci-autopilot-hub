#!/usr/bin/env python3
"""
Zero-Key 24/7 Feed Updater for CI-Autopilot Hub (GitHub Pages)
Fetches latest GitHub Actions / CI / Security issues from public Hacker News API
and writes clean JSON into data/live_feed.json every 6 hours via GitHub Actions.
Zero API keys or secrets required.
"""

import json
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

USER_AGENT = "Mozilla/5.0 (compatible; CIAutopilotHub/1.0; +https://github.com)"
OUT_FILE = Path("data/live_feed.json")

QUERIES = [
    "github actions cost OR bill OR slow",
    "github actions security OR permission",
    "dependabot OR renovate",
]


def fetch_hn(query: str, limit: int = 8) -> list[dict]:
    url = (
        "https://hn.algolia.com/api/v1/search_by_date?"
        f"query={urllib.parse.quote(query)}&tags=story&hitsPerPage={limit}"
    )
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=15) as resp:
        data = json.loads(resp.read().decode("utf-8", errors="replace"))
    items = []
    for hit in data.get("hits", []):
        obj_id = hit.get("objectID")
        title = (hit.get("title") or "").strip()
        if not obj_id or not title:
            continue
        link = hit.get("url") or f"https://news.ycombinator.com/item?id={obj_id}"
        items.append({
            "id": str(obj_id),
            "title": title,
            "url": link,
            "points": hit.get("points") or 0,
            "comments": hit.get("num_comments") or 0,
            "created_at": hit.get("created_at", ""),
        })
    return items


def main() -> int:
    seen = set()
    merged = []
    for q in QUERIES:
        try:
            for item in fetch_hn(q):
                if item["id"] not in seen:
                    seen.add(item["id"])
                    merged.append(item)
        except Exception as exc:
            print(f"[WARN] Query failed ({q}): {exc}")

    merged.sort(key=lambda x: x.get("created_at", ""), reverse=True)
    payload = {
        "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "count": len(merged[:18]),
        "items": merged[:18],
    }
    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    OUT_FILE.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"[DONE] Saved {payload['count']} live items to {OUT_FILE}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
