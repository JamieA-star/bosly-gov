#!/usr/bin/env python3
"""
Check: the live crontab is the intended one, job for job.

ops.crontab_matches_the_list (q47, 10 Dec 2026). cron_sanity and
cron_has_no_clashes compare the live crontab only with itself, so a
deleted job passes both: the mail sync and waiting_well were gone for 24
days. The intended crontab is now kept in manifests/crontab.list, from
Jamie's `crontab -l` with the secrets cut out.

Assertions:
  1. `crontab -l` can be read. If not, the check cannot be evaluated and
     fails.
  2. Every job in manifests/crontab.list is in the live crontab.
  3. Every job in the live crontab is in the list. A new job means the
     list is updated in the same change.

NEVER PRINTS A SECRET. Live lines that set a variable (NAME=value, where
a secret may sit) are skipped and never printed. In job lines the
x-cron-secret header value, any secret=, token= or key= value, any Bearer
token and any long token-like string are written as *** before they are
compared or printed. The list itself holds only ***.

Exit 0 if all hold, 1 otherwise.

Run:
    python3 checks/crontab_matches_the_list.py
"""

import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIST = ROOT / "manifests" / "crontab.list"

VARIABLE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*\s*=")
MASKS = [
    (re.compile(r"(x-cron-secret:\s*)[^\"'\s]+", re.I), r"\1***"),
    (re.compile(r"((?:secret|token|key|password)=)[^&\"'\s]+", re.I), r"\1***"),
    (re.compile(r"(Bearer\s+)[^\"'\s]+", re.I), r"\1***"),
    # Anything else that looks like a secret: 24+ letters, digits, _ or -
    # with no slash or dot (so paths and host names are left alone).
    (re.compile(r"(?<![\w/.\-])[A-Za-z0-9_\-]{24,}(?![\w/.\-])"), "***"),
]


def masked(line: str) -> str:
    for rx, to in MASKS:
        line = rx.sub(to, line)
    return line


def jobs(text: str) -> list:
    """Job lines, whitespace collapsed and masked. Comments, blank lines
    and variable lines are dropped, never kept or printed."""
    out = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or VARIABLE.match(line):
            continue
        out.append(masked(" ".join(line.split())))
    return out


def compare(expected_text: str, live_text: str) -> list:
    """The problems, as lines safe to print."""
    want = Counter(jobs(expected_text))
    have = Counter(jobs(live_text))
    bad = []
    if not want:
        bad.append("manifests/crontab.list has no jobs")
    for job in sorted((want - have).elements()):
        bad.append(f"listed but not in crontab -l: {job}")
    for job in sorted((have - want).elements()):
        bad.append(f"in crontab -l but not listed (add it to manifests/crontab.list, or remove it): {job}")
    return bad


def main() -> int:
    print("Invariant: the live crontab matches manifests/crontab.list")
    try:
        expected = LIST.read_text(encoding="utf-8")
    except OSError:
        print("  FAIL: manifests/crontab.list cannot be read")
        return 1
    try:
        r = subprocess.run(["crontab", "-l"], capture_output=True, text=True, timeout=20)
    except Exception:
        print("  FAIL: crontab -l could not be run; cannot evaluate")
        return 1
    if r.returncode != 0:
        # Not r.stderr: keep the output to words this check wrote.
        print(f"  FAIL: crontab -l exited {r.returncode}; cannot evaluate")
        return 1
    bad = compare(expected, r.stdout)
    for b in bad:
        print(f"  FAIL: {b}")
    if bad:
        return 1
    print(f"  PASS: {sum(Counter(jobs(expected)).values())} jobs, the same in both")
    return 0


if __name__ == "__main__":
    sys.exit(main())
