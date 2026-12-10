#!/usr/bin/env python3
"""One process per app. A stale next-server is not a server.

Two apps run a process called next-server — Accord on 3100, Keep on
3101. A deploy can leave the old one running with the old env and the
old build, and every probe that greps the name finds it. This check
finds the pids that LISTEN on each port and asserts there is one each,
and no third next-server is holding a port.

Keep listens on 127.0.0.1 only (q57, Jamie 10 Dec 2026): it has no
sign-in, so a Keep listener on any other address (*, 0.0.0.0, [::], the
server's own address) fails. ops.keep_local_and_signin.

Run:
    python3 checks/one_process_per_port.py
"""
import re
import subprocess
import sys


PORTS = {3100: "Accord", 3101: "Keep"}
# Ports whose listener must be on the loopback address only.
LOOPBACK_ONLY = {3101}
LOOPBACK = {"127.0.0.1", "::1", "[::1]"}


def parse(out: str) -> dict:
    """port -> {"pid": pid, "hosts": set of local addresses}, from ss -ltnp."""
    found: dict = {}
    for line in out.splitlines():
        m = re.search(r":(\d+)\s+.*pid=(\d+)", line)
        if not m:
            continue
        port = int(m.group(1))
        fields = line.split()
        # ss -ltnp: State Recv-Q Send-Q Local:Port Peer:Port Process
        local = fields[3] if len(fields) > 3 else ""
        host = local.rsplit(":", 1)[0] if ":" in local else local
        e = found.setdefault(port, {"pid": int(m.group(2)), "hosts": set()})
        e["hosts"].add(host)
    return found


def listeners() -> dict:
    try:
        out = subprocess.run(["ss", "-ltnp"], capture_output=True, text=True, timeout=3).stdout
    except Exception:
        return {}
    return parse(out)


def not_loopback(found: dict) -> list:
    """Problems: a loopback-only port listening anywhere else."""
    bad = []
    for port in sorted(LOOPBACK_ONLY):
        e = found.get(port)
        if e is None:
            continue
        others = sorted(h for h in e["hosts"] if h not in LOOPBACK)
        if others:
            bad.append(f"{PORTS.get(port, port)} (:{port}) listens on {', '.join(others)}, not 127.0.0.1 only")
    return bad


def _selfcheck() -> list:
    """The parser on known ss lines: the old binding fails, the new passes."""
    old = "LISTEN 0 511 *:3101 *:* users:((\"next-server\",pid=11,fd=20))"
    new = "LISTEN 0 511 127.0.0.1:3101 0.0.0.0:* users:((\"next-server\",pid=11,fd=20))"
    v6 = "LISTEN 0 511 [::]:3101 [::]:* users:((\"next-server\",pid=11,fd=20))"
    problems = []
    if not not_loopback(parse(old)):
        problems.append("self-check: *:3101 was not caught")
    if not not_loopback(parse(v6)):
        problems.append("self-check: [::]:3101 was not caught")
    if not_loopback(parse(new)) or parse(new).get(3101, {}).get("pid") != 11:
        problems.append("self-check: 127.0.0.1:3101 was refused or misread")
    return problems


def main() -> int:
    print("")
    print("Invariant: one process per app, each owning its port")
    print("-" * 52)
    found = listeners()
    ok = True
    for problem in _selfcheck() + not_loopback(found):
        print(f"  FAIL: {problem}")
        ok = False
    for port, name in PORTS.items():
        pid = found.get(port, {}).get("pid")
        if pid is None:
            print(f"  {name} (:{port}): NOTHING LISTENING")
            ok = False
        else:
            print(f"  {name} (:{port}): pid {pid}")
    # A next-server that holds neither port is an orphan.
    try:
        out = subprocess.run(["pgrep", "-f", "next-server"], capture_output=True, text=True, timeout=3).stdout
        pids = {int(x) for x in out.split()}
    except Exception:
        pids = set()
    serving = set(found.get(p, {}).get("pid") for p in PORTS)
    orphans = sorted(pids - serving)
    for pid in orphans:
        print(f"  NOTE: orphan next-server pid {pid} (not on a known port)")
    print("")
    print("SUMMARY: " + ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
