#!/usr/bin/env python3
"""Keep's backups are safe, fail loudly, and are restore-tested; no secret
is backed up in the clear (q163).

KEEP-AUDIT: "Backups copy a live database with plain cp, hide failures
(|| true), and keep 7 days: bosly-gov/scripts/backup_full.sh:40". The
.env.production file was copied in the clear, also with || true.

Runs on temporary files only. Never reads the real backups or secrets.
  1. backup_keep.py's selftest: a good backup, restore-tested; a damaged
     database, a missing one and a copy that lost a row each fail loudly.
  2. backup_full.sh hides no failure (no "|| true"), copies no .env file,
     and runs the Keep backup, stopping if it fails.
  3. The secrets step, run for real on a temporary folder: with a key, each
     .env is encrypted (not readable without the private key, and it
     decrypts to the same); without a key, nothing is copied and it says so.
  4. Keep's databases are kept 60 days, the rest 7.
  5. (q212) The archives, made for real on a temporary folder, hold no .env
     file under any name, and still hold the code. q163 missed this: it read
     the script for "cp .env" and never made the archive.
  6. (q212) The clean-up, run for real: an old code archive with a .env in it
     is kept, so is one that cannot be read, and the plain env-* copies; an
     old clean one goes. They may be the only spare copy of users' keys.
  7. (q213) The database and data archives, made for real: locked with the key,
     nothing readable left, and they open to the same. A dump that failed, was
     cut short or could not be locked is not called a backup.
"""
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "backup_full.sh"
failed = 0


def check(name: str, ok: bool, detail="") -> None:
    global failed
    print(("  PASS: " if ok else "  FAIL: ") + name + (f" ({detail})" if detail and not ok else ""))
    failed += not ok


def code_lines(text: str) -> list[str]:
    return [l for l in text.splitlines() if l.strip() and not l.strip().startswith("#")]


def secrets_block(text: str) -> str:
    m = re.search(r"^# 3\. Secrets.*?(?=^# 4\.)", text, re.M | re.S)
    return m.group(0) if m else ""


def run_secrets(block: str, home: Path, backup_dir: Path) -> subprocess.CompletedProcess:
    body = (locking(SCRIPT.read_text(encoding="utf-8")) + block).replace("/home/bosly_accord/", str(home) + "/")
    script = f'set -uo pipefail\nBACKUP_DIR="{backup_dir}"\nDATE=20270101-030000\n{body}\necho END\n'
    return subprocess.run(["bash", "-c", script], capture_output=True, text=True, timeout=120)


def locking(text: str) -> str:
    return step(text, r"# 0\. Locking", r"^# q212: no")


def step(text: str, start: str, end: str) -> str:
    m = re.search(rf"^{start}.*?(?={end})", text, re.M | re.S)
    return m.group(0) if m else "exit 99\n"


def run_step(block: str, home: Path, data: Path, out: Path) -> subprocess.CompletedProcess:
    body = block.replace("/home/bosly_accord/", str(home) + "/").replace("/mnt/bosly/bosly-data", str(data))
    script = f'set -uo pipefail\nBACKUP_DIR="{out}"\nDATE=20270101-030000\n{body}\necho END\n'
    return subprocess.run(["bash", "-c", script], capture_output=True, text=True, timeout=120)


def names_in(archive: Path) -> list[str]:
    with tarfile.open(archive) as t:
        return [m.name for m in t.getmembers()]


def archives(text: str) -> None:
    with tempfile.TemporaryDirectory(prefix="backup-archives-") as t:
        home, data, out = Path(t) / "home", Path(t) / "data", Path(t) / "full"
        app = home / "bosly-1.0"
        for d in (app / "lib", app / "prisma", data / "uploads", out):
            d.mkdir(parents=True)
        secret = "BOSLY_SERVER_KEY=made-up-not-real-456\n"
        for f in (".env", ".env.production", ".env.local", ".env.production.bak", ".env_old", "live.env", "prisma/.env"):
            (app / f).write_text(secret)
        (data / ".env.production").write_text(secret)
        (data / "env-20261201-030000.production").write_text(secret)
        (app / "lib" / "environment.ts").write_text("export {}\n")
        (app / "package.json").write_text("{}\n")
        (data / "uploads" / "a.pdf").write_text("x\n")
        r = run_step(locking(text) + step(text, r"(?:NO_ENV=|# 1\. Backup code)", r"^# 3\. Secrets"), home, data, out)
        check("5. both archives are made", r.returncode == 0 and "END" in r.stdout and len(list(out.iterdir())) == 2, r.stderr[-300:])
        made = [n for a in out.glob("*.tar.gz") for n in names_in(a)]
        held = [n for n in made if "env" in Path(n).name and Path(n).name != "environment.ts"]
        check("5. no .env file in the code or data archive, under any name", bool(made) and not held, held)
        inside = b"".join(tarfile.open(a).extractfile(m).read() for a in out.glob("*.tar.gz") for m in tarfile.open(a).getmembers() if m.isfile())
        check("5. the key is nowhere in them", b"made-up-not-real-456" not in inside)
        check("5. the code and the uploads are still in them", {"./lib/environment.ts", "./package.json", "./uploads/a.pdf"} <= set(made), made)


def clean_up(text: str) -> None:
    with tempfile.TemporaryDirectory(prefix="backup-cleanup-") as t:
        base = Path(t)
        out = base / "full"
        out.mkdir()
        src = base / "src"
        src.mkdir()
        (src / ".env.production").write_text("x\n")
        (src / ".env.example").write_text("x\n")
        # Many long names, so the listing is bigger than a pipe holds.
        many = [f"./lib/{'long-name-' * 12}{i}.ts" for i in range(3000)]

        def make(name: str, inside: list[str], days: int) -> None:
            with tarfile.open(out / name, "w:gz") as tar:
                for n in inside:
                    tar.add(src / (Path(n).name if Path(n).name.startswith(".env") else ".env.example"), arcname=n)
            old(name, days)

        def old(name: str, days: int) -> None:
            when = time.time() - days * 86400
            os.utime(out / name, (when, when))

        make("code-old-key-first.tar.gz", ["./.env.production", *many], 30)
        make("code-old-key-last.tar.gz", [*many, "./.env.production"], 30)
        make("code-old-clean.tar.gz", ["./.env.example", *many], 30)
        make("code-new-clean.tar.gz", many[:3], 1)
        whole = (out / "code-old-key-last.tar.gz").read_bytes()
        (out / "code-old-damaged.tar.gz").write_bytes(whole[: len(whole) // 2])
        for name, days in (("code-old-damaged.tar.gz", 30), ("env-20261201-030000.production", 30), ("data-old.tar.gz", 30),
                           ("bosly-db-old.sql.gz", 30), ("keep-dev-mid.db", 30), ("keep-dev-old.db", 90), ("bosly-db-new.sql.gz", 1)):
            if not (out / name).exists():
                (out / name).write_text("x\n")
            old(name, days)
        r = run_step(step(text, r"# 6\. Keep the last", r"^echo .*Full backup complete"), base, base, out)
        left = {p.name for p in out.iterdir()}
        want = {"code-old-key-first.tar.gz", "code-old-key-last.tar.gz", "code-old-damaged.tar.gz", "code-new-clean.tar.gz",
                "env-20261201-030000.production", "keep-dev-mid.db", "bosly-db-new.sql.gz"}
        check("6. nothing that may hold a key is deleted", r.returncode == 0 and want <= left, [sorted(want - left), r.stderr[-300:]])
        check("6. the other old ones go", left <= want, sorted(left - want))
        check("6. the log says how many are held", "NOTE: 4 old backup(s)" in r.stdout, r.stdout[-300:])


def locked(text: str) -> None:
    with tempfile.TemporaryDirectory(prefix="backup-locked-") as t:
        base = Path(t)
        home, data, out, keys, bin_ = base / "home", base / "data", base / "full", base / "keys", base / "bin"
        memory = data / "copilot-knowledge" / "bosly-gov" / "memory.json"
        for d in (home / "bosly-1.0", data / "uploads", memory.parent, out, keys, bin_):
            d.mkdir(parents=True)
        keys.chmod(0o700)
        (home / "bosly-1.0" / "a.ts").write_text("x\n")
        (data / "uploads" / "a.txt").write_text("MADEUP-CLIENT\n")
        memory.write_text("[]")
        rows = "".join(f"MADEUP-ROW {i} {os.urandom(8).hex()}\n" for i in range(400))
        END = "\n--\n-- PostgreSQL database dump complete\n--\n"

        def dump(body: str, code: int = 0) -> None:
            (base / "dump.sql").write_text(body)
            (bin_ / "pg_dump").write_text(f"#!/bin/bash\ncat {base}/dump.sql\nexit {code}\n")
            (bin_ / "pg_dump").chmod(0o755)

        blocks = locking(text) + step(text, r"NO_ENV=", r"^# 3\. Secrets") + step(text, r"# 4\. Backup database", r"^# 5\. Keep")

        def run() -> tuple:
            for p in out.iterdir():
                shutil.rmtree(p) if p.is_dir() else p.unlink()
            r = run_step(f'PATH="{bin_}:$PATH"\n' + blocks, home, data, out)
            return r, {re.sub(r"-2027.*?(?=\.)", "", p.name): p for p in out.iterdir()}

        dump(rows + END)
        r, made = run()
        check("7. no key: a backup is still made, and the log says it is not locked",
              r.returncode == 0 and {"bosly-db.sql.gz", "data.tar.gz"} <= set(made) and r.stdout.count("is not locked") == 2, [sorted(made), r.stderr[-300:]])
        g = ["gpg", "--homedir", str(keys), "--batch", "--quiet", "--pinentry-mode", "loopback", "--passphrase", ""]
        subprocess.run(g + ["--quick-gen-key", "Backup test <test@example.invalid>", "future-default", "default", "1d"], check=True, capture_output=True, timeout=120)
        pub = home / ".config" / "bosly-backup" / "backup-key.asc"
        pub.parent.mkdir(parents=True)
        pub.write_bytes(subprocess.run(g + ["--armor", "--export"], check=True, capture_output=True).stdout)
        r, made = run()
        check("7. with a key: database and data locked, nothing readable or half-made beside them",
              r.returncode == 0 and set(made) == {"code.tar.gz", "corpus.tar.gz", "data.tar.gz.gpg", "bosly-db.sql.gz.gpg"}, [sorted(made), r.stderr[-300:]])
        check("7. only their owner can read them", all((made[n].stat().st_mode & 0o077) == 0 for n in made if n.endswith(".gpg")))

        def opened(name: str) -> bytes:
            import gzip
            return gzip.decompress(subprocess.run(g + ["--decrypt", str(made[name])], capture_output=True, timeout=60).stdout)

        ok = "bosly-db.sql.gz.gpg" in made and "data.tar.gz.gpg" in made
        check("7. the private key opens them, to the same", ok and opened("bosly-db.sql.gz.gpg").decode() == rows + END and b"MADEUP-CLIENT" in opened("data.tar.gz.gpg"))
        check("7. Gov's memory, unlocked, holds nothing else", "corpus.tar.gz" in made and [n for n in names_in(made["corpus.tar.gz"])] == ["./copilot-knowledge/bosly-gov/memory.json"])
        none = lambda m: not any(n.startswith("bosly-db") or "making" in n for n in m)
        for what, body, code in (("failed half way", rows, 1), ("cut short", rows, 0), ("empty", "", 0)):
            dump(body, code)
            r, made = run()
            check(f"7. a dump that {what}: FAIL, and nothing is called a backup" if code else f"7. a dump that is {what}: FAIL, and nothing is called a backup", r.returncode == 1 and "FAIL: database dump" in r.stderr and none(made), [sorted(made), r.stderr[-200:]])
        dump(rows + END)
        pub.write_text("not a key\n")
        r, made = run()
        check("7. a broken key: FAIL, exit 1, nothing readable left", r.returncode == 1 and "FAIL: locking" in r.stderr and not any(n.startswith(("data", "bosly-db", ".making")) for n in made), [sorted(made), r.stderr[-200:]])


def main() -> int:
    print("\nInvariant: Keep's backups are safe and restore-tested; no secret in the clear\n" + "-" * 60)

    r = subprocess.run([sys.executable, str(ROOT / "scripts" / "backup_keep.py"), "--selftest"], capture_output=True, text=True, timeout=300)
    check("1. backup_keep.py selftest passes", r.returncode == 0 and "SUMMARY: PASS" in r.stdout, r.stdout[-400:] + r.stderr[-200:])

    text = SCRIPT.read_text(encoding="utf-8")
    lines = code_lines(text)
    check("2. no failure is hidden: no '|| true'", not any("|| true" in l for l in lines), [l for l in lines if "|| true" in l])
    check("2. no .env file is copied", not any(re.search(r"\b(cp|rsync|cat|tar)\b.*\.env", l) for l in lines), [l for l in lines if ".env" in l and "gpg" not in l and "for secret" not in l])
    check("2. Keep's database is not copied with cp", not any(re.search(r"\bcp\b.*\.db\b", l) for l in lines))
    check("2. the Keep backup runs, and a failure stops the script",
          re.search(r"^if ! python3 \S*backup_keep\.py; then\n\s+echo .*FAIL: Keep backup.*\n\s+exit 1", text, re.M) is not None)
    check("2. it comes after the customer database dump, so it cannot stop that one",
          text.find("backup_keep.py") > text.find("pg_dump -d bosly"))

    block = secrets_block(text)
    check("3. the secrets step is there", "gpg" in block and "--encrypt" in block and "--recipient-file" in block)
    gpg = shutil.which("gpg")
    if gpg is None:
        check("3. gpg is installed", False)
    else:
        with tempfile.TemporaryDirectory(prefix="backup-secrets-") as t:
            base = Path(t)
            home, out, keys = base / "home", base / "full", base / "keys"
            for d in (home / "bosly-1.0", home / "bosly-keep", home / "bosly-gov", out, keys):
                d.mkdir(parents=True)
            keys.chmod(0o700)
            secret = "IBKR_FLEX_TOKEN=made-up-not-real-123\n"
            (home / "bosly-keep" / ".env").write_text(secret)
            (home / "bosly-1.0" / ".env.production").write_text("DATABASE_URL=made-up\n")
            # q212: every .env file, not three named ones; never an example or a package's.
            # One of them is a link to a file kept elsewhere.
            (base / "elsewhere").write_text("DATABASE_URL=made-up\n")
            (home / "bosly-1.0" / ".env").symlink_to(base / "elsewhere")
            (home / "bosly-1.0" / ".env.example").write_text("DATABASE_URL=\n")
            (home / "bosly-1.0" / "node_modules").mkdir()
            (home / "bosly-1.0" / "node_modules" / ".env").write_text("x\n")

            # No key: nothing copied, and said.
            r = run_secrets(block, home, out)
            check("3. no key: nothing copied, and the log says so",
                  r.returncode == 0 and "NOTE: .env files not backed up" in r.stdout and not any(out.iterdir()), r.stdout + r.stderr)

            g = ["gpg", "--homedir", str(keys), "--batch", "--quiet", "--pinentry-mode", "loopback", "--passphrase", ""]
            subprocess.run(g + ["--quick-gen-key", "Backup test <test@example.invalid>", "future-default", "default", "1d"], check=True, capture_output=True, timeout=120)
            pub = home / ".config" / "bosly-backup" / "backup-key.asc"
            pub.parent.mkdir(parents=True)
            pub.write_bytes(subprocess.run(g + ["--armor", "--export"], check=True, capture_output=True).stdout)
            r = run_secrets(block, home, out)
            made = sorted(p.name for p in out.iterdir())
            check("3. with a key: each .env encrypted, nothing else",
                  r.returncode == 0 and made == ["secrets-bosly-1.0_.env-20270101-030000.gpg", "secrets-bosly-1.0_.env.production-20270101-030000.gpg", "secrets-bosly-keep_.env-20270101-030000.gpg"], [made, r.stderr[-300:]])
            enc = out / "secrets-bosly-keep_.env-20270101-030000.gpg"
            check("3. the token is not in it in the clear", enc.exists() and b"made-up-not-real-123" not in enc.read_bytes())
            check("3. readable by its owner only", enc.exists() and (enc.stat().st_mode & 0o077) == 0)
            back = subprocess.run(g + ["--decrypt", str(enc)], capture_output=True, timeout=60)
            check("3. it decrypts, with the private key, to the same", back.returncode == 0 and back.stdout.decode() == secret)
            # A key that is not a key: fails loudly, leaves nothing.
            pub.write_text("not a key\n")
            for p in out.iterdir():
                p.unlink()
            r = run_secrets(block, home, out)
            check("3. a broken key: FAIL, exit 1, nothing left", r.returncode == 1 and "FAIL: encrypting" in r.stderr and not any(out.iterdir()), [r.returncode, r.stderr[-200:]])

    check("4. Keep's databases kept 60 days, the rest 7",
          re.search(r"^find \"\$BACKUP_DIR\" -type f ! -name 'keep-\*\.db' ! -name 'code-\*\.tar\.gz' ! -name 'env-\*' -mtime \+7 -delete$", text, re.M) is not None
          and re.search(r"^find \"\$BACKUP_DIR\" -type f -name 'keep-\*\.db' -mtime \+60 -delete$", text, re.M) is not None)

    archives(text)
    clean_up(text)
    if gpg is not None:
        locked(text)

    print(f"SUMMARY: {'PASS' if not failed else str(failed) + ' FAILED'}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
