#!/usr/bin/env python3
"""Save the visible text of each competitor page as a monthly snapshot (step 1 of SKILL.md).

Keeps headings, paragraphs, list items, and buttons in page order; drops nav, footer, scripts, and styles.
Standard library only.

Usage:
    python3 scripts/snapshot.py --month 2026-11                      # fetch live URLs from config
    python3 scripts/snapshot.py --month 2026-11 --fixtures fixtures/2026-11   # demo: read saved pages
"""
import argparse
import datetime
import hashlib
import json
import re
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

KEEP = {"h1", "h2", "h3", "p", "li", "a", "button", "title"}
SKIP = {"nav", "footer", "script", "style", "noscript", "svg"}


class Extractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.blocks, self.stack, self.skip, self.buf = [], [], 0, []

    def handle_starttag(self, tag, attrs):
        if tag in SKIP:
            self.skip += 1
        elif tag in KEEP and not self.skip:
            self.stack.append(tag)
            self.buf = []

    def handle_endtag(self, tag):
        if tag in SKIP:
            self.skip = max(0, self.skip - 1)
        elif tag in KEEP and self.stack and self.stack[-1] == tag:
            self.stack.pop()
            text = re.sub(r"\s+", " ", "".join(self.buf)).strip()
            if text:
                self.blocks.append({"tag": tag, "text": text})
            self.buf = []

    def handle_data(self, data):
        if self.stack and not self.skip:
            self.buf.append(data)


def extract(html):
    p = Extractor()
    p.feed(html)
    return p.blocks


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--month", required=True, help="YYYY-MM")
    ap.add_argument("--config", default="config/competitors.json")
    ap.add_argument("--fixtures", help="Read saved HTML files from this folder instead of fetching")
    ap.add_argument("--out", default="snapshots")
    args = ap.parse_args()
    cfg = json.load(open(args.config, encoding="utf-8"))
    out = Path(args.out) / args.month
    out.mkdir(parents=True, exist_ok=True)
    for c in cfg["competitors"]:
        if args.fixtures:
            html = (Path(args.fixtures) / c["fixture"]).read_text(encoding="utf-8")
        else:
            req = urllib.request.Request(c["url"], headers={"User-Agent": "competitor-tracker/1.0"})
            html = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace")
        blocks = extract(html)
        text = " ".join(b["text"] for b in blocks)
        snap = {"competitor": c["id"], "name": c["name"], "url": c["url"], "month": args.month,
                "captured": datetime.date.today().isoformat(),
                "sha256": hashlib.sha256(text.encode()).hexdigest()[:16], "blocks": blocks}
        (out / f"{c['id']}.json").write_text(json.dumps(snap, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"{c['id']}: {len(blocks)} blocks -> {out / (c['id'] + '.json')}")


if __name__ == "__main__":
    main()
