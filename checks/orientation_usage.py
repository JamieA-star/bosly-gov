#!/usr/bin/env python3
"""
Check: USAGE in the orientation report counts right for the last 7 days,
leaves out the founder and the test accounts, and opens nothing (q170,
gov.orientation_usage).

Runs on a throwaway copy of Accord's database made from Accord's own schema
(checks/_accord_db.py), with made-up activity. Never the real database.
Assertions, each worked out by hand:
  1. Active users: anyone who signed in or made an invoice, a transaction,
     an appointment or a chat question in the 7 days; older activity and
     the left-out accounts are not counted.
  2. Invoices made in the 7 days.
  3. Receipts added: each receipt on a transaction made in the 7 days; an
     empty or missing list is none.
  4. Appointments added in Bosly: a repeating series counts once; iCloud,
     imported and deleted events are not counted.
  5. Chat questions, and how many Bosly could not answer; a question
     stopped by the usage limit is said apart; feedback is not a question.
  6. The report prints them under USAGE, after CUSTOMERS and before NEEDS YOU.
  7. Nothing about a person: the made-up titles, descriptions and receipt
     file names are not printed, and the encrypted column is never read
     (the SQL does not name it).
Needs PostgreSQL's server programs and Accord's packages (ACCORD_ROOT).
Exit 0 if all hold, 1 otherwise.
"""
import json
import os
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


NOW = time.time()
DAY = 86400
PRIVATE = ["Dentist for Sam", "Lunch with Alex", "receipt-tesco.jpg", "receipt-b.png", "Mrs Example's boiler"]


def at(days):
    return f"to_timestamp({NOW - days * DAY})"


SEED = f"""
INSERT INTO "User" (id, email, "updatedAt", "isFounder") VALUES
  ('u_a', 'a@made.up', now(), false), ('u_b', 'b@made.up', now(), false), ('u_c', 'c@made.up', now(), false),
  ('u_fd', 'fd@made.up', now(), true), ('u_x', 'x@made.up', now(), false);
INSERT INTO "UserSession" (id, "userId", "createdAt", "expiresAt") VALUES
  ('s1', 'u_a', {at(2)}, now() + interval '20 days'), ('s2', 'u_c', {at(10)}, now() + interval '20 days'),
  ('s3', 'u_fd', {at(1)}, now() + interval '20 days');
INSERT INTO "Invoice" (id, "userId", "invoiceNumber", "dueDate", "updatedAt", "createdAt") VALUES
  ('i1', 'u_a', 'A1', now(), now(), {at(1)}), ('i2', 'u_a', 'A2', now(), now(), {at(3)}),
  ('i3', 'u_b', 'B1', now(), now(), {at(8)}), ('i4', 'u_x', 'X1', now(), now(), {at(1)});
INSERT INTO "FinanceTransaction" (id, "userId", book, date, description, type, "amountPence", category, "updatedAt", "createdAt", receipts) VALUES
  ('f1', 'u_b', 'business', '2026-12-20', 'Mrs Example''s boiler', 'expense', 100, 'x', now(), {at(2)}, '[{{"id":"r1","filename":"receipt-tesco.jpg"}},{{"id":"r2","filename":"receipt-b.png"}}]'),
  ('f2', 'u_a', 'business', '2026-12-20', 'd', 'expense', 100, 'x', now(), {at(1)}, '[]'),
  ('f3', 'u_a', 'business', '2026-12-20', 'd', 'expense', 100, 'x', now(), {at(1)}, NULL),
  ('f4', 'u_b', 'business', '2026-12-10', 'd', 'expense', 100, 'x', now(), {at(9)}, '[{{"id":"r3"}}]'),
  ('f5', 'u_fd', 'business', '2026-12-20', 'd', 'expense', 100, 'x', now(), {at(1)}, '[{{"id":"r4"}}]');
INSERT INTO "CalendarEvent" (id, "userId", title, "startTime", "endTime", source, "updatedAt", "createdAt", "isDeleted", "recurringGroupId") VALUES
  ('c1', 'u_a', 'Dentist for Sam', now(), now(), 'manual', now(), {at(1)}, false, NULL),
  ('c2', 'u_a', 'Lunch with Alex', now(), now(), 'manual', now(), {at(2)}, false, 'g1'),
  ('c3', 'u_a', 'Lunch with Alex', now(), now(), 'manual', now(), {at(2)}, false, 'g1'),
  ('c4', 'u_a', 'Lunch with Alex', now(), now(), 'manual', now(), {at(2)}, false, 'g1'),
  ('c5', 'u_b', 't', now(), now(), 'icloud', now(), {at(1)}, false, NULL),
  ('c6', 'u_b', 't', now(), now(), 'ics-import', now(), {at(1)}, false, NULL),
  ('c7', 'u_b', 't', now(), now(), 'manual', now(), {at(1)}, true, NULL),
  ('c8', 'u_x', 't', now(), now(), 'manual', now(), {at(1)}, false, NULL),
  ('c9', 'u_c', 't', now(), now(), 'manual', now(), {at(8)}, false, NULL);
INSERT INTO "ActivityLog" (id, "userId", action, details, "createdAt") VALUES
  ('l1', 'u_b', 'chat_interaction', '{{"outcome":"llm","answered":true,"source":"chat_message"}}', {at(1)}),
  ('l2', 'u_b', 'chat_interaction', '{{"outcome":"engine","answered":true,"source":"chat_message"}}', {at(2)}),
  ('l3', 'u_b', 'chat_interaction', '{{"outcome":"cache","answered":true,"source":"chat_message"}}', {at(3)}),
  ('l4', 'u_b', 'chat_interaction', '{{"outcome":"none","answered":false,"source":"chat_message"}}', {at(1)}),
  ('l5', 'u_a', 'chat_interaction', '{{"outcome":"capped","answered":false,"source":"chat_message"}}', {at(1)}),
  ('l6', 'u_a', 'chat_interaction', '{{"outcome":"llm","answered":true,"source":"chat_feedback"}}', {at(1)}),
  ('l7', 'u_fd', 'chat_interaction', '{{"outcome":"none","answered":false,"source":"chat_message"}}', {at(1)}),
  ('l8', 'u_fd', 'chat_interaction', '{{"outcome":"llm","answered":true,"source":"chat_message"}}', {at(1)}),
  ('l9', 'u_c', 'chat_interaction', '{{"outcome":"llm","answered":true,"source":"chat_message"}}', {at(9)}),
  ('l10', 'u_a', 'something_else', '{{"source":"chat_message"}}', {at(1)});
"""
WANT = {"active": 2, "invoices": 2, "receipts": 2, "appointments": 2, "chat": 5, "not_answered": 1, "capped": 1}


def main():
    from _accord_db import ThrowawayAccord
    from lib import accord_counts as A

    with tempfile.TemporaryDirectory() as t, ThrowawayAccord() as db:
        t = Path(t)
        db.run(SEED)
        lst = t / "test-accounts.txt"
        lst.write_text("x@made.up\n")
        hashes, _ = A.test_hashes(lst)
        u = A.usage(url=db.url, hashes=hashes)
        for n, (k, what) in enumerate([("active", "active users (a and b)"), ("invoices", "invoices made"),
                                       ("receipts", "receipts added"), ("appointments", "appointments added in Bosly")], 1):
            check(f"{n}. {what}: {WANT[k]}", u[k] == WANT[k], u[k])
        check("5. chat questions 5, could not answer 1, usage limit 1",
              (u["chat"], u["not_answered"], u["capped"]) == (5, 1, 1), u)

        os.environ.update({"BOSLY_DATA_DIR": str(t), "DATABASE_URL": db.url, "BOSLY_TEST_ACCOUNTS": str(lst),
                           "ACCORD_ROOT": str(t / "no-accord")})
        import importlib
        import lib.orientation as O
        importlib.reload(A)
        importlib.reload(O)
        text = O.report("  SUMMARY: 0 passed, 0 failed\n", 1, now=datetime.now(timezone.utc))
        us = text.split("\nUSAGE\n")[1].split("NEEDS YOU")[0] if "\nUSAGE\n" in text else ""
        check("6. under USAGE, after CUSTOMERS and before NEEDS YOU",
              text.index("CUSTOMERS") < text.index("\nUSAGE\n") < text.index("NEEDS YOU")
              and "Chat questions Bosly could not answer: 1 (and 1 stopped by the usage limit)" in us
              and "Appointments added: 2" in us, us)
        leaked = [p for p in PRIVATE if p in text]
        check("7. no title, description or receipt name is printed", not leaked, leaked)
        src = (ROOT / "lib" / "accord_counts.py").read_text(encoding="utf-8")
        check("7. the encrypted column is never named in the SQL", "encryptedData" not in src)

    print(f"SUMMARY: {failed} FAILED" if failed else "SUMMARY: PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except RuntimeError as e:
        print(f"  FAIL: cannot evaluate: {e}")
        print("SUMMARY: 1 FAILED")
        sys.exit(1)
