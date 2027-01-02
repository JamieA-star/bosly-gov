#!/usr/bin/env python3
"""Has an email job stopped, or a backup failed? Every hour (q136).

Reads when each of Accord's email jobs last finished (lib/jobs/heartbeat.ts
writes .data/cron/<job>.json) and whether last night's two backups are there.
Emails Jamie when something new is wrong, once a day while it stays wrong, and
once when it is fine again. Otherwise it says nothing.

It then records its own run in .data/cron/watch.json: ok is false only when it
had something to say and could not send it. bosly.app/api/health/jobs reads
that, so the monitor outside rings Jamie's phone. A backup that fails at 3am is
an email, not a phone call.

No customer data: file names, times and sizes only.
"""
import gzip
import json
import os
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

DATA = Path("/mnt/bosly/bosly-data")
FULL = Path("/home/bosly_accord/backups/full")
BEATS = DATA / ".data/cron"
STATE_BACKUPS = DATA / "backups/state"
LOCK_FLAG = DATA / ".data/governor/lockdown.flag"
AGAIN_AFTER = timedelta(hours=23, minutes=30)

# job: minutes without finishing, what it means, the same numbers as JOBS in
# bosly-1.0/lib/jobs/heartbeat.ts.
JOBS = {
    "outbox": (15, "Customers' emails have stopped going out"),
    "sync-email": (45, "New emails have stopped arriving in the Inbox"),
    "reminders": (150, "Reminders and trial-ending emails have stopped"),
}
JOB_DO = "Open bosly.app. Then run this, and wait an hour: pm2 restart bosly"
BACKUPS_DO = {
    "database": "Make one now: bash ~/bosly-gov/scripts/backup_full.sh",
    "state": "Make one now: cd ~/bosly-gov && python3 scripts/backup_state.py",
    "keep": "Make one now: python3 ~/bosly-gov/scripts/backup_keep.py",
    "questions": "Run this: python3 ~/bosly-gov/scripts/forget_questions.py",
}


def ago(minutes: float) -> str:
    return f"{minutes:.0f} minutes" if minutes < 120 else f"{minutes / 60:.0f} hours" if minutes < 2880 else f"{minutes / 1440:.0f} days"


def job_problems(now: datetime, state: dict) -> dict:
    out = {}
    missing = state.setdefault("missing_since", {})
    for job, (limit, words) in JOBS.items():
        try:
            at = datetime.fromisoformat(json.loads((BEATS / f"{job}.json").read_text(encoding="utf-8"))["at"].replace("Z", "+00:00"))
            missing.pop(job, None)
        except (OSError, ValueError, KeyError, TypeError, AttributeError):
            # Never recorded, or unreadable: it gets its usual time to do it.
            at = datetime.fromisoformat(missing.setdefault(job, now.isoformat()))
        age = (now - at).total_seconds() / 60
        if age > limit or age < -5:
            out[job] = (f"{words}. Last finished {ago(age)} ago." if job not in missing else f"{words}. No finished run on record.", JOB_DO)
    return out


def due(now_local: datetime, hour: int, minute: int, grace: int = 20) -> datetime:
    """When the newest nightly backup should have started."""
    start = now_local.replace(hour=hour, minute=minute, second=0, microsecond=0)
    return start if now_local >= start + timedelta(minutes=grace) else start - timedelta(days=1)


def whole(dump: Path) -> bool:
    """Reads to the end: a dump that was cut short has no last line.
    A locked one (q213) cannot be read here. backup_full.sh reads its last line
    before locking it, and gives it this name only after."""
    if dump.suffix == ".gpg":
        return dump.stat().st_size > 1024
    last = b""
    try:
        with gzip.open(dump, "rb") as f:
            while chunk := f.read(1 << 20):
                last = (last + chunk)[-4096:]
    except (OSError, EOFError):
        return False
    return b"PostgreSQL database dump complete" in last


def backup_problems(now_local: datetime) -> dict:
    out = {}
    made = lambda p: datetime.fromtimestamp(p.stat().st_mtime, tz=now_local.tzinfo)
    try:
        dumps = sorted([*FULL.glob("bosly-db-*.sql.gz"), *FULL.glob("bosly-db-*.sql.gz.gpg")], key=lambda p: p.stat().st_mtime)
    except OSError:
        dumps = []
    if not dumps:
        out["database"] = ("There is no backup of the customer database.", BACKUPS_DO["database"])
    elif made(dumps[-1]) < due(now_local, 3, 0, grace=45):
        out["database"] = (f"Last night's backup of the customer database did not work. The newest is from {made(dumps[-1]):%A %d %B, %H:%M}.", BACKUPS_DO["database"])
    elif not whole(dumps[-1]):
        out["database"] = ("The newest backup of the customer database is cut short.", BACKUPS_DO["database"])
    elif len(dumps) > 1 and dumps[-1].stat().st_size < dumps[-2].stat().st_size / 2:
        out["database"] = ("The newest backup of the customer database is less than half the size of the one before. Ask Claude to look before you delete anything.", "Do not delete any backups.")
    # q163: Keep's book, backed up and restore-tested after the dump, in the
    # same script. If the dump failed, that is the one thing to fix.
    try:
        keeps = sorted(FULL.glob("keep-dev-*.db"), key=lambda p: p.stat().st_mtime)
    except OSError:
        keeps = []
    if "database" not in out and (not keeps or made(keeps[-1]) < due(now_local, 3, 0, grace=45)):
        out["keep"] = ("Last night's backup of Keep did not work." if keeps else "There is no backup of Keep.", BACKUPS_DO["keep"])
    day = STATE_BACKUPS / f"{due(now_local, 3, 30):%Y-%m-%d}"
    try:
        there = [p.name for p in day.iterdir()]
    except OSError:
        there = []
    # q245: the public words say the nightly backups are encrypted.
    if not there:
        out["state"] = ("Last night's backup of Gov's memory did not work.", BACKUPS_DO["state"])
    elif [n for n in there if not n.endswith(".gpg")]:
        out["state"] = ("Last night's backup of Gov's memory is there, but it is not locked.", "Send this email to Claude.")
    # q242: the privacy page promises 30 days. No record yet: it has not had
    # its first night.
    try:
        last = datetime.fromisoformat(json.loads((BEATS / "forget-questions.json").read_text(encoding="utf-8"))["at"])
    except (OSError, ValueError, KeyError, TypeError):
        last = None
    if last and now_local - last > timedelta(hours=49):
        out["questions"] = ("Old chat questions are no longer being deleted after 30 days.", BACKUPS_DO["questions"])
    return out


def message(new: dict, still: dict, fixed: list) -> tuple:
    if new or still:
        first = next(iter({**new, **still}.values()))[0].split(". ")[0].rstrip(".")
        more = len(new) + len(still) - 1
        subject = f"Bosly: {first[0].lower() + first[1:]}" + (f" (and {more} more)" if more else "")
        lines = []
        for words, todo in {**new, **still}.values():
            lines += [words, f"Do this: {todo}", ""]
        lines += ["If that does not fix it, send this email to Claude.", "I will write again once a day until it is fixed, and once when it is."]
        return subject, "\n".join(lines) + "\n"
    return "Bosly: fixed", "This is working again: " + ", ".join(fixed) + ".\nNothing to do.\n"


NAMES = {"outbox": "customers' emails", "sync-email": "the Inbox", "reminders": "reminders", "database": "the database backup", "state": "the backup of Gov's memory", "keep": "the backup of Keep", "questions": "deleting old chat questions"}


def save(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(data), encoding="utf-8")
    os.replace(tmp, path)


def run(now: datetime, send) -> dict:
    memory = BEATS / "watch-state.json"
    try:
        state = json.loads(memory.read_text(encoding="utf-8"))
        told = {k: datetime.fromisoformat(v) for k, v in state["told"].items()}
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        state, told = {}, {}
    locked = LOCK_FLAG.exists()
    # Locked down on purpose: the jobs have stopped because Jamie stopped them.
    problems = {**({} if locked else job_problems(now, state)), **backup_problems(now.astimezone())}
    new = {k: v for k, v in problems.items() if k not in told}
    again = {k: v for k, v in problems.items() if k in told and now - told[k] >= AGAIN_AFTER}
    fixed = [k for k in told if k not in problems and not (locked and k in JOBS)]
    ok = True
    if new or again or fixed:
        # Everything that is wrong, in one email: never two at once.
        still = {k: v for k, v in problems.items() if k not in new}
        # Two emails' worth of news is one email: the problems win, and what
        # was fixed is told when nothing is wrong any more.
        if problems and not (new or again):
            fixed = []
        else:
            try:
                send(*message(new, still, [NAMES[k] for k in fixed]))
                told = {k: now if k in problems else t for k, t in told.items() if k not in fixed}
                told.update({k: now for k in problems})
            except Exception as e:  # any failure to tell Jamie must ring the phone
                ok = False
                print(f"[{now.isoformat()}] could not send the alert: {type(e).__name__}")
    print(f"[{now.isoformat()}] " + (", ".join(problems) if problems else "all well") + (" (locked down)" if locked else ""))
    save(memory, {**state, "told": {k: v.isoformat() for k, v in told.items()}})
    save(BEATS / "watch.json", {"at": now.isoformat(), "ok": ok})
    return problems


def to_jamie(subject: str, body: str) -> None:
    from lib.alert import _load_config, send_email
    send_email(to=_load_config()["to"], subject=subject, body=body)


if __name__ == "__main__":
    if sys.argv[1:] == ["--test-email"]:
        to_jamie("Bosly: test of the hourly watch", "This is a test. If you can read it, alerts reach you.\nNothing to do.\n")
        print("Sent. Look in your inbox.")
    else:
        run(datetime.now(timezone.utc), to_jamie)
