#!/usr/bin/env python3
"""
Check: the orientation report is in Jamie's order, says only what needs
him, and carries nothing about a person (q168, gov.orientation_order).

Runs lib/orientation.py on made-up files in a temporary folder: no real
data is read, nothing is written outside the folder.
Assertions:
  1. The order: CUSTOMERS, USAGE, NEEDS YOU, NEXT, MARKETING, then the one checks
     line, RECENT COMMITS, LOCATIONS. Accord's database is never read here:
     CUSTOMERS says it cannot be read (orientation_customers.py checks it
     on a throwaway copy).
  2. NEEDS YOU lists failed and not-run checks with their severity, and
     never a passing one.
  3. The one-line summary counts passed, failed and not run, and the time.
  4. The parser reads the runner's own lines: runners/run_checks.py still
     prints them in the shape lib/orientation.py reads.
  5. A runner that did not finish is said, not taken as all clear.
  6. New enquiries: "new" ones less the handled ones.
  7. Emails not sent: Accord's rule (failedAt, stale, or 3 tries), and
     the user ids left out are not counted.
  8. Waiting Well only when something is wrong; a stale status is said.
  9. Nothing wrong: "Nothing needs you."
 10. Nothing about a person: the made-up outbox's addresses, subjects and
     error text, and the enquiries' names and messages, are not printed.
 11. bin/bosly runs lib.orientation and has a shebang.
Exit 0 if all hold, 1 otherwise.
"""
import json
import os
import re
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
failed = 0


def check(name, ok, detail=None):
    global failed
    print(("  PASS: " if ok else "  FAIL: ") + name + ("" if ok or detail is None else f" ({detail})"))
    if not ok:
        failed += 1


RUNNER = """
============================================================
  BOSLY GOV CHECK RUN — tier: fast
  4 check(s)
============================================================
  [PASS] gov.stub_detection (120ms)
  [FAIL] keep.invariants (133000ms)
  [NOT RUN] gov.naming_honesty (0ms)
  [PASS] gov.secrets_audit (900ms)

  THE AI, LAST 24 HOURS: 1 line(s)
    and 12 from Gov's own tests

============================================================
  SUMMARY: 2 passed, 2 failed
============================================================
"""
ALL_PASS = RUNNER.replace("[FAIL] keep.invariants", "[PASS] keep.invariants").replace(
    "[NOT RUN] gov.naming_honesty", "[PASS] gov.naming_honesty").replace("2 passed, 2 failed", "4 passed, 0 failed")
SECRETS = ["someone@example.com", "Invoice for Mrs Example", "550 mailbox unavailable", "Pat Example", "please call me back about"]


def main():
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        gov = t / ".data" / "governor"
        gov.mkdir(parents=True)
        os.environ.update({"BOSLY_DATA_DIR": str(t), "DATABASE_URL": "", "ACCORD_ROOT": str(t / "no-accord"),
                           "BOSLY_TEST_ACCOUNTS": str(t / "no-list.txt")})
        sys.path.insert(0, str(ROOT))
        import lib.orientation as O

        now = datetime.now(timezone.utc)
        (gov / "consultancy-enquiries.jsonl").write_text("\n".join(json.dumps(r) for r in [
            {"ts": "a", "status": "new", "name": "Pat Example", "message": "please call me back about"},
            {"ts": "b", "status": "new"}, {"ts": "c", "status": "new"}, {"ts": "d", "status": "replied"}]) + "\n")
        (gov / "consultancy-enquiries-handled.jsonl").write_text(json.dumps({"enquiry_ts": "b"}) + "\n")
        (gov / "outbox-queue.json").write_text(json.dumps([
            {"id": 1, "userId": "u1", "to": "someone@example.com", "subject": "Invoice for Mrs Example", "failedAt": 1, "lastError": "550 mailbox unavailable"},
            {"id": 2, "userId": "u2", "stale": True},
            {"id": 3, "userId": "u3", "attempts": 3},
            {"id": 4, "userId": "u1", "attempts": 1, "sendAt": 5},
            {"id": 5, "userId": "founder", "failedAt": 2},
        ]))
        (gov / "waiting-well-status.json").write_text(json.dumps({"checkedAt": now.isoformat(), "ok": True, "stale": [], "broken": []}))

        text = O.report(RUNNER, 128.4, now=now)
        heads = [l for l in text.splitlines() if re.fullmatch(r"[A-Z][A-Z ]+", l)]
        want = ["CUSTOMERS", "USAGE", "NEEDS YOU", "NEXT", "MARKETING", "RECENT COMMITS", "LOCATIONS"]
        check("1. Accord's database is not read here: CUSTOMERS says so",
              "Accord's database cannot be read: no DATABASE_URL" in text.split("CUSTOMERS")[1].split("NEEDS YOU")[0])
        check("1. the order: CUSTOMERS, USAGE, NEEDS YOU, NEXT, MARKETING, checks line, RECENT COMMITS, LOCATIONS",
              [h for h in heads if h in want] == want and text.index("MARKETING") < text.index("Checks: ") < text.index("RECENT COMMITS"), heads)
        nyou = text.split("NEEDS YOU")[1].split("NEXT")[0]
        check("2. failed and not-run checks are in NEEDS YOU with their severity",
              "FAIL keep.invariants (high)" in nyou and "NOT RUN gov.naming_honesty (medium)" in nyou, nyou)
        check("2. a passing check is not", "stub_detection" not in nyou and "secrets_audit" not in nyou)
        check("3. one line: passed, failed, not run, time", "Checks: 2 passed, 1 failed, 1 not run (fast tier, 128s)" in text)
        check("3. the old full list is gone", "[PASS]" not in text and "gov.stub_detection" not in text)

        src = (ROOT / "runners" / "run_checks.py").read_text(encoding="utf-8")
        check("4. the runner prints the lines the report reads",
              'print(f"  [{marker}] {r[\'check_id\']} ({r[\'duration_ms\']}ms)")' in src
              and 'print(f"  SUMMARY: {passed} passed, {failed} failed")' in src
              and 'print(f"  THE AI, LAST 24 HOURS: {len(ai[\'lines\'])} line(s)")' in src
              and '{"pass": "PASS", "refused": "NOT RUN"}' in src)
        p = O.parse_checks(RUNNER)
        check("4. parsed: 4 checks, the summary, no AI lines but Gov's own tests",
              len(p["checks"]) == 4 and p["summary"] == (2, 2) and p["ai"] == 0, p)
        p2 = O.parse_checks(RUNNER.replace("1 line(s)\n", "2 line(s)\n    2026-12-21T09:00Z write refused: /x\n"))
        check("4. an AI line is counted and said", p2["ai"] == 1 and "Gov's AI tried 1 thing(s)" in "\n".join(O.needs_you(p2, {}, 0, 0, [])))

        cut = RUNNER.split("THE AI")[0]
        text2 = O.report(cut, 600, now=now)
        check("5. a runner that did not finish is said", "The checks did not finish" in text2 and "Checks: did not finish" in text2)

        check("6. new enquiries: 3 new, 1 handled -> 2", O.new_enquiries() == 2 and "2 new consultancy enquiry(ies)" in nyou)
        check("7. emails not sent: failedAt, stale, 3 tries -> 4", O.emails_not_sent() == 4 and "4 email(s) Bosly gave up sending" in nyou)
        check("7. the ids left out are not counted", O.emails_not_sent(leave_out={"founder"}) == 3)
        check("7. a broken outbox file is said", (lambda: ((gov / "x.json").write_text("{"), O.emails_not_sent(gov / "x.json"))[1])() is None)

        check("8. Waiting Well all right: not in NEEDS YOU", "Waiting Well" not in nyou)
        (gov / "waiting-well-status.json").write_text(json.dumps({"checkedAt": now.isoformat(), "stale": [{"source": "s"}], "broken": [{"source": "b", "url": "u"}, {"source": "c", "url": "v"}]}))
        ww = O.waiting_well(now=now)
        check("8. Waiting Well wrong: counts only", ww == ["Waiting Well: 1 claim(s) to re-verify, 2 broken source(s) (python3 checks/waiting_well.py)"], ww)
        (gov / "waiting-well-status.json").write_text(json.dumps({"checkedAt": (now - timedelta(days=5)).isoformat(), "ok": True}))
        check("8. Waiting Well not run for days: said", any("has not run since" in l for l in O.waiting_well(now=now)))

        (gov / "consultancy-enquiries.jsonl").unlink()
        (gov / "outbox-queue.json").unlink()
        (gov / "waiting-well-status.json").write_text(json.dumps({"checkedAt": now.isoformat(), "ok": True}))
        text3 = O.report(ALL_PASS, 100, now=now)
        check("9. nothing wrong: Nothing needs you.", "Nothing needs you." in text3.split("NEEDS YOU")[1].split("NEXT")[0])

        leaked = [s for s in SECRETS if s in text or s in text2]
        check("10. nothing about a person is printed", not leaked, leaked)

    bosly = (ROOT / "bin" / "bosly").read_text(encoding="utf-8")
    check("11. bin/bosly runs lib.orientation, with a shebang", bosly.startswith("#!") and "python3 -m lib.orientation" in bosly)

    print(f"SUMMARY: {failed} FAILED" if failed else "SUMMARY: PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
