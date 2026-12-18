#!/usr/bin/env python3
"""TODO.md shows the top ten, most important first, and says where the rest are (q140).

Jamie, 18 Dec 2026: not alphabetical, not all 80. The order is
lib/next_action.py's, the same as the next action and NEXT.md.

  1. TODO.md opens with the next action.
  2. At most ten items, in the order PLAN.md gives today.
  3. It says how many more there are, and where to find them.
  4. NEXT.md has every open item, in the same order.
  5. The order puts BEFORE LAUNCH and BEFORE ADS first: none comes after an
     item without them.

If this fails after a plan change: python3 scripts/gen_todo.py

Run:
    python3 checks/todo_top_ten.py
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from lib.next_action import ranked, next_action

failed = 0


def check(name, ok, detail=""):
    global failed
    print(("  PASS: " if ok else "  FAIL: ") + name + (f" ({detail})" if detail and not ok else ""))
    failed += not ok


def main():
    rows = ranked()
    todo = (ROOT / "TODO.md").read_text(encoding="utf-8")
    nxt = (ROOT / "NEXT.md").read_text(encoding="utf-8")

    n = next_action(rows)
    if n:
        check("1. TODO.md opens with the next action", f"**Next: {n['summary']}** ({n['id']})\nWhy: {n['why']}" in todo.split("## ", 1)[0])

    shown = re.findall(r"^(\d+)\. \[[ ~]\] ([\w.\-]+) — ", todo, re.M)
    want = [r["id"] for r in rows[:10]]
    check("2. at most ten items", len(shown) <= 10, len(shown))
    check("2. numbered 1 to " + str(len(shown)), [int(a) for a, _ in shown] == list(range(1, len(shown) + 1)))
    check("2. the top ten, most important first", [b for _, b in shown] == want, [b for _, b in shown][:3])
    check("2. nothing else is listed", not re.search(r"^- \[[ ~x]\] ", todo, re.M))

    more = len(rows) - len(want)
    if more:
        check(f"3. it says {more} more, and where", f"**{more} more are not shown here**" in todo and "NEXT.md" in todo and "PLAN.md" in todo)
    else:
        check("3. it says that is everything", "That is everything open" in todo)

    listed = re.findall(r"^- \[ \] ([\w.\-]+) — ", nxt, re.M)
    check("4. NEXT.md: every open item, in the same order", listed == [r["id"] for r in rows], f"{len(listed)} of {len(rows)}")

    early = [r["when"] in ("BEFORE LAUNCH", "BEFORE ADS") for r in rows if r["tag"] != "BLOCKED"]
    check("5. BEFORE LAUNCH and BEFORE ADS come first", early == sorted(early, reverse=True))

    print(f"SUMMARY: {'PASS' if not failed else str(failed) + ' FAILED'}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
