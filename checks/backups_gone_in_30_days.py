#!/usr/bin/env python3
"""Every backup that holds a customer's details is deleted within 30 days (q246).

Jamie, 1 Jan 2027: the privacy page and terms say "within 30 days". The
nightly files archive held 14 days of older copies inside it, and the safety
copies made before a go-live were never deleted.

Runs the real steps of backup_full.sh on temporary files only:
  1. the clean-up deletes the database, files and safety copies in time, and
     keeps the newer ones;
  2. the files archive has no older copies inside it, and still has the files;
  3. the copies of Gov's memory go in time;
  4. while a page promises a number of days, it is 30.
"""
import os
import re
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "checks"))
import keep_backups_are_safe as K  # noqa: E402
import scripts.backup_state as state  # noqa: E402

ACCORD = Path("/home/bosly_accord/bosly-1.0")
PROMISE = 30


def main() -> int:
    print("\nInvariant: backups that hold a customer's details are gone within 30 days\n" + "-" * 60)
    text = K.SCRIPT.read_text(encoding="utf-8")
    with tempfile.TemporaryDirectory(prefix="backup-days-") as t:
        base = Path(t)
        out = base / "backups" / "full"
        live, move = base / "backups" / "before-go-live", base / "backups" / "before-finance-move"
        other = base / "backups" / "notes"
        for d in (out, live, move, other):
            d.mkdir(parents=True)

        def made(p: Path, days: float) -> Path:
            p.write_text("x\n")
            os.utime(p, (time.time() - days * 86400,) * 2)
            return p

        # The nightly run comes once a day, so 29 is the last day to be sure by 30.
        gone = [made(d / n, PROMISE - 1) for d, n in ((out, "bosly-db-a.sql.gz.gpg"), (out, "data-a.tar.gz.gpg"), (out, "before-clear-db-a.gpg"),
                                                      (out, "accord-before-a.sql.gz"), (live, "bosly-db-a.sql.gz.gpg"), (move, "bosly-db-a.sql.gz.gpg"))]
        kept = [made(d / n, 2) for d, n in ((out, "bosly-db-b.sql.gz.gpg"), (live, "bosly-db-b.sql.gz.gpg"))] + [made(live / "c.gpg", 20), made(other / "a.txt", 90)]
        r = K.run_step(K.step(text, r"# 6\. Keep the last", r"^# 7\. "), base, base, out)
        K.check("1. a backup or safety copy does not reach 30 days", r.returncode == 0 and not any(p.exists() for p in gone), [str(p.relative_to(base)) for p in gone if p.exists()])
        K.check("1. the newer ones, and other folders, are kept", all(p.exists() for p in kept), [str(p.relative_to(base)) for p in kept if not p.exists()])

    with tempfile.TemporaryDirectory(prefix="backup-days-") as t:
        base = Path(t)
        home, data, out = base / "home", base / "data", base / "full"
        for d in (home / "bosly-1.0", data / "backups" / "state" / "2027-01-01", data / "uploads", out):
            d.mkdir(parents=True)
        for f in (home / "bosly-1.0" / "a.ts", data / "backups" / "state" / "2027-01-01" / "state.tar.gz.gpg", data / "uploads" / "state.txt"):
            f.write_text("x\n")
        r = K.run_step(K.locking(text) + K.step(text, r"(?:NO_ENV=|# 1\. Backup code)", r"^# 3\. Secrets"), home, data, out)
        names = [n for a in out.glob("data-*.tar.gz") for n in K.names_in(a)]
        K.check("2. the files archive holds no older copies, and still holds the files", r.returncode == 0 and "./uploads/state.txt" in names and not any("backups/state" in n for n in names), names or r.stderr[-300:])

    K.check("3. the copies of Gov's memory go in time", 0 < state.KEEP_DAYS < PROMISE, state.KEEP_DAYS)

    words = ACCORD / "lib" / "encryptionWords.ts"
    said = re.findall(r"within (\d+) days", words.read_text(encoding="utf-8")) if words.exists() else []
    K.check("4. the pages promise 30 days, or none yet", set(said) <= {str(PROMISE)}, said)

    print(f"SUMMARY: {'PASS' if not K.failed else str(K.failed) + ' FAILED'}")
    return 1 if K.failed else 0


if __name__ == "__main__":
    sys.exit(main())
