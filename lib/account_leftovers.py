"""
What deleted accounts and disconnected mailboxes left behind (q176, 21 Dec
2026). Read only: it finds and counts; it never changes anything. Used by
the daily check (checks/no_account_leftovers.py) and by the one-off cleanup
(~/audit/cleanup-leftovers.py, which does the removing itself).

Counts leave this module; ids and paths stay inside it (in "_items", for the
cleanup) and are never printed.

The kinds, from ~/audit/DELETION-FINDINGS.md:
  rows           rows whose account is gone, in every table with a userId
                 (or, with none, an ownerUserId) column, as the delete
                 route deletes them
  undo           undo-queue entries of accounts that are gone
  outbox         queued emails of accounts that are gone
  logos          uploaded-logo folders of accounts that are gone
  answers        saved chat answers of accounts that are gone
  finance_audit  old per-account finance audit files of accounts that are gone
  inbox_lists    inbox lists of mailboxes no longer connected

A file or folder counts only if its name is one of Accord's ids (a cuid or a
uuid); anything else is "unrecognised" and left alone.
"""
from __future__ import annotations

import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path

from lib import accord_counts as A

KINDS = ["rows", "undo", "outbox", "logos", "answers", "finance_audit", "inbox_lists"]
NAMES = {
    "rows": "Rows of deleted accounts",
    "undo": "Undo-queue entries of deleted accounts",
    "outbox": "Queued emails of deleted accounts",
    "logos": "Uploaded-logo folders of deleted accounts",
    "answers": "Saved chat answers of deleted accounts",
    "finance_audit": "Old finance audit files of deleted accounts",
    "inbox_lists": "Inbox lists of mailboxes no longer connected",
}
# Deleting an account has removed its files since 16 Dec 2026 (q109).
CUTOFF = datetime(2026, 12, 16, tzinfo=timezone.utc).timestamp()
ACCORD_ID = re.compile(r"^(c[a-z0-9]{20,32}|[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})$")


def data_root() -> Path:
    return Path(os.environ.get("BOSLY_DATA_DIR", "/mnt/bosly/bosly-data"))


def paths(root: Path | None = None) -> dict[str, Path]:
    root = root or data_root()
    return {
        "undo": root / ".data" / "governor" / "undo-queue.json",
        "outbox": root / ".data" / "governor" / "outbox-queue.json",
        "logos": root / "uploads",
        "answers": root / "copilot-knowledge" / "bosly-gov" / "answer-cache",
        "finance_audit": root / "data",
        "inbox_lists": root / ".data" / "inbox" / "cache",
    }


def row_columns(url: str | None = None) -> list[tuple[str, str, bool]]:
    """(table, the column the delete route deletes by, has createdAt)."""
    rows = A.query("""SELECT table_name, string_agg(column_name, ',') FROM information_schema.columns
                      WHERE table_schema = current_schema() AND table_name <> 'User'
                      GROUP BY table_name ORDER BY table_name;""", url)
    out = []
    for table, cols in rows:
        cols = set(cols.split(","))
        col = "userId" if "userId" in cols else "ownerUserId" if "ownerUserId" in cols else None
        if col and re.fullmatch(r"\w+", table):
            out.append((table, col, "createdAt" in cols))
    return out


def _entries(path: Path, of) -> list | None:
    try:
        d = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return []
    except Exception:
        return None
    return [e for e in of(d) if isinstance(e, dict)]


def find(url: str | None = None, root: Path | None = None) -> dict:
    users = {r[0] for r in A.query('SELECT id FROM "User";', url)}
    mailboxes = {r[0] for r in A.query('SELECT id FROM "ConnectedEmail";', url)}
    p = paths(root)
    found = {"kinds": {k: {"count": 0, "since": 0} for k in KINDS}, "rows": {}, "unrecognised": 0,
             "unreadable": [], "_items": {k: [] for k in KINDS}}

    def add(kind, item, when):
        found["kinds"][kind]["count"] += 1
        found["kinds"][kind]["since"] += 1 if when is not None and when >= CUTOFF else 0
        found["_items"][kind].append(item)

    cols = row_columns(url)
    if cols:
        since_sql = f'count(*) FILTER (WHERE "createdAt" >= to_timestamp({CUTOFF}))'
        parts = [f"""SELECT '{t}.{c}', count(*), {since_sql if has_c else "0"}
                     FROM "{t}" WHERE "{c}" IS NOT NULL AND "{c}" NOT IN (SELECT id FROM "User")""" for t, c, has_c in cols]
        for name, n, since in A.query(" UNION ALL ".join(parts) + ";", url):
            n, since = int(n), int(since)
            if n:
                found["rows"][name] = {"count": n, "since": since}
                found["kinds"]["rows"]["count"] += n
                found["kinds"]["rows"]["since"] += since
                found["_items"]["rows"].append(name)

    for kind, of in (("undo", lambda d: d.get("entries", []) if isinstance(d, dict) else []),
                     ("outbox", lambda d: d if isinstance(d, list) else [])):
        entries = _entries(p[kind], of)
        if entries is None:
            found["unreadable"].append(kind)
            continue
        for e in entries:
            uid = e.get("userId")
            if isinstance(uid, str) and uid and uid not in users:
                when = e.get("createdAt") if kind == "undo" else e.get("sendAt")
                add(kind, uid, when / 1000 if isinstance(when, (int, float)) else None)

    def scan(kind, name_to_id, gone):
        try:
            items = list(p[kind].iterdir())
        except FileNotFoundError:
            return
        except OSError:
            found["unreadable"].append(kind)
            return
        for f in items:
            oid = name_to_id(f.name)
            if oid is None:
                continue
            if not ACCORD_ID.match(oid):
                found["unrecognised"] += 1
                continue
            if gone(oid):
                try:
                    when = f.stat().st_mtime
                except OSError:
                    when = None
                add(kind, str(f), when)

    scan("logos", lambda n: n, lambda i: i not in users)
    scan("answers", lambda n: n[:-5] if n.endswith(".json") else None, lambda i: i not in users)
    scan("finance_audit", lambda n: n[len("finance-audit."):-len(".jsonl")]
         if n.startswith("finance-audit.") and n.endswith(".jsonl") and n != "finance-audit.jsonl" else None,
         lambda i: i not in users)
    scan("inbox_lists", lambda n: n[:-5] if n.endswith(".json") else None, lambda i: i not in mailboxes)
    return found


def total(found: dict) -> int:
    return sum(v["count"] for v in found["kinds"].values())


def lines(found: dict) -> list[str]:
    """Counts only: per kind, and how many are from 16 Dec on."""
    out = []
    for k in KINDS:
        v = found["kinds"][k]
        out.append(f"{NAMES[k]}: {v['count']}" + (f" ({v['since']} from 16 Dec on)" if v["count"] else ""))
        if k == "rows":
            for name, r in sorted(found["rows"].items()):
                out.append(f"    {name}: {r['count']}")
    if found["unrecognised"]:
        out.append(f"Files with a name that is not an Accord id, left alone: {found['unrecognised']}")
    for k in found["unreadable"]:
        out.append(f"Could not read: {NAMES[k].lower()}")
    return out
