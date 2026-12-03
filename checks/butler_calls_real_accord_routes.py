#!/usr/bin/env python3
"""
Check: every Accord URL the butler's code calls is a real Accord route,
and the removed answer_cache tool stays gone.

Jamie, 3 Dec 2026 (gov.executive_cache_route, accord.ai_small_findings):
the butler's answer_cache tool called http://localhost:3100/api/executive/cache
on every message. Accord deleted that route long ago, so every call was
a miss that cost a round trip, and nothing said so. The tool was removed.

Checks, over routers/*.py, server.py and scripts/*.py (comments and
docstrings removed; checks/ is left out, it has its own probes):
  1. Every "localhost:3100/api/..." or "127.0.0.1:3100/api/..." in the
     code is a route file under ACCORD_ROOT/app/api (a [param] folder
     matches any one segment).
  2. No tool named answer_cache in TOOLS' source, and the prompt does
     not tell the butler to call it.
  3. ACCORD_ROOT must be readable: if it is not, the check fails. It
     never passes by checking nothing.

ACCORD_ROOT: env, default /home/bosly_accord/bosly-1.0.

Exit 0 if all hold, 1 otherwise.

Run:
    python3 checks/butler_calls_real_accord_routes.py
"""

import os
import re
import sys
from pathlib import Path

GOV = Path(__file__).resolve().parents[1]
ACCORD = Path(os.environ.get("ACCORD_ROOT", "/home/bosly_accord/bosly-1.0"))
URL = re.compile(r"(?:localhost|127\.0\.0\.1):3100(/api/[A-Za-z0-9_\-/]+)")


def code(s: str) -> str:
    s = re.sub(r'"""[\s\S]*?"""', "", s)
    s = re.sub(r"'''[\s\S]*?'''", "", s)
    return re.sub(r"(?m)^\s*#.*$", "", s)


def route_exists(api_path: str) -> bool:
    segs = [p for p in api_path.strip("/").split("/") if p][1:]  # drop "api"
    def walk(base: Path, rest):
        if not rest:
            return (base / "route.ts").exists() or (base / "route.js").exists()
        if not base.is_dir():
            return False
        if (base / rest[0]).is_dir() and walk(base / rest[0], rest[1:]):
            return True
        return any(d.is_dir() and d.name.startswith("[") and walk(d, rest[1:]) for d in base.iterdir())
    return walk(ACCORD / "app" / "api", segs)


def main() -> int:
    print("Invariant: the butler calls only real Accord routes")
    bad = []
    try:
        if not (ACCORD / "app" / "api").is_dir():
            print(f"  FAIL: {ACCORD}/app/api cannot be read; nothing was checked")
            print("SUMMARY: FAIL")
            return 1
    except PermissionError:
        print(f"  FAIL: {ACCORD} cannot be read; nothing was checked")
        print("SUMMARY: FAIL")
        return 1
    files = sorted((GOV / "routers").glob("*.py")) + [GOV / "server.py"] + sorted((GOV / "scripts").glob("*.py"))
    seen = 0
    for f in files:
        if not f.exists():
            continue
        for m in URL.finditer(code(f.read_text(encoding="utf-8"))):
            seen += 1
            if not route_exists(m.group(1)):
                bad.append(f"{f.relative_to(GOV)} calls {m.group(1)}, which Accord does not have")
    tools = code((GOV / "routers" / "tools.py").read_text(encoding="utf-8"))
    if re.search(r"[\"']name[\"']\s*:\s*[\"']answer_cache[\"']|def\s+answer_cache\s*\(", tools):
        bad.append("routers/tools.py still defines the answer_cache tool")
    prompt = GOV / "tools_prompt.txt"
    if prompt.exists() and re.search(r"\banswer_cache\s*\(", prompt.read_text(encoding="utf-8")):
        bad.append("tools_prompt.txt still tells the butler to call answer_cache")
    print(f"  {seen} Accord URL(s) in the butler's code")
    for b in bad:
        print("  FAIL: " + b)
    if bad:
        print(f"SUMMARY: FAIL ({len(bad)})")
        return 1
    print("SUMMARY: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
