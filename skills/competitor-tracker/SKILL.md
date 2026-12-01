---
name: competitor-tracker
description: Monthly competitor positioning tracker. Snapshots competitor pages, maps their messaging by theme with verified quotes, reports what changed, builds a positioning gap matrix, and writes a cited sales battlecard. Use when asked to track competitors, compare positioning, or update a battlecard.
---

# Competitor tracker

Runs once a month. Scripts do everything that can be checked mechanically; the model does the reading and
the writing, and every claim it makes about a competitor must quote that competitor's own page.

## Setup (once)

- `config/competitors.json`: competitor names, products, and URLs.
- `config/themes.json`: the buying themes to score. Start from the buyer's decision criteria, not from
  your own feature list, or the matrix will only show where you're strong.
- `config/our_messaging.json`: our own claims, each with a theme, a placement (hero or section), and a
  source.

## Monthly steps

1. **Snapshot.** `python3 scripts/snapshot.py --month YYYY-MM`. Saves the visible text of each page.

2. **Change report.** `python3 scripts/diff_snapshots.py --from <last month> --to YYYY-MM --out reports/changes-YYYY-MM.md`.
   Hero changes are listed first, because a new headline usually means new positioning.

3. **Messaging map.** For each competitor, read `snapshots/YYYY-MM/<id>.json` and write
   `messaging/YYYY-MM/<id>.json`: one entry per claim with `id` (keep last month's ID when a claim is
   unchanged, use a new ID when it changed), `theme` from `config/themes.json`, `claim` in plain words,
   `quote` copied exactly from the snapshot, and `proof` (`number`, `certification`, or `none`).
   Map only what the page says. Don't infer what the product can't do from what the page leaves out.

4. **Matrix.** `python3 scripts/build_matrix.py --month YYYY-MM --prev <last month>`. Fails if any quote
   isn't in the snapshot. Placement and scores are computed by the script, not chosen by the model.

5. **Battlecard.** Write `reports/battlecard-YYYY-MM.md`: what changed, then per competitor their pitch,
   where they win, where we win, questions to ask, and landmines. Cite every claim with its ID, like
   `[KES-02]` or `[ACME-04]`. Be honest about where competitors win; a battlecard that hides it loses deals.

6. **Check.** `python3 scripts/check_battlecard.py reports/battlecard-YYYY-MM.md --month YYYY-MM --prev <last month>`.
   Fix every failure in the battlecard, then rerun.

7. **Human review.** A product marketer reads the battlecard before sales sees it. The scripts prove the
   citations; they can't judge whether a "where we win" point is fair.

## Never

- Never state a competitor claim without a verified quote.
- Never call a competitor's missing claim a missing feature. Write "their page makes no claim about X".
- Never copy competitor text into our own messaging.
