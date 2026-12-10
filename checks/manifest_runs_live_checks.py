#!/usr/bin/env python3
"""
Check: the manifest runs only live checks, and no check guards a route
that is gone.

q46 (10 Dec 2026), Jamie's answer to QUEUE-7 question 8. The three
executive_proxy checks guarded app/api/founder/proxy, which no longer
exists: two failed on every run and one curled a 404. They are retired
to checks/_retired, as executive_proxy_no_db was on 14 Nov. This check
keeps that from happening again quietly.

Assertions:
  1. Every `python3 checks/<name>.py` command in manifests/checks.yml is
     a file in checks/ (not in checks/_retired).
  2. No check in checks/_retired is still in the manifest.
  3. Every Accord route file a manifest check names by its full path
     (an api route.ts under Accord's app folder) exists in Accord. A check on a
     deleted route passes or fails for the wrong reason: retire it.

Accord is read from ACCORD_ROOT, default /home/bosly_accord/bosly-1.0.
If Accord cannot be read, the check cannot be evaluated and exits 1.

Exit 0 if all hold, 1 otherwise.

Run:
    python3 checks/manifest_runs_live_checks.py
"""

import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ACCORD = Path(os.environ.get("ACCORD_ROOT", "/home/bosly_accord/bosly-1.0"))

COMMAND = re.compile(r"command:\s*python3\s+(checks/\S+\.py)")
ROUTE_FILE = re.compile(r"bosly-1\.0/(app/api/[A-Za-z0-9_\-/\[\]\.]+?/route\.ts)")


def main() -> int:
    print("Invariant: the manifest runs only live checks")
    bad = []

    manifest = (ROOT / "manifests" / "checks.yml").read_text(encoding="utf-8")
    commands = COMMAND.findall(manifest)
    if not commands:
        print("  FAIL: no python3 checks found in manifests/checks.yml")
        return 1

    retired = {p.name for p in (ROOT / "checks" / "_retired").glob("*.py")}

    for rel in commands:
        path = ROOT / rel
        if "/_retired/" in rel:
            bad.append(f"{rel}: a retired check is in the manifest")
            continue
        if not path.is_file():
            bad.append(f"{rel}: in the manifest but not in checks/")
            continue
        if path.name in retired:
            bad.append(f"{rel}: also in checks/_retired; retire it fully or bring it back")

    if not (ACCORD / "app").is_dir():
        print(f"  FAIL: cannot read Accord at ACCORD_ROOT ({ACCORD}); cannot evaluate assertion 3")
        return 1

    for rel in commands:
        path = ROOT / rel
        if not path.is_file():
            continue
        for route in sorted(set(ROUTE_FILE.findall(path.read_text(encoding="utf-8")))):
            if not (ACCORD / route).is_file():
                bad.append(f"{rel}: guards {route}, which does not exist in Accord")

    for b in bad:
        print(f"  FAIL: {b}")
    if bad:
        return 1
    print(f"  PASS: {len(commands)} manifest checks are live, and every Accord route they name exists")
    return 0


if __name__ == "__main__":
    sys.exit(main())
