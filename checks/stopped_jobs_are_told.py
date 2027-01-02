#!/usr/bin/env python3
"""A failed backup or a stopped email job reaches Jamie within the hour (q136).

Before 17 Dec 2026 a failed database dump left one line in a log, and the
outbox's answer went to /dev/null.

Runs the real watch on a temporary folder with a stand-in mail server.
"""
import gzip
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

failed = 0


def check(name: str, ok: bool, detail="") -> None:
    global failed
    print(("  PASS: " if ok else "  FAIL: ") + name + (f" ({detail})" if detail and not ok else ""))
    failed += not ok


def main() -> int:
    tmp = tempfile.TemporaryDirectory(prefix="watch-")
    base = Path(tmp.name)
    w.BEATS, w.FULL, w.STATE_BACKUPS, w.LOCK_FLAG = base / "cron", base / "full", base / "state", base / "lock"
    w.FULL.mkdir(); w.BEATS.mkdir()
    sent = []
    send = lambda s, b: sent.append((s, b))
    quiet = open(os.devnull, "w")

    def run(now, sender=send):
        was, sys.stdout = sys.stdout, quiet
        try:
            sent.clear(); return w.run(now, sender)
        finally:
            sys.stdout = was

    here = datetime.now().astimezone().tzinfo
    at = lambda day, h, m: datetime(2027, 1, day, h, m, tzinfo=here).astimezone(timezone.utc)
    beat = lambda job, when: (w.BEATS / f"{job}.json").write_text(json.dumps({"at": when.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")}))
    def jobs(now):
        for j in w.JOBS: beat(j, now - timedelta(minutes=5))
    def keep(when):
        k = w.FULL / f"keep-dev-{when:%Y%m%d-%H%M%S}.db"; k.write_bytes(b"x"); os.utime(k, (when.timestamp(),) * 2)
    def dump(when, n=3000, whole=True, with_keep=True):
        p = w.FULL / f"bosly-db-{when:%Y%m%d-%H%M%S}.sql.gz"
        with gzip.open(p, "wb") as f: f.write(os.urandom(n) + (b"\n-- PostgreSQL database dump complete\n--\n" if whole else b""))
        os.utime(p, (when.timestamp(),) * 2)
        if with_keep: keep(when)  # q163: the Keep backup runs in the same script
        return p
    def state(day):
        d = w.STATE_BACKUPS / f"2027-01-{day:02d}"; d.mkdir(parents=True, exist_ok=True); (d / "state.tar.gz.gpg").write_text("x")
    watch = lambda: json.loads((w.BEATS / "watch.json").read_text())

    print("\nInvariant: Jamie is told when a backup or an email job stops\n" + "-" * 52)
    dump(at(4, 3, 5)); state(4); now = at(4, 9, 50); jobs(now)
    check("all well: no email, and it records its run", run(now) == {} and sent == [] and watch()["ok"] is True, sent)
    state(5); now = at(5, 3, 20); jobs(now)
    check("03:20, the backup may still be running: no email", run(now) == {} and sent == [])
    now = at(5, 3, 50); jobs(now)
    check("the database dump failed at 03:00: told at 03:50", list(run(now)) == ["database"] and len(sent) == 1 and "backup of the customer database did not work" in sent[0][1] and "backup_full.sh" in sent[0][1], sent)
    check("that is an email, not a phone call", watch()["ok"] is True)
    now = at(5, 4, 50); jobs(now); run(now)
    check("an hour later: not told again", sent == [])
    dump(at(6, 3, 5), n=1200); state(6); now = at(6, 3, 50); jobs(now)
    check("the new one is under half the size: said", "half the size" in run(now).get("database", [""])[0])
    for p in w.FULL.glob("*"): p.unlink()
    dump(at(6, 3, 5)); now = at(6, 4, 50); jobs(now); run(now)
    check("fixed: told once", [s for s, _ in sent] == ["Bosly: fixed"] and "database backup" in sent[0][1], sent)
    now = at(6, 5, 50); jobs(now); run(now)
    check("then quiet", sent == [])
    # q163: Keep's backup stopped, the customer database's did not.
    dump(at(7, 3, 5), with_keep=False); state(7); now = at(7, 3, 50); jobs(now)
    told = run(now)
    check("Keep's backup did not run: told, with what to do", list(told) == ["keep"] and "backup of Keep did not work" in told["keep"][0] and "backup_keep.py" in sent[0][1], [told, sent])
    keep(at(7, 3, 6)); now = at(7, 4, 50); jobs(now); run(now)
    check("Keep's backup made: told it is fixed", [s for s, _ in sent] == ["Bosly: fixed"], sent)
    dump(at(7, 3, 5), whole=False); state(7); now = at(7, 3, 50); jobs(now)
    check("a dump that was cut short is not a backup", "cut short" in run(now).get("database", [""])[0])
    dump(at(7, 4, 0)); now = at(7, 4, 50); jobs(now); run(now)

    # q213: a locked dump counts as the backup, and is still told when it is late or tiny.
    for p in w.FULL.glob("bosly-db-*"): p.unlink()
    def locked(when, n=3000):
        p = w.FULL / f"bosly-db-{when:%Y%m%d-%H%M%S}.sql.gz.gpg"; p.write_bytes(os.urandom(n)); os.utime(p, (when.timestamp(),) * 2)
    locked(at(7, 5, 0)); now = at(7, 5, 50); jobs(now)
    check("a locked dump is a backup", run(now) == {}, sent)
    locked(at(7, 6, 0), 200); now = at(7, 6, 50); jobs(now)
    check("a locked dump of almost nothing is not", "database" in run(now))
    for p in w.FULL.glob("bosly-db-*"): p.unlink()
    dump(at(7, 7, 0)); now = at(7, 7, 50); jobs(now); run(now)

    # q245: Gov's memory is locked too, and a readable copy is said.
    plain = w.STATE_BACKUPS / "2027-01-07" / "memory.json"; plain.write_text("x"); now = at(7, 8, 50); jobs(now)
    check("the backup of Gov's memory is not locked: told", "not locked" in run(now).get("state", [""])[0] and "not locked" in sent[0][1], sent)
    plain.unlink(); now = at(7, 9, 20); jobs(now); run(now)

    for job, (limit, words) in w.JOBS.items():
        now = at(7, 10, 50); jobs(now); beat(job, now - timedelta(minutes=limit + 1))
        check(f"{job} stopped: told, in plain words", list(run(now)) == [job] and len(sent) == 1 and words in sent[0][1] and "Do this:" in sent[0][1], sent)
        jobs(now + timedelta(hours=1)); run(now + timedelta(hours=1))
    now = at(7, 12, 50); beat("outbox", at(7, 10, 0)); beat("sync-email", at(7, 10, 0)); beat("reminders", at(7, 10, 0)); run(now)
    check("Accord is down: one email, not three", len(sent) == 1 and "and 2 more" in sent[0][0] and "customers' emails have stopped going out" in sent[0][0], sent)
    told = []
    for h in range(1, 25):
        state(8); dump(at(8, 3, 5)) if h == 14 else None
        run(now + timedelta(hours=h)); told += [h] * len(sent)
    check("still down: once a day", told == [24], told)
    (w.LOCK_FLAG).write_text(""); run(now + timedelta(hours=49)); locked = [s for s, _ in sent]
    check("locked down on purpose: nothing about the jobs, and no 'fixed'", not any("emails have" in s or "fixed" in s for s in locked), locked)
    w.LOCK_FLAG.unlink()

    def broken(*_): raise OSError("no mail")
    (w.BEATS / "watch-state.json").unlink()
    now = at(8, 9, 50); jobs(now); (w.BEATS / "outbox.json").write_text("{"); run(now)
    check("a record it cannot read gets its usual time first", sent == [])
    run(now + timedelta(minutes=20), broken)
    check("the email cannot be sent: recorded, so the phone rings", watch()["ok"] is False)
    run(now + timedelta(minutes=30))
    check("and it is tried again next time", len(sent) == 1 and watch()["ok"] is True)

    listed = (ROOT / "manifests/crontab.list").read_text(encoding="utf-8")
    check("it is on the timetable, every hour", re.search(r"^\d+ \* \* \* \* cd /\S+ && python3 runners/watch_jobs\.py ", listed, re.M) is not None)
    theirs = Path("/home/bosly_accord/bosly-1.0/lib/jobs/heartbeat.ts")
    ts = theirs.read_text(encoding="utf-8")
    nums = {j: int(m.group(1)) for j in w.JOBS if (m := re.search(rf'^\s*"?{re.escape(j)}"?: (\d+),', ts, re.M))}
    check("the limits are Accord's own", nums == {j: v[0] for j, v in w.JOBS.items()}, nums)
    tmp.cleanup()
    print(f"SUMMARY: {'PASS' if not failed else str(failed) + ' FAILED'}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
