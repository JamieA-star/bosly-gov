#!/usr/bin/env python3
"""
Check: every item id in PLAN.md is used once.

gov.plan_ids_are_unique (FOUND 24 Nov). accord.client_side_calendar_join
was the id of two items: the calendar-join shape (26 Oct) and the
four-trust-pages audit. A tick, a note or a sed meant for one could land
on the other, and NEXT.md / TODO.md showed the same id twice. Jamie,
3 Dec 2026: the trust-pages item is renamed accord.trust_pages_true
(~/audit/plan-ticks-4.sh), and this check keeps ids unique from now on.

An item line starts "[ ]", "[x]" or "[~]", then an optional tag such as
[LIVE], then the id. Open, part-done and done items all count: a done
item's id is not free to reuse.

Exit 0 if every id is unique, 1 otherwise.

Run:
    python3 checks/plan_ids_are_unique.py
"""

import re
import sys
from collections import defaultdict
from pathlib import Path

PLAN = Path(__file__).resolve().parents[1] / "PLAN.md"
ITEM = re.compile(r"^\[(?: |x|~)\]\s+(?:\[[A-Z]+\]\s+)?([a-z][\w\-]*\.[\w.\-]+)")


def main() -> int:
    print("Invariant: every PLAN.md item id is used once")
    seen = defaultdict(list)
    with open(PLAN, encoding="utf-8") as f:
        for n, line in enumerate(f, 1):
            m = ITEM.match(line)
            if m:
                seen[m.group(1)].append(n)
    dupes = {k: v for k, v in seen.items() if len(v) > 1}
    print(f"  {len(seen)} ids")
    if len(seen) < 50:
        print("  FAIL: self-check: fewer than 50 ids found; the pattern is broken")
        return 1
    for k, lines in sorted(dupes.items()):
        print(f"  FAIL: {k} on lines {', '.join(map(str, lines))}")
    if dupes:
        print(f"SUMMARY: FAIL ({len(dupes)} duplicate id(s))")
        return 1
    print("SUMMARY: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
