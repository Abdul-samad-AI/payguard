"""Proves the suite catches defects: plant each bug and expect test failures."""
import os
import subprocess
import sys
from pathlib import Path

BUGS = {
    "race": "Parallel requests spend the same money twice",
    "no_idempotency": "A network retry charges the customer twice",
    "overdraft": "Balance can go below zero",
    "negative_amount": "A negative amount pulls money from the receiver",
    "self_transfer": "A user can send money to themselves",
    "lost_ledger_entry": "Credit is missing from the ledger",
}


def run(bug):
    return subprocess.run([sys.executable, "-m", "pytest", "-q", "-m", "not ui",
                           "-o", "addopts=--strict-markers"],
                          env={**os.environ, "BUG": bug}, capture_output=True, text=True, check=False)


baseline = run("")
if baseline.returncode != 0:
    sys.exit("Clean build must pass first:\n" + baseline.stdout)

rows, caught = ["| Planted bug | Risk | Result |", "|---|---|---|"], 0
for bug, risk in BUGS.items():
    found = run(bug).returncode == 1  # 1 = tests failed; other codes are setup errors
    caught += found
    rows.append(f"| {bug} | {risk} | {'CAUGHT' if found else 'MISSED'} |")

report = "\n".join(rows) + f"\n\n**Defects caught: {caught}/{len(BUGS)}**\n"
Path("reports").mkdir(exist_ok=True)
Path("reports/scorecard.md").write_text(report)
print(report)
sys.exit(0 if caught == len(BUGS) else 1)
