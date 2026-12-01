#!/usr/bin/env python3
"""Verify the messaging maps and build the positioning matrix and gap list (step 4 of SKILL.md).

For every competitor claim in messaging/<month>/<id>.json:
  - the quote must appear verbatim in that month's snapshot, or the run fails (no invented claims),
  - the theme must exist in config/themes.json,
  - placement is computed from the snapshot, not taken from the model: "hero" if the quote is in the
    page title, h1, or the paragraph right after it; otherwise "section".

Scores per theme: 3 = in the hero, 2 = in a section with proof (a number or certification),
1 = in a section without proof, 0 = not claimed. A competitor's theme score is its strongest claim.

Usage:
    python3 scripts/build_matrix.py --month 2026-11 [--prev 2026-10]
Writes reports/matrix-<month>.md and reports/matrix-<month>.html. Exit code 1 if any quote fails.
"""
import argparse
import html
import json
import sys
from pathlib import Path

LABEL = {3: "Hero", 2: "Proof", 1: "Mention", 0: ""}


def hero_texts(blocks):
    out = [b["text"] for b in blocks if b["tag"] in ("title", "h1")]
    i = next((k for k, b in enumerate(blocks) if b["tag"] == "h1"), None)
    if i is not None:
        out += [b["text"] for b in blocks[i + 1:] if b["tag"] == "p"][:1]
    return out


def score_month(month, cfg, themes, errors):
    scores, claims_out = {}, {}
    for c in cfg["competitors"]:
        snap = json.load(open(f"snapshots/{month}/{c['id']}.json", encoding="utf-8"))
        msg = json.load(open(f"messaging/{month}/{c['id']}.json", encoding="utf-8"))
        full = " ".join(b["text"] for b in snap["blocks"])
        heroes = hero_texts(snap["blocks"])
        s = {t: 0 for t in themes}
        for cl in msg["claims"]:
            if cl["theme"] not in themes:
                errors.append(f"{month} {cl['id']}: unknown theme {cl['theme']}")
                continue
            if cl["quote"] not in full:
                errors.append(f"{month} {cl['id']}: quote not in snapshot: \"{cl['quote']}\"")
                continue
            placement = "hero" if any(cl["quote"] in h for h in heroes) else "section"
            cl["placement"] = placement
            sc = 3 if placement == "hero" else (2 if cl["proof"] in ("number", "certification") else 1)
            s[cl["theme"]] = max(s[cl["theme"]], sc)
        scores[c["id"]], claims_out[c["id"]] = s, msg["claims"]
    return scores, claims_out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--month", required=True)
    ap.add_argument("--prev")
    ap.add_argument("--config", default="config/competitors.json")
    args = ap.parse_args()
    cfg = json.load(open(args.config, encoding="utf-8"))
    themes = json.load(open("config/themes.json", encoding="utf-8"))
    ours = json.load(open("config/our_messaging.json", encoding="utf-8"))
    errors = []
    cur, claims = score_month(args.month, cfg, themes, errors)
    prev = score_month(args.prev, cfg, themes, errors)[0] if args.prev else None
    if errors:
        print("\n".join("FAIL " + e for e in errors))
        sys.exit(1)

    us = {t: 0 for t in themes}
    for cl in ours["claims"]:
        us[cl["theme"]] = max(us[cl["theme"]], 3 if cl["placement"] == "hero" else 2)
    comps = cfg["competitors"]
    cols = [("us", ours["product"])] + [(c["id"], c["name"]) for c in comps]
    allsc = {"us": us, **cur}

    gaps = {"Contested (we and a competitor both lead with proof)": [], "We lead (competitors mention it without proof)": [], "Ours alone": [],
            "We're silent (a competitor claims it with proof, we don't)": [], "Open (nobody claims it)": []}
    for t, desc in themes.items():
        rivals = [c["name"] for c in comps if cur[c["id"]][t] >= 2]
        anyrival = any(cur[c["id"]][t] > 0 for c in comps)
        if us[t] >= 2 and rivals:
            gaps["Contested (we and a competitor both lead with proof)"].append(f"{desc}: {', '.join(rivals)}")
        elif us[t] >= 2 and anyrival:
            gaps["We lead (competitors mention it without proof)"].append(
                f"{desc}: {', '.join(c['name'] for c in comps if cur[c['id']][t] > 0)}")
        elif us[t] >= 2 and not anyrival:
            gaps["Ours alone"].append(desc)
        elif us[t] == 0 and rivals:
            gaps["We're silent (a competitor claims it with proof, we don't)"].append(f"{desc}: {', '.join(rivals)}")
        elif us[t] == 0 and not anyrival:
            gaps["Open (nobody claims it)"].append(desc)

    md = [f"# Positioning matrix: {args.month}", "",
          "Scores: 3 = hero, 2 = section with proof, 1 = mention, blank = not claimed. Competitor scores come "
          "from quotes verified against that month's snapshot.", "",
          "| Theme | " + " | ".join(n for _, n in cols) + " |", "|---" * (len(cols) + 1) + "|"]
    for t, desc in themes.items():
        md.append(f"| {desc} | " + " | ".join(LABEL[allsc[k][t]] for k, _ in cols) + " |")
    md += [""]
    for g, items in gaps.items():
        md += [f"## {g}", ""] + ([f"- {i}" for i in items] or ["- None"]) + [""]
    if prev:
        md += [f"## Theme moves since {args.prev}", ""]
        moves = []
        for c in comps:
            for t, desc in themes.items():
                a, b = prev[c["id"]][t], cur[c["id"]][t]
                if a != b:
                    verb = "new" if a == 0 else ("dropped" if b == 0 else ("up" if b > a else "down"))
                    moves.append(f"- {c['name']}: {desc}, {verb} ({LABEL[a] or 'none'} → {LABEL[b] or 'none'})")
        md += (moves or ["- No theme moves"]) + [""]
    Path("reports").mkdir(exist_ok=True)
    Path(f"reports/matrix-{args.month}.md").write_text("\n".join(md), encoding="utf-8")

    shade = {3: "#1d6b66", 2: "#6fae9f", 1: "#cfe5dc", 0: "#ffffff"}
    ink = {3: "#fff", 2: "#fff", 1: "#14212e", 0: "#14212e"}
    rows = "".join(
        f"<tr><th>{html.escape(desc)}</th>" + "".join(
            f'<td style="background:{shade[allsc[k][t]]};color:{ink[allsc[k][t]]}">{LABEL[allsc[k][t]]}</td>'
            for k, _ in cols) + "</tr>" for t, desc in themes.items())
    page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Positioning matrix {args.month}</title><style>body{{font-family:system-ui,sans-serif;color:#14212e;max-width:960px;margin:24px auto;padding:0 16px}}
table{{border-collapse:collapse;width:100%;font-size:14px}}th,td{{border:1px solid #d9d4c7;padding:8px;text-align:center}}
tbody th{{text-align:left;font-weight:600;background:#faf8f3}}thead th{{background:#14212e;color:#fff}}.wrap{{overflow-x:auto}}</style></head>
<body><h1>Positioning matrix: {args.month}</h1><p>Hero = headline claim. Proof = claim backed by a number or certification. Mention = claim without proof.</p>
<div class="wrap"><table><thead><tr><th>Theme</th>{''.join(f'<th>{html.escape(n)}</th>' for _, n in cols)}</tr></thead><tbody>{rows}</tbody></table></div>
<p style="font-size:12px;color:#5f6b77">All companies are fictional, created for a portfolio demo.</p></body></html>"""
    Path(f"reports/matrix-{args.month}.html").write_text(page, encoding="utf-8")
    n = sum(len(v) for v in claims.values())
    print(f"{n} competitor claims verified -> reports/matrix-{args.month}.md, .html")


if __name__ == "__main__":
    main()
