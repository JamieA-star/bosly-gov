#!/usr/bin/env python3
"""bosly-lockdown stops Bosly, and never says so when it did not (q137).

Until 17 Dec 2026 it printed "SMTP send: BLOCKED, database writes: BLOCKED"
and blocked nothing.

Runs a copy of the real script with stand-ins for pm2 and curl.
"""
import getpass
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "bin/bosly-lockdown"
sys.path.insert(0, str(ROOT))
import routers.consent_store as store
import runners.watch_jobs as watch

failed = 0


def check(name: str, ok: bool, detail="") -> None:
    global failed
    print(("  PASS: " if ok else "  FAIL: ") + name + (f" ({detail})" if detail and not ok else ""))
    failed += not ok


def main() -> int:
    tmp = tempfile.TemporaryDirectory(prefix="lock-")
    b = Path(tmp.name)
    (b / "bin").mkdir()
    src = SCRIPT.read_text(encoding="utf-8")
    flag_line = re.search(r"^FLAG=(\S+)$", src, re.M)
    for name, value in (("OWNER", getpass.getuser()), ("FLAG", b / "flag"), ("LOG", b / "log")):
        src, n = re.subn(rf"^{name}=.*$", f"{name}={value}", src, flags=re.M)
        assert n == 1, name
    (b / "lock").write_text(src.replace("sleep 1", "sleep 0"))
    # The app answers while the file "up" is there.
    (b / "bin/pm2").write_text(f'#!/bin/bash\necho "$*" >> {b}/calls\n[ -e {b}/pm2bad ] && exit 1\ncase "$1" in stop) rm -f {b}/up;; start) [ -e {b}/sick ] || touch {b}/up;; esac\n')
    (b / "bin/curl").write_text(f'#!/bin/bash\n[ -e {b}/up ] || exit 7\n[[ "$*" == *"-o /dev/null"* ]] || echo \'{{"status":"pass"}}\'\n')
    for f in (b / "bin").iterdir(): f.chmod(0o755)
    up, flag, calls = b / "up", b / "flag", b / "calls"

    def run(*args):
        calls.write_text("")
        r = subprocess.run(["bash", str(b / "lock"), *args], capture_output=True, text=True, env={**os.environ, "PATH": f"{b}/bin:/usr/bin:/bin"})
        return r.returncode, r.stdout, calls.read_text().split("\n")[:-1]

    print("\nInvariant: bosly-lockdown does what it says\n" + "-" * 52)
    up.touch()
    code, out, did = run()
    check("it stops Bosly, and keeps it stopped after a restart of the server", code == 0 and not up.exists() and flag.exists() and did == ["stop bosly", "save"] and out.startswith("LOCKED."), (code, out, did))
    check("it says how to undo it, and what still runs", "--unlock" in out and "Still running" in out)
    check("pressed twice: still locked", run()[0] == 0 and flag.exists())
    (b / "sick").touch()
    code, out, did = run("--unlock")
    check("unlocked but not well: says so, and does not save that", code == 1 and "NOT RUNNING YET" in out and "save" not in did, (code, out, did))
    (b / "sick").unlink()
    code, out, did = run("--unlock")
    check("unlock: runs again, lock file gone", code == 0 and up.exists() and not flag.exists() and did == ["start bosly", "save"], (code, out, did))
    (b / "pm2bad").touch()
    code, out, did = run()
    check("it could not stop Bosly: says NOT LOCKED, and fails", code == 1 and out.startswith("NOT LOCKED") and "LOCKED. Bosly is stopped" not in out, (code, out))
    check("a wrong word does nothing", run("--unlok")[0] == 2 and run("--unlok")[2] == [])
    same = flag_line.group(1)
    guard = Path("/home/bosly_accord/bosly-1.0/scripts/deploy-guard.sh").read_text(encoding="utf-8")
    check("one lock file: Gov's approvals, the watch and Accord's deploy all read it", same == str(store.LOCK_FLAG) == str(watch.LOCK_FLAG) and f":-{same}}}" in guard, same)
    check("it can be run", os.access(SCRIPT, os.X_OK))
    tmp.cleanup()
    print(f"SUMMARY: {'PASS' if not failed else str(failed) + ' FAILED'}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
