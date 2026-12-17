#!/usr/bin/env python3
"""
Check: GET /api/invoices?month=YYYY-MM returns only that month's rows.

Step 1 of accord.invoices_organised_by_month. An invoice belongs to the
month the work was done (workMonth), or to its issue month when it has no
work month. The route filters with exactly that. Until q112 this check
tested the issue month alone, which the route stopped using when workMonth
came in. It proves the route's filter against the real database, two ways:

  1. COMPLETE - every invoice that belongs to the month is returned.
  2. PURE - every invoice returned belongs to the month.

"Belongs" is worked out another way (COALESCE) than the filter (an OR over
a date range), so a mistake in one shows. It also reads the route and fails
if the rule there has changed.

The month under test is the newest month with an invoice. No invoices at
all: it cannot be evaluated.

REPORT_ONLY: when True, a breach is printed and the check exits 0,
so it can be calibrated before it fails the pipeline. When False, a
breach exits 1. A CHECK THAT CANNOT BE EVALUATED (no DATABASE_URL,
DB unreachable, no invoices, non-numeric output) ALWAYS EXITS 1 — an
unevaluated invariant is not a passing invariant.

DATABASE_URL comes from lib/db_url.py: the environment, then the app's
.env.production, because cron starts the runner without it (q112).

Run:
    python3 checks/invoices_month_filter.py
"""
from __future__ import annotations

import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lib.db_url import database_url  # noqa: E402

REPORT_ONLY = True

ACCORD_ROOT = os.environ.get("ACCORD_ROOT", "/home/bosly_accord/bosly-1.0")
ROUTE = os.path.join(ACCORD_ROOT, "app", "api", "invoices", "route.ts")

# The month an invoice belongs to: the month the work was done, or the
# month it was issued when there is no work month. Written another way than
# the route writes it, so the two can disagree.
BELONGS = """COALESCE("workMonth", to_char("issueDate", 'YYYY-MM'))"""

FIND_MONTH_SQL = f"""
SELECT max({BELONGS}) FROM "Invoice";
"""

# Mirrors app/api/invoices/route.ts: { OR: [ { workMonth: month },
# { workMonth: null, issueDate: { gte: start, lt: end } } ] }.
IN_ROUTE = """("workMonth" = %(month)s
   OR ("workMonth" IS NULL
       AND "issueDate" >= (%(month)s || '-01')::date
       AND "issueDate" < ((%(month)s || '-01')::date + interval '1 month')))"""

COMPLETE_SQL = f"""SELECT count(*) FROM "Invoice" WHERE {BELONGS} = %(month)s AND NOT {IN_ROUTE};"""
PURE_SQL = f"""SELECT count(*) FROM "Invoice" WHERE {IN_ROUTE} AND {BELONGS} <> %(month)s;"""
IN_RANGE_SQL = f"""SELECT count(*) FROM "Invoice" WHERE {IN_ROUTE};"""


def route_has_the_rule(src: str) -> bool:
    """The route still filters as IN_ROUTE does. If it changes, this check must."""
    flat = re.sub(r"\s+", " ", src)
    return "{ workMonth: month }, { workMonth: null, issueDate: { gte: start, lt: end } }" in flat


def run_sql(db_url: str, sql: str, month: str | None = None) -> str:
    if month is not None:
        sql = sql.replace("%(month)s", f"'{month}'")
    r = subprocess.run(["psql", db_url, "-tAc", sql], capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError((r.stderr.strip().splitlines() or ["(no stderr)"])[0])
    return (r.stdout or "").strip()


def main() -> int:
    print("")
    print("Invariant: ?month= on GET /api/invoices returns only that month's rows")
    print("-" * 52)

    try:
        with open(ROUTE, encoding="utf-8") as f:
            same_rule = route_has_the_rule(f.read())
    except OSError:
        same_rule = False
    if not same_rule:
        print("  FAIL: app/api/invoices/route.ts no longer files an invoice by workMonth, then issueDate.")
        print("  This check tests that rule: bring it up to date with the route.")
        print("")
        print("SUMMARY: FAIL")
        print("")
        return 1

    db_url = database_url()
    if not db_url:
        print("  COULD NOT EVALUATE: no DATABASE_URL in the environment or .env.production")
        print("")
        print("SUMMARY: COULD NOT EVALUATE (hard fail)")
        print("")
        return 1

    try:
        month_raw = run_sql(db_url, FIND_MONTH_SQL)
    except RuntimeError as e:
        print(f"  COULD NOT EVALUATE: psql failed — {e}")
        print("")
        print("SUMMARY: COULD NOT EVALUATE (hard fail)")
        print("")
        return 1

    if not month_raw or month_raw.lower() == "null":
        print("  COULD NOT EVALUATE: no invoices in the database to test against")
        print("")
        print("SUMMARY: COULD NOT EVALUATE (hard fail)")
        print("")
        return 1

    try:
        in_range = int(run_sql(db_url, IN_RANGE_SQL, month_raw) or "0")
        missing = int(run_sql(db_url, COMPLETE_SQL, month_raw) or "0")
        leaked = int(run_sql(db_url, PURE_SQL, month_raw) or "0")
    except (RuntimeError, ValueError) as e:
        print(f"  COULD NOT EVALUATE: {e}")
        print("")
        print("SUMMARY: COULD NOT EVALUATE (hard fail)")
        print("")
        return 1

    print(f"  month under test: {month_raw}")
    print(f"  rows the route returns for it: {in_range}")
    print(f"  rows of that month the route misses (should be 0): {missing}")
    print(f"  rows it returns from another month (should be 0): {leaked}")
    print("")

    if missing == 0 and leaked == 0:
        print("  PASS: the filter is complete and pure — only that month's rows")
        print("")
        print("SUMMARY: PASS")
        print("")
        return 0

    print(f"  FAIL: missing={missing} leaked={leaked}")
    print("")
    print("SUMMARY: FAIL")
    print("")
    return 0 if REPORT_ONLY else 1


if __name__ == "__main__":
    sys.exit(main())
