#!/usr/bin/env python3
"""Each question Bosly could not answer by itself is deleted after 30 days
(q242, Jamie, 31 Dec 2026). The FAQ and the privacy page say so.

They show Jamie what to build next: the pile (things.db, kind "unanswered"),
and the two jsonl files used when Gov is down or by the weekly digest. Nothing
in them says whose question it was, so deleting an account cannot take them.

Run by backup_full.sh every night, after the backup is safely away. Prints
counts only, never a question. When it finishes it records that, and
runners/watch_jobs.py emails Jamie if it stops.

    python3 scripts/forget_questions.py            delete
    python3 scripts/forget_questions.py --count    look only
"""
import json
import os
import sqlite3
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

KEEP_DAYS = 30
ROOT = Path(__file__).resolve().parent.parent
DATA = Path("/mnt/bosly/bosly-data")
THINGS = DATA / "copilot-knowledge/bosly-gov/things.db"
FILES = [ROOT / "data/unknown-intents.jsonl", DATA / ".data/governor/unknown-intents.jsonl"]
DONE = DATA / ".data/cron/forget-questions.json"


def when(text) -> datetime | None:
    try:
        at = datetime.fromisoformat(str(text).replace("Z", "+00:00"))
        return at if at.tzinfo else at.replace(tzinfo=timezone.utc)
    except ValueError:
        return None


def pile(cutoff: datetime, delete: bool) -> tuple:
    """(old, kept). Only kind "unanswered": nothing else in the pile is touched."""
    if not THINGS.exists():
        return 0, 0
    db = sqlite3.connect(f"file:{THINGS}?mode={'rw' if delete else 'ro'}", uri=True, timeout=30)
    try:
        rows = db.execute("SELECT id, created_at FROM things WHERE kind = 'unanswered'").fetchall()
        # No date that can be read: it cannot be shown to be new enough to keep.
        old = [i for i, made in rows if (when(made) or datetime.min.replace(tzinfo=timezone.utc)) < cutoff]
        if delete and old:
            db.execute("PRAGMA secure_delete = ON")  # the words are overwritten, not only unlisted
            with db:
                db.executemany("DELETE FROM things WHERE id = ? AND kind = 'unanswered'", [(i,) for i in old])
        return len(old), len(rows) - len(old)
    finally:
        db.close()


def lines(path: Path, cutoff: datetime, delete: bool) -> tuple:
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except FileNotFoundError:
        return 0, 0
    every = [l for l in text.split("\n") if l.strip()]
    keep = []
    for l in every:
        try:
            at = when(json.loads(l).get("ts"))
        except (ValueError, AttributeError):
            at = None
        if at and at >= cutoff:
            keep.append(l)
    if delete and len(keep) < len(every):
        tmp = path.with_name(path.name + ".tmp")
        tmp.write_text("".join(l + "\n" for l in keep), encoding="utf-8")
        os.chmod(tmp, path.stat().st_mode & 0o777)
        os.replace(tmp, path)
    return len(every) - len(keep), len(keep)


def forget(delete: bool, now: datetime | None = None) -> tuple:
    now = now or datetime.now(timezone.utc)
    cutoff = now - timedelta(days=KEEP_DAYS)
    found = [pile(cutoff, delete), *(lines(p, cutoff, delete) for p in FILES)]
    if delete:
        DONE.parent.mkdir(parents=True, exist_ok=True)
        tmp = DONE.with_name(DONE.name + ".tmp")
        tmp.write_text(json.dumps({"at": now.isoformat()}), encoding="utf-8")
        os.replace(tmp, DONE)
    return sum(o for o, _ in found), sum(k for _, k in found)


if __name__ == "__main__":
    look = sys.argv[1:] == ["--count"]
    if sys.argv[1:] and not look:
        sys.exit("only --count, or nothing")
    old, kept = forget(not look)
    print(f"questions older than {KEEP_DAYS} days: {old}{'' if look else ' deleted'}, newer: {kept}")
