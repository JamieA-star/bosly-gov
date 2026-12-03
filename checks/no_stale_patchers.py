#!/usr/bin/env python3
"""
Check: no stale one-off patcher sits in a repo root.

ops.no_stale_patchers (FOUND 10 Nov). The working agreement says a
patcher is committed, run, verified, then deleted. Twenty-nine
patch_*.py files were found sitting in the repo root, each one able to
rewrite a file again if anyone ran it by mistake.

THE CHECK: any patch_*.py at the top of bosly-gov or bosly-1.0 that was
last changed more than a day ago fails. A fresh one (under a day) is
allowed: it is still being run and verified.

Roots: this repo (from the file's own path) and the accord repo
(ACCORD_ROOT, default /home/bosly_accord/bosly-1.0). A root that is not
there or cannot be read is reported and skipped, never passed silently
as "nothing found" without saying so.

Exit 0 if none is stale, 1 otherwise.

Run:
    python3 checks/no_stale_patchers.py
"""

import os
import sys
import time
from pathlib import Path

MAX_AGE_S = 24 * 60 * 60
GOV_ROOT = Path(__file__).resolve().parents[1]
ACCORD_ROOT = Path(os.environ.get("ACCORD_ROOT", "/home/bosly_accord/bosly-1.0"))


def stale_in(root: Path, now: float):
    out = []
    for p in sorted(root.glob("patch_*.py")):
        age = now - p.stat().st_mtime
        if age > MAX_AGE_S:
            out.append((p, age))
    return out


def main() -> int:
    print("Invariant: no stale patch_*.py in a repo root")
    now = time.time()
    stale = []
    for root in (GOV_ROOT, ACCORD_ROOT):
        try:
            if not root.is_dir():
                print(f"  SKIP: {root} is not there")
                continue
            found = stale_in(root, now)
        except PermissionError:
            print(f"  SKIP: {root} cannot be read")
            continue
        print(f"  {root}: {len(found)} stale")
        stale += found
    for p, age in stale:
        print(f"  FAIL: {p} last changed {age / 3600:.0f} hours ago; delete it once it has run")
    if stale:
        print(f"SUMMARY: FAIL ({len(stale)} stale patcher(s))")
        return 1
    print("SUMMARY: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
