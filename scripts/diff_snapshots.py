#!/usr/bin/env python3
"""Report what changed on each competitor page between two monthly snapshots (step 2 of SKILL.md).

Each text block is matched to its closest block in the other month. Blocks with no close match are
added or removed; close but not identical blocks are changed, with the old and new text side by side.
The hero (title, h1, and first paragraph) is reported separately, because a hero change usually means
a positioning change.

Usage:
    python3 scripts/diff_snapshots.py --from 2026-10 --to 2026-11 --out reports/changes-2026-11.md
"""
import argparse
import difflib
import json
from pathlib import Path

MATCH = 0.6  # similarity above this counts as the same block, edited


def load(month, cid):
    p = Path("snapshots") / month / f"{cid}.json"
    return json.load(open(p, encoding="utf-8")) if p.exists() else None


def hero(blocks):
    h1 = next((b["text"] for b in blocks if b["tag"] == "h1"), "")
    i = next((k for k, b in enumerate(blocks) if b["tag"] == "h1"), None)
    sub = next((b["text"] for b in blocks[i + 1:] if b["tag"] == "p"), "") if i is not None else ""
    return h1, sub


def ratio(a, b):
    return difflib.SequenceMatcher(None, a, b).ratio()


def compare(old, new):
    old_t = [b["text"] for b in old]
    new_t = [b["text"] for b in new]
    added, removed, changed = [], [], []
    used = set()
    for n in new_t:
        if n in old_t:
            used.add(old_t.index(n))
            continue
        best = max(((ratio(o, n), k) for k, o in enumerate(old_t) if k not in used and o not in new_t),
                   default=(0, None))
        if best[0] >= MATCH:
            used.add(best[1])
            changed.append((old_t[best[1]], n))
        else:
            added.append(n)
    removed = [o for k, o in enumerate(old_t) if k not in used and o not in new_t]
    return added, removed, changed


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--from", dest="frm", required=True)
    ap.add_argument("--to", required=True)
    ap.add_argument("--config", default="config/competitors.json")
    ap.add_argument("--out")
    args = ap.parse_args()
    cfg = json.load(open(args.config, encoding="utf-8"))
    lines = [f"# Competitor changes: {args.frm} to {args.to}", ""]
    summary = []
    for c in cfg["competitors"]:
        old, new = load(args.frm, c["id"]), load(args.to, c["id"])
        lines.append(f"## {c['name']} ({c['product']})")
        if not old or not new:
            lines += ["", "Missing snapshot; nothing to compare.", ""]
            continue
        if old["sha256"] == new["sha256"]:
            lines += ["", "No change.", ""]
            summary.append(f"| {c['name']} | No | 0 | 0 | 0 |")
            continue
        added, removed, changed = compare(old["blocks"], new["blocks"])
        oh, nh = hero(old["blocks"]), hero(new["blocks"])
        hero_changed = oh != nh
        lines.append("")
        if hero_changed:
            lines += ["**Hero changed (likely a positioning change):**", "",
                      f"- Before: \"{oh[0]}\" / \"{oh[1]}\"", f"- After: \"{nh[0]}\" / \"{nh[1]}\"", ""]
        for title, items in (("Added", added), ("Removed", removed)):
            if items:
                lines += [f"**{title}:**", ""] + [f"- \"{t}\"" for t in items] + [""]
        if changed:
            lines += ["**Edited:**", ""] + [f"- \"{o}\"  \n  → \"{n}\"" for o, n in changed] + [""]
        summary.append(f"| {c['name']} | {'Yes' if hero_changed else 'No'} | {len(added)} | {len(removed)} | {len(changed)} |")
    table = ["| Competitor | Hero changed | Added | Removed | Edited |", "|---|---|---|---|---|"] + summary + [""]
    report = "\n".join(lines[:2] + table + lines[2:])
    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(report, encoding="utf-8")
        print(f"-> {args.out}")
    else:
        print(report)


if __name__ == "__main__":
    main()
