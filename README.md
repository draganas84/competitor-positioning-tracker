# Competitor positioning tracker

A Claude Code skill and scripts that track competitor messaging every month. It snapshots competitor pages,
maps what they claim by buying theme, reports what changed, shows the positioning gaps, and ends in a sales
battlecard where every competitor claim quotes their own page.

Built by [Dragana Cosic](https://draganacosic.pro) with Claude Code.

> **About the data:** all companies are fictional. The demo tracks three made-up competitors of the Acme
> Sensing AR60, the radar sensor from [datasheet-to-launch-kit](https://github.com/draganas84/datasheet-to-launch-kit),
> across two months of saved pages in `fixtures/`. With real URLs in `config/competitors.json`, the same
> scripts fetch live pages.

## The problem

Competitive intelligence usually fails in one of two ways:

- **It goes stale.** Someone builds a battlecard at launch, and nobody notices when a competitor changes
  its headline six months later.
- **It drifts from the facts.** "They can't count people" gets repeated in sales calls long after the
  competitor added counting. One wrong claim in front of a buyer costs more credibility than the battlecard
  ever earned.

## How it works

| Step | What happens | Done by |
|---|---|---|
| 1. Snapshot | Saves the visible text of each competitor page for the month | `snapshot.py` |
| 2. Change report | Hero changes, added, removed, and edited text since last month | `diff_snapshots.py` |
| 3. Messaging map | Each claim tagged with a buying theme and an exact quote | Claude |
| 4. Matrix and gaps | Verifies every quote, scores themes, lists gaps and theme moves | `build_matrix.py` |
| 5. Battlecard | What changed, where they win, where we win, questions, landmines | Claude |
| 6. Check | Every citation exists and every number matches its source | `check_battlecard.py` |
| 7. Review | A product marketer reads it before sales does | You |

The model reads and writes. Scripts decide everything that can be checked: whether a quote is really on the
page, whether it sits in the headline, and how each theme scores.

## November 2026 results

![Positioning matrix](docs/matrix-2026-11.png)

View the reports live: [positioning matrix](https://draganas84.github.io/competitor-positioning-tracker/reports/matrix-2026-11.html) ·
[change report](https://draganas84.github.io/competitor-positioning-tracker/reports/changes-2026-11.html) · [battlecard](https://draganas84.github.io/competitor-positioning-tracker/reports/battlecard-2026-11.html)

From [the change report](reports/changes-2026-11.md) and [the matrix](reports/matrix-2026-11.md):

- **Kestrel rewrote its headline** from range to "Privacy-first occupancy sensing with radar" and added
  people counting. It moved straight onto the AR60's two lead themes.
- **Brightfield added a wired Modbus version**, so it can now show up in building automation projects.
- **Nordvik moved from retail into offices**, still with camera-based counting.
- **Gaps:** stationary detection is the only theme the AR60 owns alone. On price and on wireless install,
  competitors make claims with proof and the AR60 makes none.

The [battlecard](reports/battlecard-2026-11.md) turns this into talk tracks, including where each
competitor honestly wins.

## Does the checker work?

`tests/seeded_battlecard.md` plants five typical battlecard mistakes. `tests/run_tests.py` confirms each is
caught and the real battlecard passes:

| Planted error | Caught by |
|---|---|
| Competitor range inflated from 10 m to 12 m | BC-02 number not in cited claim |
| A competitor price with no citation | BC-03 uncited number |
| Competitor accuracy changed from 98% to 99% | BC-02 number not in cited claim |
| A citation to a claim that doesn't exist | BC-01 unknown ID |
| An em dash | BC-04 house style |

Suggested questions for reps ("How will you handle people who sit still for 20 minutes?") are exempt,
since they're prompts, not claims.

## What went wrong while building it

- **The matrix hid the most important move.** Nordvik's entry into offices was first tagged as "people
  counting", a theme it already had, so it didn't show up as a change. Adding an "office occupancy" theme
  made it visible. The lesson: themes should follow how buyers decide, not how features are grouped.
- **The gap logic had a hole.** Themes where the AR60 has proof and competitors only mention it fell into no
  category. They're now listed as "We lead".
- **Rewrites look like deletions.** Kestrel's new subheadline was too different from the old one to match as
  an edit, so the change report lists it as one line removed and one added. The hero section at the top of
  each competitor's report catches it either way.

## Running it

Python 3.9+, standard library only.

```bash
python3 scripts/snapshot.py --month 2026-11 --fixtures fixtures/2026-11   # or without --fixtures for live URLs
python3 scripts/diff_snapshots.py --from 2026-10 --to 2026-11 --out reports/changes-2026-11.md
python3 scripts/build_matrix.py --month 2026-11 --prev 2026-10
python3 scripts/check_battlecard.py reports/battlecard-2026-11.md --month 2026-11 --prev 2026-10
python3 tests/run_tests.py
```

To run it monthly, copy `examples/monthly-snapshot.yml` to `.github/workflows/` once real URLs are in the
config. GitHub Actions then commits a snapshot and change report on the 1st of each month. The messaging
map and battlecard steps run in [Claude Code](https://claude.com/claude-code) with
`skills/competitor-tracker`.

For the demo, the messaging maps and battlecard were written in a Claude Code session following the skill;
every other output comes from the scripts.

## Repo structure

```
skills/competitor-tracker/   SKILL.md
config/                      competitors, buying themes, our own messaging
fixtures/                    saved competitor pages for the demo (fictional)
snapshots/                   page text per month
messaging/                   claims per competitor per month, with quotes
reports/                     change report, matrix, battlecard
scripts/                     snapshot, diff, matrix, battlecard check
tests/                       seeded errors and test runner
examples/                    GitHub Actions workflow for monthly runs
```
