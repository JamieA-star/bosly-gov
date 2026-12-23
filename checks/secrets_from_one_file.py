#!/usr/bin/env python3
"""Gov's secrets come from its .env, and pm2 is given none (q228).

pm2 kept its own copy of every secret, which won over the file: a revoked key
stayed in use after the file was changed (ops.env_one_source).

  1. ecosystem.config.cjs reads no file and passes no environment.
  2. start-gov.sh, run for real on a made-up folder: the file wins over an
     older value in the environment, values arrive as written, nothing in
     them is run, none is printed, and it does not start without the file.
"""
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
failed = 0


def check(name: str, ok: bool, detail="") -> None:
    global failed
    print(("  PASS: " if ok else "  FAIL: ") + name + (f" ({detail})" if detail and not ok else ""))
    failed += not ok


def main() -> int:
    print("\nInvariant: Gov's secrets come from one file, and pm2 is given none\n" + "-" * 60)
    eco = "\n".join(l for l in (ROOT / "ecosystem.config.cjs").read_text(encoding="utf-8").splitlines() if not l.strip().startswith("//"))
    check("1. pm2 is given no environment and the config reads no file", not re.search(r"\benv\b|readFile|require\(", eco), eco)
    check("1. it starts scripts/start-gov.sh", "scripts/start-gov.sh" in eco)
    with tempfile.TemporaryDirectory(prefix="one-file-") as t:
        base = Path(t)
        (base / "bin").mkdir()
        fake = base / "bin" / "python3"
        fake.write_text('#!/bin/bash\nenv -0 > "$OUT"\n')
        fake.chmod(0o755)
        out = base / "out"
        env = {"PATH": f"{base / 'bin'}:{os.environ.get('PATH', '/usr/bin:/bin')}", "GOV_APP_DIR": t, "OUT": str(out), "KEY_A": "old-revoked"}

        def run():
            return subprocess.run(["bash", str(ROOT / "scripts" / "start-gov.sh")], env=env, capture_output=True, text=True, timeout=30)

        r = run()
        check("2. it does not start without the file", r.returncode == 1 and not out.exists())
        (base / ".env").write_text("# KEY_A=wrong\nKEY_A=new-value\nQ=\"a b=c#d\"\nD=$HOME`touch ran`$(touch ran)")
        r = run()
        got = dict(kv.split("=", 1) for kv in out.read_text().split("\0") if "=" in kv) if out.exists() else {}
        check("2. the file wins over the environment", got.get("KEY_A") == "new-value")
        check("2. values arrive as written, and nothing in them is run",
              got.get("Q") == "a b=c#d" and got.get("D") == "$HOME`touch ran`$(touch ran)" and not (base / "ran").exists())
        check("2. no value is printed", "new-value" not in r.stdout + r.stderr and "3 settings" in r.stdout)
    print(f"SUMMARY: {'PASS' if not failed else str(failed) + ' FAILED'}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
