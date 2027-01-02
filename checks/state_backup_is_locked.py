#!/usr/bin/env python3
"""The nightly copy of Gov's memory is locked (q245, 31 Dec 2026).

It holds coaching enquiries and chat questions, and until 31 Dec 2026 it was
kept readable for 14 days while the site said the nightly backups were
encrypted.

Runs the real script on a temporary folder with a made-up key. Never reads
the real copies.
  1. With the key: one locked file for the night, only its owner can read it,
     and nothing readable is left anywhere in the folder.
  2. The private half opens it, and every file is there, the same.
  3. A key that does not work: FAIL, exit 1, nothing readable left, and an
     earlier good one is still there.
  4. No key: a copy is still made, only for its owner, and it says NOT LOCKED.
  5. Nights older than 14 days go, locked or not, and nothing newer.
  6. The script's own selftest passes, and the timetable runs it.
"""
import io
import re
import shutil
import sqlite3
import subprocess
import sys
import tarfile
import tempfile
from contextlib import redirect_stderr, redirect_stdout
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import scripts.backup_state as b

failed = 0


def check(name: str, ok: bool, detail="") -> None:
    global failed
    print(("  PASS: " if ok else "  FAIL: ") + name + (f" ({detail})" if detail and not ok else ""))
    failed += not ok


def main() -> int:
    print("\nInvariant: the nightly copy of Gov's memory is locked\n" + "-" * 53)
    with tempfile.TemporaryDirectory(prefix="state-locked-") as t:
        base = Path(t)
        know, gov, root, keys, pub = base / "k", base / "g", base / "state", base / "keys", base / "key.asc"
        (know / "bosly-gov/capsules").mkdir(parents=True); gov.mkdir(); keys.mkdir(mode=0o700)
        b.GOV_DATA = base / "gov-data"; b.GOV_DATA.mkdir()
        WORDS = "MADEUP-ENQUIRY someone@made.up"
        (know / "bosly-gov/memory.json").write_text("[]")
        (know / "bosly-gov/capsules/a.md").write_text("# a")
        db = sqlite3.connect(know / "bosly-gov/things.db"); db.execute("CREATE TABLE x (a TEXT)"); db.execute("INSERT INTO x VALUES (?)", (WORDS,)); db.commit(); db.close()
        (gov / "consultancy-enquiries.jsonl").write_text(WORDS + "\n")
        (b.GOV_DATA / "unknown-intents.jsonl").write_text(WORDS + "\n")
        want = {rel: src.read_bytes() for src, rel in b.discover(know, gov)}

        def run() -> tuple:
            out, err = io.StringIO(), io.StringIO()
            with redirect_stdout(out), redirect_stderr(err):
                rc = b.run_backup(know, gov, root, pub)
            return rc, out.getvalue() + err.getvalue()

        files = lambda: sorted(str(p.relative_to(root)) for p in root.rglob("*") if p.is_file())
        readable = lambda: [n for n in files() if WORDS.encode() in (root / n).read_bytes()]
        today = date.today().isoformat()
        one = f"{today}/state.tar.gz.gpg"

        rc, said = run()
        check("4. no key: a copy is still made, and it says so", rc == 0 and "NOT LOCKED" in said and len(files()) == len(want) == 5, [rc, said, files()])
        check("4. only its owner can open it", (root / today).stat().st_mode & 0o077 == 0)
        shutil.rmtree(root / today)

        g = ["gpg", "--homedir", str(keys), "--batch", "--quiet", "--pinentry-mode", "loopback", "--passphrase", ""]
        subprocess.run(g + ["--quick-gen-key", "Backup test <test@example.invalid>", "future-default", "default", "1d"], check=True, capture_output=True, timeout=120)
        pub.write_bytes(subprocess.run(g + ["--armor", "--export"], check=True, capture_output=True).stdout)
        for days in (14, 15, 40):
            d = root / (date.today() - timedelta(days=days)).isoformat(); d.mkdir(); (d / "x").write_text("x")
        (root / ".making-left").mkdir(); (root / ".making-left/x").write_text(WORDS)
        rc, said = run()
        old = f"{(date.today() - timedelta(days=14)).isoformat()}/x"
        check("1. one locked file for the night, nothing readable or half-made", rc == 0 and files() == sorted([one, old]) and not readable() and not list(root.glob(".making-*")), [rc, said, files()])
        check("5. older than 14 days goes, 14 days stays", old in files())
        check("1. only its owner can read it", (root / one).stat().st_mode & 0o077 == 0)
        tar = subprocess.run(g + ["--decrypt", str(root / one)], capture_output=True, timeout=60).stdout
        with tarfile.open(fileobj=io.BytesIO(tar)) as a:
            got = {m.name.removeprefix("./"): a.extractfile(m).read() for m in a.getmembers() if m.isfile()}
        check("2. the private key opens it, and every file is the same", got == want, sorted(got))
        rc, _ = run()
        check("1. twice in a day: still one", rc == 0 and files() == sorted([one, old]))

        good = (root / one).read_bytes()
        pub.write_text("not a key\n")
        rc, said = run()
        check("3. a broken key: FAIL, exit 1, nothing readable left", rc == 1 and "FAIL" in said and not readable() and not list(root.glob(".making-*")), [rc, said, files()])
        check("3. the earlier good one is still there", (root / one).read_bytes() == good)

    r = subprocess.run([sys.executable, str(ROOT / "scripts/backup_state.py"), "--selftest"], capture_output=True, text=True, timeout=120)
    check("6. the script's own selftest", r.returncode == 0, r.stdout[-300:])
    listed = (ROOT / "manifests/crontab.list").read_text(encoding="utf-8")
    check("6. it is on the timetable, every night", re.search(r"^30 3 \* \* \* .*python3 scripts/backup_state\.py ", listed, re.M) is not None)
    print(f"SUMMARY: {'PASS' if not failed else str(failed) + ' FAILED'}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
