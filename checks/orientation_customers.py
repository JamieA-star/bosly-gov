#!/usr/bin/env python3
"""
Check: CUSTOMERS in the orientation report counts right, leaves out the
founder and the test accounts, and says nothing about a person (q169,
gov.orientation_customers).

Runs on a throwaway copy of Accord's database made from Accord's own
schema (checks/_accord_db.py): made-up accounts, never the real ones.
Assertions:
  1. Accord's billing rule and the report's copy of it agree on every case
     (founder, refund, grace, failed, each status, trial days, no date).
  2. The numbers, worked out by hand for 17 made-up accounts: sign-ups (all,
     7 days), in trial with days left, subscribed in trial, paying and the
     money, grace, paused, cancelled, trial ended, trial to paid.
  3. The founder and the listed test accounts are left out, whatever the
     case and spaces in the list; blank and # lines are skipped.
  4. Their emails Bosly gave up sending are left out of NEEDS YOU too.
  5. No test-accounts list: only the founder is left out, and it says so.
  6. Nothing about a person: no email, account id or test-list line is
     printed.
  7. Read only: a write through the report's reader is refused.
  8. A database that cannot be reached is said, without its password.
Needs PostgreSQL's server programs and Accord's packages (ACCORD_ROOT).
Exit 0 if all hold, 1 otherwise.
"""
import json
import os
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "checks"))
failed = 0


def check(name, ok, detail=None):
    global failed
    print(("  PASS: " if ok else "  FAIL: ") + name + ("" if ok or detail is None else f" ({detail})"))
    if not ok:
        failed += 1


DAY = 86400
NOW = time.time()

# id, email, days ago, status, failed days ago, locked days ago, founder
ACCOUNTS = [
    ("acc_t6", "t6@made.up", 1.5, None, None, None, False),
    ("acc_t1", "t1@made.up", 6.5, None, None, None, False),
    ("acc_t1b", "t1b@made.up", 6.2, "INCOMPLETE", None, None, False),
    ("acc_sub", "sub@made.up", 2, "trialing", None, None, False),
    ("acc_p1", "p1@made.up", 30, "active", None, None, False),
    ("acc_p2", "p2@made.up", 31, "active", None, None, False),
    ("acc_p3", "p3@made.up", 32, "active", None, None, False),
    ("acc_up", "up@made.up", 33, "ACTIVE", None, None, False),
    ("acc_gr", "gr@made.up", 40, "past_due", 2, None, False),
    ("acc_pf", "pf@made.up", 41, "past_due", 10, None, False),
    ("acc_rf", "rf@made.up", 20, "active", None, 1, False),
    ("acc_cn", "cn@made.up", 50, "canceled", None, None, False),
    ("acc_en", "en@made.up", 10, None, None, None, False),
    ("acc_new", "new@made.up", 0.1, None, None, None, False),
    ("acc_fd", "founder@made.up", 100, "active", None, None, True),
    ("acc_x1", "Tester@Made.UP", 30, "active", None, None, False),
    ("acc_x2", "qa@made.up", 3, None, None, None, False),
]
TEST_LIST = "# my test accounts\n\n  tester@made.up  \nQA@made.up\n"

WANT = [
    "Sign-ups: 14 in all, 5 in the last 7 days",
    "In trial: 4 (1 with 7 days left, 1 with 6 days left, 2 with 1 day left)",
    "Subscribed in their trial, first £25 at its end: 1",
    "Paying: 4, about £100 a month (4 × £25, before Stripe's fees)",
    "Card failed, in the 7 days' grace: 1",
    "Paused (payment failed, refund or dispute): 2",
    "Cancelled: 1",
    "Trial ended without subscribing: 1",
    "Trial to paid: 5 of 9 accounts past their trial are paying now (56%)",
    "Left out: 3 (the founder and test accounts)",
]


def ts(days):
    return "NULL" if days is None else f"to_timestamp({NOW - days * DAY})"


def seed(db):
    rows = []
    for i, e, ago, st, fa, lo, fd in ACCOUNTS:
        status = "DEFAULT" if st is None else f"'{st}'"
        rows.append(f"""INSERT INTO "User" (id, email, "updatedAt", "createdAt", "subscriptionStatus", "paymentFailedAt", "billingLockedAt", "isFounder")
                        VALUES ('{i}', '{e}', now(), {ts(ago)}, {status}, {ts(fa)}, {ts(lo)}, {str(fd).lower()});""")
    db.run("\n".join(rows))


def billing_grid(A):
    """Every case through Accord's accessFrom (tsx) and the report's copy."""
    cases = []
    for founder in (False, True):
        for created in (None, 0.5, 3, 6.5, 6.9, 7.5, 30):
            for status in (None, "", "INCOMPLETE", "active", "trialing", "past_due", "unpaid", "canceled", "ACTIVE"):
                for failed in (None, 2, 6.5, 7.5, 10):
                    for locked in (None, 1):
                        cases.append([founder, created, status, failed, locked])
    accord = Path(os.environ.get("ACCORD_ROOT", "/home/bosly_accord/bosly-1.0"))
    # The script lives in a temporary folder, never in Accord's own folder;
    # access.ts has no imports, so it loads from its full path.
    js = """
import { accessFrom } from "ACCESS_TS";
import * as fs from "fs";
const { now, cases } = JSON.parse(fs.readFileSync(0, "utf8"));
const d = (x: number | null) => (x === null ? null : new Date(now - x * 86400000));
console.log(JSON.stringify(cases.map(([f, c, s, fa, lo]: any[]) => {
  const a = accessFrom({ isFounder: f, createdAt: d(c), subscriptionStatus: s, paymentFailedAt: d(fa), billingLockedAt: d(lo) }, now);
  return [a.reason, a.trialDaysLeft];
})));
"""
    with tempfile.TemporaryDirectory(prefix="gov-billing-") as d:
        script = Path(d) / "billing.ts"
        script.write_text(js.replace("ACCESS_TS", str(accord / "lib" / "billing" / "access.ts")))
        r = subprocess.run([str(accord / "node_modules" / ".bin" / "tsx"), str(script)], cwd=d,
                           input=json.dumps({"now": NOW * 1000, "cases": cases}), capture_output=True, text=True, timeout=120)
    if r.returncode != 0:
        return None, len(cases), r.stderr.strip()[-300:]
    theirs = json.loads(r.stdout)
    ours = []
    for founder, created, status, fa, lo in cases:
        reason, days = A.access_reason(founder, None if created is None else NOW - created * DAY, status,
                                       None if fa is None else NOW - fa * DAY, None if lo is None else NOW - lo * DAY, NOW)
        ours.append([reason, days])
    diff = [(c, t, o) for c, t, o in zip(cases, theirs, ours) if t != o]
    return diff, len(cases), None


def main():
    from _accord_db import ThrowawayAccord
    from lib import accord_counts as A

    diff, n, err = billing_grid(A)
    check(f"1. Accord's billing rule and the report's copy agree ({n} cases)", diff == [], err or (diff or [])[:3])

    with tempfile.TemporaryDirectory() as t, ThrowawayAccord() as db:
        t = Path(t)
        seed(db)
        lst = t / "test-accounts.txt"
        lst.write_text(TEST_LIST)
        hashes, have = A.test_hashes(lst)
        c = A.customers(NOW, url=db.url, hashes=hashes)
        lines = A.customers_lines(c, have)
        check("2. the numbers, worked out by hand", lines == WANT, [l for l in lines if l not in WANT])
        check("3. the founder and both listed test accounts are left out", c["left_out"] == 3 and have, c["left_out"])
        ids = A.left_out_ids(url=db.url, hashes=hashes)
        check("3. their ids: the founder's and the test accounts'", ids == {"acc_fd", "acc_x1", "acc_x2"}, ids)

        # The whole report, on made-up files and this database.
        gov = t / ".data" / "governor"
        gov.mkdir(parents=True)
        (gov / "outbox-queue.json").write_text(json.dumps([
            {"userId": "acc_p1", "failedAt": 1}, {"userId": "acc_fd", "failedAt": 1}, {"userId": "acc_x1", "stale": True}]))
        os.environ.update({"BOSLY_DATA_DIR": str(t), "DATABASE_URL": db.url, "BOSLY_TEST_ACCOUNTS": str(lst),
                           "ACCORD_ROOT": str(t / "no-accord")})
        import importlib
        import lib.orientation as O
        importlib.reload(A)
        importlib.reload(O)
        text = O.report("  SUMMARY: 0 passed, 0 failed\n", 1, now=datetime.now(timezone.utc))
        cust = text.split("CUSTOMERS")[1].split("NEEDS YOU")[0]
        check("2. the report prints them under CUSTOMERS, first", text.index("CUSTOMERS") < text.index("NEEDS YOU")
              and all(w in cust for w in WANT), cust)
        check("4. NEEDS YOU: 1 email not sent (the founder's and the test account's left out)",
              "1 email(s) Bosly gave up sending" in text)

        leaked = [x for x in [a[1] for a in ACCOUNTS] + [a[1].lower() for a in ACCOUNTS] + [a[0] for a in ACCOUNTS] + ["QA@made.up", "my test accounts"] if x in text]
        check("6. no email, account id or test-list line is printed", not leaked, leaked)

        h2, have2 = A.test_hashes(t / "missing.txt")
        c2 = A.customers(NOW, url=db.url, hashes=h2)
        l2 = A.customers_lines(c2, have2)
        check("5. no list: only the founder left out, and it says so",
              c2["left_out"] == 1 and not have2 and any("No test-accounts list yet" in l for l in l2), l2[-1])

        try:
            A.query('INSERT INTO "AnalyticsEvent" (id, event) VALUES (\'x\', \'y\');', db.url)
            wrote = True
        except A.CannotRead as e:
            wrote = "read-only" not in str(e)
        check("7. read only: a write is refused", not wrote)

    try:
        A.query("SELECT 1;", "postgresql://someone:s3cret-pw-9@/postgres?host=/nonexistent-gov-socket")
        said = None
    except A.CannotRead as e:
        said = str(e)
    check("8. an unreachable database is said, without its password", said is not None and "s3cret-pw-9" not in said, said)

    print(f"SUMMARY: {failed} FAILED" if failed else "SUMMARY: PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except RuntimeError as e:
        print(f"  FAIL: cannot evaluate: {e}")
        print("SUMMARY: 1 FAILED")
        sys.exit(1)
