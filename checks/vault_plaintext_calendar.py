#!/usr/bin/env python3
"""
Check: no calendar event is stored readable, except imported ones.

An event added in Bosly is encrypted in the browser. The server stores the
word "[encrypted]" as its title, and no notes, place or client. An event
imported from a calendar file is stored readable for now, and Privacy,
Safety and the FAQ say so (accord.encrypt_calendar_imports).

So, over every account nobody manages (managedById IS NULL):
  - source 'ics-import': allowed, and counted as a fact.
  - any other source with a readable title, notes, place, client name,
    phone or email: FAIL.

Until q113 (Jamie, 17 Dec 2026) this check counted "[encrypted]" as a
readable title, so it was wrong on every correct event, and it exited 0
even when it said FAIL. It now exits 1. Prices on a job (extras) are not
counted: the public pages say they are not encrypted.

It prints numbers and sources only, never the words it finds. A check that
cannot be evaluated (no DATABASE_URL, database unreachable, output that
makes no sense) exits 1: an unevaluated invariant is not a passing one.

DATABASE_URL comes from lib/db_url.py: the environment, then the app's
.env.production, because cron starts the runner without it (q112).

Run:
    python3 checks/vault_plaintext_calendar.py
"""
from __future__ import annotations

import os
import subprocess
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lib.db_url import database_url  # noqa: E402

# app/api/calendar/ics/import/route.ts writes this source, and only it.
ALLOWED_SOURCE = "ics-import"

COLUMNS = ("title", "description", "location", "clientName", "clientPhone", "clientEmail")


def readable(column: str) -> str:
    """Something is there, and it is not the placeholder for a locked value."""
    return f"""(btrim(coalesce(e."{column}", '')) NOT IN ('', '[encrypted]'))"""


SQL = f"""
SELECT e.source, count(*), {", ".join(f"count(*) FILTER (WHERE {readable(c)})" for c in COLUMNS)}
FROM "CalendarEvent" e
JOIN "User" u ON u.id = e."userId"
WHERE u."managedById" IS NULL
  AND ({" OR ".join(readable(c) for c in COLUMNS)})
GROUP BY e.source
ORDER BY 2 DESC;
"""


def could_not(why: str) -> int:
    print(f"  COULD NOT EVALUATE: {why}")
    print("")
    print("SUMMARY: COULD NOT EVALUATE (hard fail)")
    print("")
    return 1


def main() -> int:
    print("")
    print("Invariant: no readable calendar event, except imported ones")
    print("-" * 52)

    db_url = database_url()
    if not db_url:
        return could_not("no DATABASE_URL in the environment or .env.production")

    r = subprocess.run(["psql", db_url, "-X", "-tA", "-F", "\t", "-c", SQL], capture_output=True, text=True)
    if r.returncode != 0:
        return could_not(f"psql failed — {(r.stderr.strip().splitlines() or ['(no stderr)'])[0]}")

    try:
        rows = [(f[0], [int(n) for n in f[1:]]) for f in (line.split("\t") for line in r.stdout.splitlines() if line)]
        if any(len(n) != len(COLUMNS) + 1 for _, n in rows):
            raise ValueError
    except (ValueError, IndexError):
        return could_not("psql gave output that makes no sense")

    imported = sum(n[0] for source, n in rows if source == ALLOWED_SOURCE)
    bad = [(source, n) for source, n in rows if source != ALLOWED_SOURCE]
    print(f"  imported events, readable and allowed: {imported}")
    print(f"  any other readable events (should be 0): {sum(n[0] for _, n in bad)}")
    for source, n in bad:
        parts = ", ".join(f"{c} {k}" for c, k in zip(COLUMNS, n[1:]) if k)
        print(f"    source {source or '(none)'}: {n[0]} events ({parts})")
    print("")

    if not bad:
        print("  PASS: only imported events are readable")
        print("")
        print("SUMMARY: PASS")
        print("")
        return 0

    print("  FAIL: events that did not come from an import are stored readable.")
    print("  The public pages say these are encrypted.")
    print("")
    print("SUMMARY: FAIL")
    print("")
    return 1


if __name__ == "__main__":
    sys.exit(main())
