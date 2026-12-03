#!/usr/bin/env python3
"""
Check: the pile never stores whose account asked an unanswered question.

accord.unknown_intents_without_user_id (Jamie, 3 Dec 2026). Gov's
/api/unanswered tagged each pile item "userId:<id>", and the founder's
tools may send pile items to Anthropic. Accord now sends the shape only
(tests/invariants/unanswered-has-no-account.ts); this is Gov's half.

Checks, in server.py handle_api_unanswered and
scripts/backfill_unanswered.py:
  1. The handler does not require a userId and never puts one in tags.
  2. The backfill script never writes a userId tag.

Exit 0 if both hold, 1 otherwise.

Run:
    python3 checks/unanswered_has_no_user.py
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def handler(src: str) -> str:
    m = re.search(r"def handle_api_unanswered\(self\)[^\n]*\n", src)
    if not m:
        return ""
    rest = src[m.end():]
    end = re.search(r"\n    def ", rest)
    return rest[: end.start()] if end else rest


def code(s: str) -> str:
    s = re.sub(r'"""[\s\S]*?"""', "", s)
    return re.sub(r"#[^\n]*", "", s)


def main() -> int:
    print("Invariant: the pile stores no userId for unanswered questions")
    bad = []
    h = code(handler((ROOT / "server.py").read_text(encoding="utf-8")))
    if not h:
        bad.append("server.py: handle_api_unanswered not found")
    else:
        if re.search(r"userId", h):
            bad.append("server.py: handle_api_unanswered still reads or writes userId")
        if re.search(r"tags\s*=\s*f?[\"'][^\"']*user", h, re.I):
            bad.append("server.py: handle_api_unanswered tags a user")
    bf = ROOT / "scripts" / "backfill_unanswered.py"
    if bf.exists() and re.search(r"tags\s*=\s*f?[\"'][^\"']*userId", code(bf.read_text(encoding="utf-8"))):
        bad.append("scripts/backfill_unanswered.py writes a userId tag")
    for b in bad:
        print("  FAIL: " + b)
    if bad:
        print(f"SUMMARY: FAIL ({len(bad)})")
        return 1
    print("SUMMARY: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
