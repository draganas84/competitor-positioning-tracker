#!/usr/bin/env python3
"""Check that the battlecard checker catches every seeded error and passes the real battlecard.

Usage (from the repo root): python3 tests/run_tests.py
"""
import subprocess
import sys

EXPECTED = {
    "Kestrel claims up to 12 m": "BC-02",
    "Brightfield sells from €29": "BC-03",
    "Nordvik claims 99%": "BC-02",
    "Kestrel offers a lifetime warranty": "BC-01",
    "We detect people who sit still": "BC-04",
}


def run(path):
    r = subprocess.run([sys.executable, "scripts/check_battlecard.py", path, "--month", "2026-11",
                        "--prev", "2026-10"], capture_output=True, text=True)
    return r.stdout


def main():
    out = run("tests/seeded_battlecard.md")
    failed = 0
    for start, rule in EXPECTED.items():
        ok = any(rule in a and start in b for a, b in zip(out.splitlines(), out.splitlines()[1:]))
        print(f"{'PASS' if ok else 'FAIL'}  {start!r} -> {rule}")
        failed += not ok
    exempt = "20 minutes" not in out
    print(f"{'PASS' if exempt else 'FAIL'}  suggested question with a number is exempt")
    failed += not exempt
    real = run("reports/battlecard-2026-11.md")
    clean = real.strip().endswith("0 hard fail(s)")
    print(f"{'PASS' if clean else 'FAIL'}  real battlecard: {real.strip().splitlines()[-1]}")
    failed += not clean
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
