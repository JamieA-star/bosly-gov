#!/usr/bin/env python3
"""
Check: a consultancy enquiry can be cleared, and both sides agree how.

gov.enquiry_status_clears (q50, Jamie 10 Dec 2026): an enquiry is
cleared when Jamie replies to it from Bosly (Accord) or tells the butler
to mark it handled (Gov). Before, nothing moved one off "new".

Assertions:
  1. routers/enquiries.py's self-test passes (temp files only): open =
     "new" and not handled; mark_handled appends one line with nothing
     personal; the enquiry file is never rewritten; the butler's list
     holds no name, address or message.
  2. The butler has both tools: enquiries_open and enquiry_mark_handled.
  3. The orientation (lib/orientation.py, which bin/bosly runs since q168)
     leaves handled enquiries out of its "new consultancy enquiry" count.
  4. Accord writes the same handled file with the same field
     (lib/consultancy/enquiries.ts, enquiryStatus.ts), and cron/outbox
     calls it. If Accord cannot be read, the check cannot be evaluated.

Accord is read from ACCORD_ROOT, default /home/bosly_accord/bosly-1.0.

Exit 0 if all hold, 1 otherwise.

Run:
    python3 checks/enquiries_clear.py
"""

import contextlib
import io
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ACCORD = Path(os.environ.get("ACCORD_ROOT", "/home/bosly_accord/bosly-1.0"))
HANDLED = "consultancy-enquiries-handled.jsonl"


def main() -> int:
    print("Invariant: consultancy enquiries can be cleared")
    bad = []

    sys.path.insert(0, str(ROOT))
    try:
        from routers import enquiries
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = enquiries._selftest()
        if rc != 0:
            bad.append("routers/enquiries.py self-test failed:\n" + out.getvalue())
    except Exception as e:
        bad.append(f"routers/enquiries.py could not run: {e}")

    tools = (ROOT / "routers" / "tools.py").read_text(encoding="utf-8")
    for name in ("enquiries_open", "enquiry_mark_handled"):
        if not re.search(r'"name":\s*"' + name + r'"[\s\S]{0,800}?"fn":\s*' + name + r"\b", tools):
            bad.append(f"routers/tools.py: no {name} tool")

    orient = (ROOT / "lib" / "orientation.py").read_text(encoding="utf-8")
    if not ("-handled.jsonl" in orient and "enquiry_ts" in orient and re.search(r'status"\)\s*==\s*"new"\s+and\s+r\.get\("ts"\)\s+not\s+in\s+done', orient)):
        bad.append("lib/orientation.py: the new-enquiry count does not leave out handled ones")

    lib = ACCORD / "lib" / "consultancy" / "enquiries.ts"
    status = ACCORD / "lib" / "consultancy" / "enquiryStatus.ts"
    cron = ACCORD / "app" / "api" / "cron" / "outbox" / "route.ts"
    if not (ACCORD / "app").is_dir():
        bad.append(f"cannot read Accord at ACCORD_ROOT ({ACCORD}); cannot evaluate assertion 4")
    elif not (lib.is_file() and status.is_file() and cron.is_file()):
        bad.append("Accord has no lib/consultancy/enquiries.ts or enquiryStatus.ts (q50 not in)")
    else:
        if HANDLED not in lib.read_text(encoding="utf-8"):
            bad.append(f"Accord writes a different handled file (expected {HANDLED})")
        if "enquiry_ts" not in status.read_text(encoding="utf-8"):
            bad.append("Accord's handled line has no enquiry_ts")
        if not re.search(r"markEnquiriesReplied\(\s*to\s*\)", cron.read_text(encoding="utf-8")):
            bad.append("Accord's cron/outbox does not clear an enquiry on a reply")

    for b in bad:
        print(f"  FAIL: {b}")
    if bad:
        return 1
    print("  PASS: cleared by a reply (Accord) or by the butler (Gov); both use one handled file")
    return 0


if __name__ == "__main__":
    sys.exit(main())
