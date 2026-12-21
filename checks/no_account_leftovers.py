#!/usr/bin/env python3
"""
Check: nothing of a deleted account, or a disconnected mailbox, is left
(q176, gov.no_account_leftovers).

21 Dec 2026 (~/audit/DELETION-FINDINGS.md): after deletions the server still
had 2 ChatMemory and 8 UsageEvent rows, 3 undo-queue entries, 2 logo folders,
3 saved chat answers and 10 inbox lists of deleted accounts or disconnected
mailboxes. Accord now removes all of them (q171 to q175); this check says,
every day, if anything is left anyway.

Read only, counts only: no id, email or path is printed. The finder is
lib/account_leftovers.py; the one-off cleanup (cleanup-leftovers.py) uses it.

  1. Self-test, on a throwaway copy of Accord's database (checks/_accord_db.py)
     and a temporary folder: one leftover of every kind is planted beside
     things that belong to live accounts, and each is found once, the live
     ones never, a name that is not an Accord id is left alone, and the
     counts name nothing. With the leftovers gone, it finds nothing.
  2. The real thing: Accord's database (read-only session) and its data
     folder. Every kind must be 0. A database that cannot be read fails:
     the check cannot be evaluated.
Exit 0 if all hold, 1 otherwise.
"""
import json
import os
import sys
import tempfile
import time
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


LIVE, GONE = "clive0000000000000000001", "cgone0000000000000000001"
BOX_LIVE, BOX_GONE = "cboxlive00000000000000001", "cboxgone00000000000000001"


def plant(root: Path, db):
    db.run(f"""
INSERT INTO "User" (id, email, "updatedAt") VALUES ('{LIVE}', 'live@made.up', now());
INSERT INTO "ConnectedEmail" (id, "userId", "emailAddress", "imapHost", "imapPort", "smtpHost", "smtpPort", username, password, "updatedAt")
  VALUES ('{BOX_LIVE}', '{LIVE}', 'live@made.up', 'h', 993, 'h', 465, 'u', 'p', now());
INSERT INTO "Gift" (id, "userId", direction, amount, date) VALUES ('g1', '{LIVE}', 'given', 1, now()), ('g2', '{GONE}', 'given', 1, now());
""")
    from lib import account_leftovers as L
    p = L.paths(root)
    for k in ("undo", "outbox"):
        p[k].parent.mkdir(parents=True, exist_ok=True)
    now = time.time() * 1000
    p["undo"].write_text(json.dumps({"entries": [{"userId": GONE, "createdAt": now, "payload": {"name": "Pat Example"}}, {"userId": LIVE, "createdAt": now}]}))
    p["outbox"].write_text(json.dumps([{"userId": GONE, "sendAt": now, "to": "someone@made.up"}, {"userId": LIVE, "sendAt": now}]))
    for uid in (LIVE, GONE):
        (p["logos"] / uid).mkdir(parents=True, exist_ok=True)
        (p["logos"] / uid / "logo-1.png").write_bytes(b"x")
    (p["logos"] / "not-an-accord-id").mkdir()
    p["answers"].mkdir(parents=True)
    p["finance_audit"].mkdir(parents=True)
    p["inbox_lists"].mkdir(parents=True)
    for uid in (LIVE, GONE):
        (p["answers"] / f"{uid}.json").write_text("{}")
        (p["finance_audit"] / f"finance-audit.{uid}.jsonl").write_text("{}\n")
    (p["finance_audit"] / "finance-audit.jsonl").write_text("{}\n")
    for box in (BOX_LIVE, BOX_GONE):
        (p["inbox_lists"] / f"{box}.json").write_text("x")
    return p


def selftest():
    from _accord_db import ThrowawayAccord
    from lib import account_leftovers as L
    with tempfile.TemporaryDirectory() as t, ThrowawayAccord() as db:
        root = Path(t)
        p = plant(root, db)
        f = L.find(url=db.url, root=root)
        counts = {k: v["count"] for k, v in f["kinds"].items()}
        check("1. one of every kind is found, and only the deleted account's or mailbox's",
              counts == {k: 1 for k in L.KINDS} and list(f["rows"]) == ["Gift.userId"], counts)
        check("1. all are from 16 Dec on (just made)", all(v["since"] == 1 for v in f["kinds"].values()), f["kinds"])
        check("1. a name that is not an Accord id is left alone", f["unrecognised"] == 1, f["unrecognised"])
        text = "\n".join(L.lines(f))
        leaked = [x for x in (GONE, LIVE, BOX_GONE, "made.up", "Pat Example", str(root)) if x in text]
        check("1. the counts name nothing", not leaked and L.total(f) == 7, leaked)
        # The leftovers gone: nothing found.
        db.run(f"""DELETE FROM "Gift" WHERE "userId" = '{GONE}';""")
        p["undo"].write_text(json.dumps({"entries": [{"userId": LIVE}]}))
        p["outbox"].write_text(json.dumps([{"userId": LIVE}]))
        for x in (p["logos"] / GONE / "logo-1.png", p["answers"] / f"{GONE}.json",
                  p["finance_audit"] / f"finance-audit.{GONE}.jsonl", p["inbox_lists"] / f"{BOX_GONE}.json"):
            x.unlink()
        (p["logos"] / GONE).rmdir()
        f2 = L.find(url=db.url, root=root)
        check("1. with them gone, nothing is found", L.total(f2) == 0 and not f2["unreadable"], L.lines(f2))


def live():
    from lib import account_leftovers as L
    from lib import accord_counts as A
    try:
        f = L.find()
    except A.CannotRead as e:
        check(f"2. cannot evaluate: Accord's database cannot be read: {e}", False)
        return
    for line in L.lines(f):
        print("    " + line)
    check("2. nothing of a deleted account or a disconnected mailbox is left", L.total(f) == 0 and not f["unreadable"])


def main():
    print("Invariant: nothing of a deleted account is left")
    try:
        selftest()
    except RuntimeError as e:
        check(f"1. cannot evaluate the self-test: {e}", False)
    live()
    print(f"SUMMARY: {failed} FAILED" if failed else "SUMMARY: PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
