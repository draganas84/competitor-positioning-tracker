#!/usr/bin/env python3
"""Check a battlecard's citations (step 6 of SKILL.md).

  BC-01  hard fail  A cited ID doesn't exist (competitor claims for this or last month, or our claims).
  BC-02  hard fail  A number in a sentence isn't in any claim the sentence cites.
  BC-03  hard fail  A sentence with a number cites nothing.
  BC-04  hard fail  Em dash.

Suggested questions in quotes ("How will you...?") are exempt from BC-02 and BC-03: they're prompts for
the rep, not claims.

Usage:
    python3 scripts/check_battlecard.py reports/battlecard-2026-11.md --month 2026-11 --prev 2026-10
"""
import argparse
import json
import re
import sys
from pathlib import Path

MARK = re.compile(r"\[([A-Z]+-\d{2}(?:\s*,\s*[A-Z]+-\d{2})*)\]")
NUM = re.compile(r"(?<![A-Za-z\d.,-])\d+(?:[.,]\d+)*")
NAMES = [r"\bRadar 60\b", r"\bAR60\b", r"\bSentra P2\b", r"\b20\d\d\b", r"\b[A-Z]{3,4}-\d{2}\b"]


def load_claims(months):
    claims = {}
    for m in months:
        for p in Path("messaging", m).glob("*.json"):
            for c in json.load(open(p, encoding="utf-8"))["claims"]:
                claims[c["id"]] = c["quote"] + " " + c["claim"]
    for c in json.load(open("config/our_messaging.json", encoding="utf-8"))["claims"]:
        claims[c["id"]] = c["claim"]
    return claims


def nums(s):
    for pat in NAMES:
        s = re.sub(pat, " ", s)
    return {n.replace(",", "") for n in NUM.findall(s)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--month", required=True)
    ap.add_argument("--prev")
    args = ap.parse_args()
    claims = load_claims([m for m in (args.prev, args.month) if m])
    fails = []
    for line in Path(args.file).read_text(encoding="utf-8").splitlines():
        if line.lstrip().startswith("#"):
            continue
        text = re.sub(r"[*_`]", "", line)
        for s in re.split(r"(?<=[.!?])\s+(?=[A-Z\[])", text.strip()):
            if not s:
                continue
            if "\u2014" in s:
                fails.append(("BC-04", "Em dash", s))
            ids = [i.strip() for m in MARK.findall(s) for i in m.split(",")]
            for i in ids:
                if i not in claims:
                    fails.append(("BC-01", f"Unknown ID {i}", s))
            body = MARK.sub(" ", s)
            body = re.sub(r"\"[^\"]*\?\"", " ", body)  # suggested questions
            n = nums(body)
            if n and not ids:
                fails.append(("BC-03", f"Number(s) {sorted(n)} with no citation", s))
            elif n:
                allowed = set().union(*(nums(claims[i]) for i in ids if i in claims))
                extra = sorted(n - allowed)
                if extra:
                    fails.append(("BC-02", f"Number(s) {extra} not in cited claims {ids}", s))
    for rule, msg, s in fails:
        print(f"FAIL {rule}: {msg}\n     \"{s[:200]}\"")
    print(f"{len(fails)} hard fail(s)")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
