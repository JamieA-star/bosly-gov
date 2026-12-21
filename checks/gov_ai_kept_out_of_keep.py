#!/usr/bin/env python3
"""Gov's AI cannot read, write, run or reach Bosly Keep (q158).

KEEP-AUDIT worst thing 3 and section 7: the AI could read Keep's folder (the
README has balances; a database under 400KB came back whole), propose writes
there, and run Keep's tests, which run code as the server user next to Keep.
Before a broker token goes into Keep's .env, all of it must be shut.

Runs the real tools on made-up paths, with pending writes in a temporary
folder. Nothing real is read or written.

  1. Reading: every way to name a Keep file is refused, .env and the database
     included, and so is any database file in Accord or Gov.
  2. Writing: refused before anything waits for Jamie, and refused even with
     an approval.
  3. Running: Keep's checks are refused to the AI, and nothing runs.
  4. Chat file reads for a Keep project read nothing.
  5. The code map and the tool list do not offer Keep.
  6. No AI-facing code names Keep's folder or port.
  7. Gov's secrets check looks for the broker token and Keep's sign-in secrets.

Run:
    python3 checks/gov_ai_kept_out_of_keep.py
"""
import os
import re
import sys
import tempfile
from pathlib import Path

os.environ.pop("BOSLY_IN_A_CHECK", None)
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import lib.ai_log as ai_log
import lib.keep_fence as fence
import routers.code_map as cm
import routers.consent_store as store
import routers.file_access_router as far
import routers.tools as tools

failed = 0


def check(name: str, ok: bool, detail="") -> None:
    global failed
    print(("  PASS: " if ok else "  FAIL: ") + name + (f" ({detail})" if detail and not ok else ""))
    failed += not ok


def main() -> int:
    tmp = tempfile.TemporaryDirectory(prefix="keep-fence-")
    base = Path(tmp.name)
    store.PENDING_DIR, store.LOCK_FLAG = base / "pending", base / "lock"
    ai_log.REPORTS_ROOT = base / "reports"
    K = str(fence.KEEP_ROOT)
    print("\nInvariant: Gov's AI cannot read, write, run or reach Keep\n" + "-" * 56)

    # 1
    names = ["bosly-keep/README.md", "bosly-keep/prisma/dev.db", "bosly-keep/.env", "bosly-keep/lib/trading-engine.ts",
             K + "/README.md", K + "/prisma/dev.db", K + "/../bosly-keep/README.md", "bosly-gov/../bosly-keep/README.md"]
    let = [n for n in names if tools._resolve_safe(n) is not None]
    check(f"1. {len(names)} ways to name a Keep file: none resolves", let == [], let)
    reads = [tools.dispatch("read_file", {"path": n}) for n in names[:5]] + [tools.dispatch("grep_file", {"path": n, "pattern": "."}) for n in names[:5]]
    check("1. read_file and grep_file refuse them", not any(r.get("ok") for r in reads), [r for r in reads if r.get("ok")][:1])
    dbs = ["bosly-gov/things.db", "bosly-1.0/prisma/dev.db", "bosly-gov/data/x.sqlite3", "bosly-1.0/x.db-wal"]
    check("1. database files in Accord and Gov: refused", all(tools._resolve_safe(n) is None for n in dbs), [n for n in dbs if tools._resolve_safe(n)])
    check("1. Keep is not one of the AI's repos", "bosly-keep" not in tools.REPOS)

    # 2
    w = [tools.dispatch("write_file", {"path": n, "content": "x\n"}) for n in ("bosly-keep/docs/note.md", K + "/README.md", "bosly-keep/lib/a.ts")]
    p = tools.dispatch("patch_file", {"path": "bosly-keep/README.md", "anchor": "a", "replacement": "b"})
    check("2. writes and patches into Keep: refused, nothing waiting", not any(x.get("ok") or x.get("waiting") for x in w + [p]) and store.list_writes() == [], w + [p])
    check("2. even with an approval, never written there", bool(store.never_writable(Path(K + "/docs/note.md"))) and bool(store.never_writable(Path(K + "/README.md"))))
    check("2. Keep is not a write root", all("bosly-keep" not in str(r) for r in store.ALLOWED_WRITE_ROOTS))

    # 3
    ran = base / "ran"
    man = base / "checks.yml"
    man.write_text("projects:\n  keep:\n    root: " + K + "\n    tiers:\n      fast:\n"
                   "        - id: keep.invariants\n          command: touch " + str(ran) + "\n"
                   "        - id: gov.sneaky\n          command: cd " + K + " && touch " + str(ran) + "\n", encoding="utf-8")
    old_manifest, tools.MANIFEST = tools.MANIFEST, man
    try:
        r1 = tools.dispatch("run_check", {"check_id": "keep.invariants"})
        r2 = tools.dispatch("run_check", {"check_id": "gov.sneaky"})
    finally:
        tools.MANIFEST = old_manifest
    check("3. Keep's checks refused to the AI, and nothing ran", not r1.get("ok") and not r2.get("ok") and "q158" in str(r1) + str(r2) and not ran.exists(), [r1, r2])

    # 4
    far.set_repo_root("bosly-keep")
    root = far.get_repo_root()
    lines = far.read_file_lines("README.md", 1, 5)
    found = far.search_files_glob("*", 10)
    far.set_repo_root("bosly-accord")
    check("4. a Keep chat reads no files", "bosly-keep" not in str(root) and not root.exists() and not lines.get("ok", False)
          and not (found.get("results") or found.get("matches") or found.get("files")), [str(root), lines, found])
    check("4. Keep is not one of the chat's repos", "bosly-keep" not in far.PROJECT_REPO_ROOTS)

    # 5
    check("5. the code map does not map Keep", "bosly-keep" not in cm.REPOS)
    enum_text = str([t for t in tools.TOOLS if t.get("name") == "code_map"])
    check("5. the code_map tool does not offer Keep", "bosly-keep" not in enum_text)

    # 6
    texts = {f: f.read_text(encoding="utf-8") for f in list((ROOT / "routers").glob("*.py")) + list((ROOT / "lib").glob("*.py")) + [ROOT / "server.py"]}
    bad = [str(f.relative_to(ROOT)) for f, t in texts.items() if f.name != "keep_fence.py" and (K in t or re.search(r"(localhost|127\.0\.0\.1):3101|\b3101\b", t))]
    check("6. no AI-facing code names Keep's folder or port", bad == [], bad)

    # 7
    sec = (ROOT / "checks" / "secrets_audit.py").read_text(encoding="utf-8")
    check("7. the secrets check looks for IBKR_FLEX_TOKEN and Keep's sign-in secrets",
          all(k in sec for k in ("IBKR_FLEX_TOKEN=", "KEEP_SESSION_SECRET=", "KEEP_TOTP_SECRET=", "KEEP_PASSWORD_HASH=")))

    print(f"\nSUMMARY: {'PASS' if not failed else str(failed) + ' FAILED'}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
