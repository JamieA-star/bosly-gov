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
"""
import re
import shutil
import subprocess
import sys
import tempfile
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
    body = block.replace("/home/bosly_accord/", str(home) + "/")
    script = f'set -uo pipefail\nBACKUP_DIR="{backup_dir}"\nDATE=20270101-030000\n{body}\necho END\n'
    return subprocess.run(["bash", "-c", script], capture_output=True, text=True, timeout=120)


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
                  r.returncode == 0 and made == ["secrets-bosly-1.0_.env.production-20270101-030000.gpg", "secrets-bosly-keep_.env-20270101-030000.gpg"], [made, r.stderr[-300:]])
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
          re.search(r"^find \"\$BACKUP_DIR\" -type f ! -name 'keep-\*\.db' -mtime \+7 -delete$", text, re.M) is not None
          and re.search(r"^find \"\$BACKUP_DIR\" -type f -name 'keep-\*\.db' -mtime \+60 -delete$", text, re.M) is not None)

    print(f"SUMMARY: {'PASS' if not failed else str(failed) + ' FAILED'}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
