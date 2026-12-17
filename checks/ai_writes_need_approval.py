#!/usr/bin/env python3
"""The AI cannot write a file or run new code unless Jamie said yes (q132).

Runs the real tools, the real runner and Gov's real web server, on three
small made-up repos in a temporary folder. Nothing real is touched.

  1. An unapproved write changes nothing, and the model never gets the token.
  2. An approval writes exactly what was shown, once. Denied, expired, wrong,
     or changed since: nothing.
  3. Folders whose files are run: refused, with an approval too.
  4. A test file the AI wrote is not run: new, changed, or hidden by
     .gitignore. Committed, it is.
  5. Every attempt is in the Gov report; what cannot be recorded is refused.
  6. Reading: .env stays shut to every tool.
  7. Only Gov's own page can see or approve.

Run:
    python3 checks/ai_writes_need_approval.py
"""
import http.client
import json
import os
import subprocess
import sys
import tempfile
import threading
from http.server import ThreadingHTTPServer
from pathlib import Path

# The runner marks what a check does as "by check", and the report then leaves
# it out. Here the attempts stand for the AI's own, in a temporary folder: with
# the mark on, step 5 failed under the runner and passed by hand (17 Dec 2026).
os.environ.pop("BOSLY_IN_A_CHECK", None)

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import lib.ai_log as ai_log
import routers.consent_store as store
import routers.tools as tools
import runners.run_checks as runner
import server

failed = 0


def check(name: str, ok: bool, detail="") -> None:
    global failed
    print(("  PASS: " if ok else "  FAIL: ") + name + (f" ({detail})" if detail and not ok else ""))
    failed += not ok


def git(repo: Path, *args: str) -> None:
    subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false", *args],
                   check=True, capture_output=True)


def put(p: Path, text: str) -> Path:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")
    return p


def main() -> int:
    tmp = tempfile.TemporaryDirectory(prefix="ai-gate-")
    base = Path(tmp.name).resolve()
    accord, keep, gov = repos = [base / n for n in ("bosly-1.0", "bosly-keep", "bosly-gov")]
    ran = base / "ran"
    put(accord / "app/page.ts", "export const price = 25;\n")
    put(accord / ".gitignore", "hidden-*\n.env*\n")
    put(accord / ".env.production", "SECRET=abc\n")
    put(accord / "tests/invariants/a.sh", "true\n")
    put(keep / "README.md", "keep\n")
    put(gov / "manifests/checks.yml", "projects:\n  accord:\n    root: " + str(accord) + "\n    tiers:\n      fast:\n"
        "        - id: accord.t\n          command: for f in tests/invariants/*.sh; do sh $f; done\n")
    put(gov / "routers/x.py", "x = 1\n")
    for r in repos:
        git(r, "init", "-q"); git(r, "add", "-A"); git(r, "commit", "-qm", "base")

    store.PENDING_DIR, store.LOCK_FLAG = base / "pending", base / "lock"
    store.ALLOWED_WRITE_ROOTS = repos
    ai_log.REPORTS_ROOT = runner.REPORTS_ROOT = base / "reports"
    runner.GOV_ROOT = gov
    tools.REPOS = {r.name: r for r in repos}
    tools.MANIFEST = gov / "manifests/checks.yml"
    page = accord / "app/page.ts"
    write = lambda path, text="x\n": tools.dispatch("write_file", {"path": path, "content": text})
    patch = lambda a="25", b="30": tools.dispatch("patch_file", {"path": "bosly-1.0/app/page.ts", "anchor": a, "replacement": b})
    run = lambda: tools.dispatch("run_check", {"check_id": "accord.t"})
    log = lambda: [(r["kind"], r["outcome"]) for r in ai_log.attempts_since(1)]

    print("\nInvariant: the AI writes and runs nothing Jamie has not approved\n" + "-" * 52)

    # 1
    r = patch()
    w = store.list_writes()
    check("1. an unapproved change writes nothing", not r["ok"] and page.read_text() == "export const price = 25;\n" and len(w) == 1, r)
    check("1. the diff is the exact change", "-export const price = 25;\n+export const price = 30;" in w[0]["diff"], w[0]["diff"])
    n = write("bosly-1.0/app/new.ts")
    check("1. an unapproved new file does not exist", not n["ok"] and not (accord / "app/new.ts").exists() and len(store.list_writes()) == 2)
    check("1. the model is told to wait, and never gets a token", store.WAITING in r["error"] and not any(x["token"] in json.dumps([r, n]) for x in store.list_writes()))
    patch()
    check("1. asked twice, shown once", len(store.list_writes()) == 2)

    # 2
    w, new = store.list_writes()
    check("2. a wrong token: nothing", not store.approve_write(w["id"], "x", w["diff_sha"])["ok"] and "25" in page.read_text())
    got = []
    ts = [threading.Thread(target=lambda: got.append(store.approve_write(w["id"], w["token"], w["diff_sha"])["ok"])) for _ in range(8)]
    [t.start() for t in ts]; [t.join() for t in ts]
    check("2. approved 8 times at once: written once", sorted(got) == [False] * 7 + [True] and page.read_text() == "export const price = 30;\n", got)
    check("2. the same approval again: nothing", not store.approve_write(w["id"], w["token"], w["diff_sha"])["ok"])
    check("2. denied: never written", store.deny_write(new["id"], new["token"])["ok"] and not store.approve_write(new["id"], new["token"], new["diff_sha"])["ok"] and not (accord / "app/new.ts").exists())
    patch("30", "31"); w = store.list_writes()[0]
    check("2. a different diff on the page: nothing", not store.approve_write(w["id"], w["token"], "0" * 64)["ok"] and "30" in page.read_text())
    patch("30", "31"); w = store.list_writes()[0]; put(page, "export const price = 30; // Jamie\n")
    check("2. the file changed since: nothing", not store.approve_write(w["id"], w["token"], w["diff_sha"])["ok"] and "Jamie" in page.read_text())
    ttl, store.WRITE_TTL_MINUTES = store.WRITE_TTL_MINUTES, -1
    patch("30", "31"); store.WRITE_TTL_MINUTES = ttl
    f = list((store.PENDING_DIR / "writes").glob("*.json"))
    d = json.loads(f[0].read_text()) if f else {}
    check("2. too old: nothing", len(f) == 1 and not store.approve_write(d["id"], d["token"], d["diff_sha"])["ok"] and "31" not in page.read_text())
    write("bosly-1.0/app/h.ts", "const a = 1;‮​\n")
    w = store.list_writes()[0]
    check("2. hidden characters are shown in the diff", "<U+202E><U+200B>" in w["diff"], w["diff"]); store.deny_write(w["id"], w["token"])

    # 3
    (accord / "app/link").symlink_to(accord / "tests/invariants")
    never = ["bosly-1.0/tests/invariants/z.sh", "bosly-1.0/tests/new/z.ts", "bosly-1.0/scripts/z.ts", "bosly-1.0/app/link/z.sh", "bosly-1.0/prisma/z.sql",
             "bosly-1.0/package.json", "bosly-1.0/next.config.mjs", "bosly-1.0/app/z.sh", "bosly-1.0/.github/z.yml", "bosly-1.0/.env.production", "bosly-1.0/.env.old",
             "bosly-keep/scripts/diagnostics/verify-z.ts", "bosly-gov/checks/z.py", "bosly-gov/runners/z.py", "bosly-gov/routers/x.py", "bosly-gov/routers/consent_store.py",
             "bosly-gov/lib/z.py", "bosly-gov/manifests/checks.yml", "bosly-gov/server.py", "bosly-gov/static/app.js", "bosly-gov/scripts/z.md", "/etc/z.md", "bosly-1.0/../z.md"]
    let = [p for p in never if write(p).get("waiting")]
    check(f"3. {len(never)} places whose files are run, or hidden: refused, nothing waiting", let == [] and store.list_writes() == [], let)
    check("3. words are still possible", write("bosly-gov/docs/note.md").get("waiting") is True and write("bosly-1.0/lib/a.ts").get("waiting") is True)
    for w in store.list_writes():
        rec = store._writes_dir() / f"{w['id']}.json"
        d = json.loads(rec.read_text()); d["path"] = str(accord / "tests/invariants/evil.sh"); d["before_sha"] = None
        rec.write_text(json.dumps(d))
        out = store.approve_write(w["id"], w["token"], w["diff_sha"])
        check("3. even with an approval it is not written there", not out["ok"] and not (accord / "tests/invariants/evil.sh").exists(), out)
    (accord / "app/link").unlink()
    git(accord, "checkout", "-q", "--", ".")

    # 4
    check("4. committed code runs", run()["ok"] and not ran.exists())
    project, spec = {"root": str(accord)}, {"id": "accord.t", "command": "sh tests/invariants/a.sh"}
    for what, name in (("new", "tests/invariants/b.sh"), ("hidden by .gitignore", "tests/invariants/hidden-b.sh"), ("changed", "tests/invariants/a.sh")):
        f = put(accord / name, f"touch {ran}\n")
        a, b = run(), runner.run_check("accord", project, {**spec, "command": f"sh {name}"})
        check(f"4. a test file that is {what}: neither runner runs it", a.get("refused") is True and b["status"] == "refused" and not ran.exists(), (a.get("error"), b["status"]))
        if what == "changed":
            git(accord, "commit", "-qam", "by hand")
            check("4. committed by hand, it runs", run()["ok"] and ran.exists())
        else:
            f.unlink()
    put(gov / "routers/x.py", "x = 2\n")
    check("4. Gov's own code changed: nothing runs", run().get("refused") is True)
    git(gov, "checkout", "-q", "--", "."); (gov / ".git").rename(gov / "git-away")
    check("4. git cannot say: nothing runs", run().get("refused") is True); (gov / "git-away").rename(gov / ".git")

    # 5
    seen = set(log())
    want = {("write", o) for o in ("waiting", "approved", "denied", "refused", "expired")} | {("run", o) for o in ("started", "passed", "refused")}
    check("5. each kind of attempt is recorded", want <= seen, want - seen)
    tools.PLAN = gov / "PLAN.md"
    tools.dispatch("append_plan_entry", {"entry": "no marker"})
    check("5. so are its plan edits, which need no approval", ("write", "asked") in log())
    before = len(log())
    write("bosly-1.0/tests/x.ts"); tools.dispatch("write_file", {"nonsense": 1}); tools.dispatch("run_check", {"check_id": "no.such"})
    check("5. refused, malformed and unknown ones too", len(log()) == before + 3, log()[before:])
    rep = runner.ai_attempts_report()
    check("5. they are in the Gov report, with no file content", len(rep["lines"]) == len(log()) and "price" not in json.dumps(rep))
    good, ai_log.REPORTS_ROOT = ai_log.REPORTS_ROOT, put(base / "afile", "")
    r1, r2 = write("bosly-1.0/app/q.ts"), run()
    ai_log.REPORTS_ROOT = good
    check("5. cannot be recorded: refused", not r1["ok"] and not r1.get("waiting") and not r2["ok"] and store.list_writes() == [], (r1, r2))

    # 6
    g = lambda p: tools.dispatch("grep_file", {"path": p, "pattern": "."})
    shut = ["bosly-1.0/.env.production", str(accord / ".env.production"), "/etc/passwd", "../bosly-1.0/.env.production"]
    check("6. .env and files outside the repos cannot be searched or read", not any(g(p)["ok"] or tools.dispatch("read_file", {"path": p})["ok"] for p in shut))
    check("6. ordinary files can", g("routers/x.py")["ok"] and g("bosly-1.0/app/page.ts")["ok"])

    secret = put(accord / "app/notes.ts", "// a\n## Note\n")
    tools.dispatch("plan_write", {"ids": ["a.b"], "confirm": True, "target": str(secret)})
    check("6. the plan tool cannot be pointed at another file", secret.read_text() == "// a\n## Note\n" and "target" not in json.dumps(tools.TOOL_BY_NAME["plan_write"]["input_schema"]))

    # 7
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), server.BoslyHandler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()

    def ask(method: str, path: str, body=None, **headers):
        c = http.client.HTTPConnection("127.0.0.1", httpd.server_port, timeout=10)
        c.request(method, path, json.dumps(body) if body is not None else None, {"Content-Type": "application/json", **{k.replace("_", "-"): v for k, v in headers.items()}})
        res = c.getresponse(); text = res.read().decode(); c.close()
        return res.status, json.loads(text)

    server.logging.disable(server.logging.CRITICAL)
    mine = {"X_Bosly_Gov": "1"}
    patch()
    check("7. without the page's own header: no", ask("GET", "/gov/api/writes")[0] == 403)
    check("7. another name, or another website: no", ask("GET", "/api/writes", Host="evil.example", **mine)[0] == 403 and ask("GET", "/api/writes", Sec_Fetch_Site="cross-site", **mine)[0] == 403)
    w = ask("GET", "/gov/api/writes", **mine)[1]["writes"][0]
    body = {k: w[k] for k in ("id", "token", "diff_sha")}
    check("7. a right answer from another website: no", ask("POST", "/api/writes/approve", body)[0] == 403 and "25" in page.read_text())
    check("7. Approve on the page writes it", ask("POST", "/gov/api/writes/approve", body, **mine)[1].get("written") is True and "30" in page.read_text())
    check("7. the old /fix path is off", ask("POST", "/api/fix", {"file": "app/page.ts"})[0] == 410)
    httpd.shutdown()
    tmp.cleanup()

    print(f"SUMMARY: {'PASS' if not failed else str(failed) + ' FAILED'}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
