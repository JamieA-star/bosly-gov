#!/usr/bin/env python3
"""Questions with no account on them go after 30 days (q242, 31 Dec 2026).

Runs the real script on a temporary folder. Never reads the real pile.
  1. Old ones go and newer ones stay, in the pile and in both files. Every
     other kind of thing in the pile stays, however old.
  2. --count changes nothing. The words are not left behind in the file.
  3. The nightly backup runs it last, and a failure is loud.
  4. Jamie is told if it stops.
"""
import json
import os
import re
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import runners.watch_jobs as w
import scripts.forget_questions as f

failed = 0


def check(name: str, ok: bool, detail="") -> None:
    global failed
    print(("  PASS: " if ok else "  FAIL: ") + name + (f" ({detail})" if detail and not ok else ""))
    failed += not ok


def main() -> int:
    print("\nInvariant: unanswered questions go after 30 days\n" + "-" * 48)
    tmp = tempfile.TemporaryDirectory(prefix="forget-")
    base = Path(tmp.name)
    os.environ["BOSLY_THINGS_DB"] = str(base / "things.db")
    from routers.things import _connect, find_things, save_thing
    f.THINGS, f.FILES, f.DONE = base / "things.db", [base / "a.jsonl", base / "b.jsonl"], base / "cron/forget-questions.json"
    now = datetime.now(timezone.utc)
    ago = lambda d: (now - timedelta(days=d)).strftime("%Y-%m-%dT%H:%M:%SZ")
    for kind, title, days in [("unanswered", "OLDWORDS one", 31), ("unanswered", "new one", 29), ("client", "old client", 400), ("founder_question", "old own", 90)]:
        made = save_thing(kind=kind, title=title, body=title)["result"]["id"]
        db = _connect(); db.execute("UPDATE things SET created_at = ? WHERE id = ?", (ago(days), made)); db.commit(); db.close()
    row = lambda m, d: json.dumps({"ts": ago(d), "message": m}) + "\n"
    f.FILES[0].write_text(row("OLDWORDS two", 45) + row("new two", 3) + "not json\n")
    f.FILES[1].write_text(row("OLDWORDS three", 31))
    everything = lambda: b"".join(p.read_bytes() for p in sorted(base.glob("*")) if p.is_file())
    before = everything()
    check("2. --count finds them and changes nothing", f.forget(False, now) == (4, 2) and everything() == before and not f.DONE.exists())
    check("1. the old ones go", f.forget(True, now) == (4, 2))
    left = sorted(t["title"] for t in find_things(limit=50)["result"]["things"])
    check("1. the new one and every other kind stay", left == ["new one", "old client", "old own"], left)
    check("1. the files keep the new ones", "new two" in f.FILES[0].read_text() and f.FILES[0].read_text().count("\n") == 1 and f.FILES[1].read_text() == "")
    check("2. no old words are left behind", b"OLDWORDS" not in everything())
    check("1. again: nothing more", f.forget(True, now) == (0, 2))

    text = (ROOT / "scripts/backup_full.sh").read_text(encoding="utf-8")
    call = text.find("python3 /home/bosly_accord/bosly-gov/scripts/forget_questions.py")
    check("3. the nightly backup runs it, after the backups are made", text.count("forget_questions.py") == 1 and call > text.rfind("keep_locked \"") and call > text.rfind("-delete"))
    check("3. and a failure is loud", re.search(r'if ! python3 \S+forget_questions\.py; then\n  echo "[^"\n]*FAIL[^\n]*>&2\n  exit 1\n', text) is not None)

    w.BEATS = base / "cron"
    here = now.astimezone()
    said = lambda days: "questions" in w.backup_problems(here + timedelta(days=days))
    check("4. ran last night: nothing to say", not said(0.9))
    check("4. not for two days: Jamie is told", said(2.1) and "questions" in w.NAMES and "questions" in w.BACKUPS_DO)
    tmp.cleanup()
    print(f"SUMMARY: {'PASS' if not failed else str(failed) + ' FAILED'}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
