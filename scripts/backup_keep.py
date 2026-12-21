#!/usr/bin/env python3
"""backup_keep.py — Keep's databases, backed up safely, with a restore test (q163).

KEEP-AUDIT: "Backups copy a live database with plain cp, hide failures
(|| true), and keep 7 days: bosly-gov/scripts/backup_full.sh:40".

For each of Keep's books (dev.db, the PAPER book, which must be there; and
real.db, the REAL book, when it exists):
  1. Opened read-only. Every table's row count is read inside one read
     transaction, and SQLite's own backup is taken in that same transaction,
     so the copy is one moment, not a file copied while it is written.
  2. Restore test: the copy is copied again to a temporary folder, as a
     restore would, and opened there: PRAGMA integrity_check must say ok,
     and every table and row count must equal the counts read in step 1.
  3. Only then is it given its name, readable by its owner only.
Any failure prints FAIL and exits 1; nothing half-made is left. No amounts
or rows are printed, only how many.

WHERE: /home/bosly_accord/backups/full/keep-dev-YYYYMMDD-HHMMSS.db
       (and keep-real-...). Kept 60 days (backup_full.sh).

USAGE:
    python3 scripts/backup_keep.py
    python3 scripts/backup_keep.py --selftest   (temporary files only)
"""
from __future__ import annotations

import os
import shutil
import sqlite3
import sys
import tempfile
from datetime import datetime
from pathlib import Path

KEEP_PRISMA = Path("/home/bosly_accord/bosly-keep/prisma")
DEST = Path("/home/bosly_accord/backups/full")
KEEP_DAYS = 60
# PAPER must be there. REAL is backed up when it exists (q162).
BOOKS = (("dev", True), ("real", False))


class BackupFailed(Exception):
    pass


def _copy(src: sqlite3.Connection, dst: sqlite3.Connection) -> None:
    """SQLite's own online backup. A hook, so the selftest can make a bad copy."""
    src.backup(dst)


def counts(conn: sqlite3.Connection) -> dict[str, int]:
    names = [r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%' ORDER BY name")]
    return {n: conn.execute(f'SELECT COUNT(*) FROM "{n}"').fetchone()[0] for n in names}


def back_up(source: Path, dest_dir: Path, stamp: str, stem: str) -> Path:
    """One book. Returns the finished backup, or raises BackupFailed."""
    final = dest_dir / f"keep-{stem}-{stamp}.db"
    part = dest_dir / f".keep-{stem}-{stamp}.db.part"
    if final.exists():
        raise BackupFailed(f"{final.name} already exists")
    try:
        src = sqlite3.connect(f"file:{source}?mode=ro", uri=True, isolation_level=None)
    except sqlite3.Error as e:
        raise BackupFailed(f"{source.name} cannot be opened: {e}")
    try:
        try:
            if src.execute("PRAGMA quick_check").fetchone()[0] != "ok":
                raise BackupFailed(f"{source.name} is damaged (quick_check): not backed up over a good one")
            src.execute("BEGIN")
            before = counts(src)
            if not before:
                raise BackupFailed(f"{source.name} has no tables")
            dst = sqlite3.connect(part)
            try:
                _copy(src, dst)
            finally:
                dst.close()
            src.execute("COMMIT")
        except sqlite3.Error as e:
            raise BackupFailed(f"{source.name}: {e}")
    finally:
        src.close()
    os.chmod(part, 0o600)

    # The restore test: put it back somewhere else, and open it there.
    with tempfile.TemporaryDirectory(prefix="keep-restore-") as t:
        restored = Path(t) / "dev.db"
        shutil.copyfile(part, restored)
        try:
            r = sqlite3.connect(f"file:{restored}?mode=ro", uri=True)
            try:
                if r.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
                    raise BackupFailed(f"the restored copy of {source.name} fails its integrity check")
                after = counts(r)
            finally:
                r.close()
        except sqlite3.Error as e:
            raise BackupFailed(f"the restored copy of {source.name} cannot be read: {e}")
    if after != before:
        diff = sorted(n for n in set(before) | set(after) if before.get(n) != after.get(n))
        raise BackupFailed(f"the restored copy of {source.name} differs in: {', '.join(diff)}")
    os.replace(part, final)
    print(f"[{datetime.now():%c}] Keep {stem}.db backed up and restore-tested: {len(after)} tables, {sum(after.values())} rows -> {final.name}")
    return final


def run(prisma_dir: Path, dest_dir: Path, stamp: str) -> int:
    dest_dir.mkdir(parents=True, exist_ok=True)
    failed = 0
    for stem, must in BOOKS:
        source = prisma_dir / f"{stem}.db"
        if not source.exists():
            if must:
                print(f"[{datetime.now():%c}] FAIL: Keep {source} is not there", file=sys.stderr)
                failed += 1
            continue
        try:
            back_up(source, dest_dir, stamp, stem)
        except (BackupFailed, OSError) as e:
            for p in dest_dir.glob(f".keep-{stem}-{stamp}.db.part"):
                p.unlink()
            print(f"[{datetime.now():%c}] FAIL: Keep backup: {e}", file=sys.stderr)
            failed += 1
    return 1 if failed else 0


def selftest() -> int:
    bad = 0

    def check(name: str, ok: bool) -> None:
        nonlocal bad
        print(("  PASS: " if ok else "  FAIL: ") + name)
        bad += not ok

    def make(path: Path, rows: int) -> None:
        c = sqlite3.connect(path)
        c.execute('CREATE TABLE "Trade" (id TEXT, quantity REAL)')
        c.execute('CREATE TABLE "CashTransaction" (id TEXT, amount REAL)')
        c.executemany('INSERT INTO "Trade" VALUES (?, ?)', [(str(i), i * 1.5) for i in range(rows)])
        c.execute('INSERT INTO "CashTransaction" VALUES (\'a\', 100)')
        c.commit()
        c.close()

    with tempfile.TemporaryDirectory(prefix="keep-backup-selftest-") as t:
        base = Path(t)
        prisma, dest = base / "prisma", base / "full"
        prisma.mkdir()
        make(prisma / "dev.db", 50)
        quiet = open(os.devnull, "w")
        was_out, was_err = sys.stdout, sys.stderr
        sys.stdout = sys.stderr = quiet
        try:
            rc = run(prisma, dest, "20270101-030000")
        finally:
            sys.stdout, sys.stderr = was_out, was_err
        made = list(dest.glob("keep-dev-*.db"))
        check("dev.db backed up, restore-tested, exit 0", rc == 0 and len(made) == 1)
        c = sqlite3.connect(made[0]) if made else None
        check("the backup has every row", bool(c) and c.execute('SELECT COUNT(*) FROM "Trade"').fetchone()[0] == 50)
        if c:
            c.close()
        check("readable by its owner only", bool(made) and (made[0].stat().st_mode & 0o077) == 0)
        check("no real.db: none made, not a failure", not list(dest.glob("keep-real-*")))
        check("nothing half-made left", not list(dest.glob(".*part")))

        make(prisma / "real.db", 7)
        sys.stdout = sys.stderr = quiet
        try:
            rc = run(prisma, dest, "20270102-030000")
        finally:
            sys.stdout, sys.stderr = was_out, was_err
        check("real.db, when there, is backed up too", rc == 0 and len(list(dest.glob("keep-real-*.db"))) == 1)

        # A damaged database fails loudly and leaves nothing.
        raw = bytearray((prisma / "dev.db").read_bytes())
        for i in range(4096 + 100, min(len(raw), 4096 * 2)):
            raw[i] = 0xFF
        (prisma / "dev.db").write_bytes(bytes(raw))
        sys.stdout = sys.stderr = quiet
        try:
            rc = run(prisma, dest, "20270103-030000")
        finally:
            sys.stdout, sys.stderr = was_out, was_err
        check("a damaged dev.db: exit 1, no backup made, nothing half-made", rc == 1 and not list(dest.glob("keep-dev-20270103*")) and not list(dest.glob(".*part")))

        (prisma / "dev.db").unlink()
        sys.stdout = sys.stderr = quiet
        try:
            rc = run(prisma, dest, "20270104-030000")
        finally:
            sys.stdout, sys.stderr = was_out, was_err
        check("dev.db missing: exit 1 (it must be there)", rc == 1)

        # The restore test catches a copy that differs.
        make(prisma / "dev.db", 5)
        global _copy
        real_copy = _copy

        def short_copy(src, dst):
            real_copy(src, dst)
            dst.execute('DELETE FROM "Trade" WHERE id = \'0\'')
            dst.commit()

        _copy = short_copy
        sys.stdout = sys.stderr = quiet
        try:
            rc = run(prisma, dest, "20270105-030000")
        finally:
            sys.stdout, sys.stderr = was_out, was_err
            _copy = real_copy
        check("a copy that lost a row fails the restore test: exit 1, no backup", rc == 1 and not list(dest.glob("keep-dev-20270105*")))
    print(f"SUMMARY: {'PASS' if not bad else str(bad) + ' FAILED'}")
    return 1 if bad else 0


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        sys.exit(selftest())
    sys.exit(run(KEEP_PRISMA, DEST, datetime.now().strftime("%Y%m%d-%H%M%S")))
