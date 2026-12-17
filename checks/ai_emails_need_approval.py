#!/usr/bin/env python3
"""The AI sends no email that Jamie has not read and sent on Gov's page (q135).

Before 17 Dec 2026 the only guard on an email to anyone, from Bosly's
address, was confirmed=True, which the model set itself.

Runs the real tool, store and web route with a stand-in mail server:
  1. Asked to send: nothing goes. "confirmed" is not a thing any more.
  2. Send, once, with its own token and the text that was on the page.
     Denied, old, pressed twice or locked down: nothing goes.
  3. One address. No list, no second header, no hidden characters.
  4. Only the approval and Gov's own alerts can reach the mail server.
  5. The report and the log hold no address.
"""
import http.client
import json
import re
import sys
import tempfile
import threading
from http.server import ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import lib.ai_log as ai_log
import lib.alert as alert
import routers.consent_store as store
import routers.tools as tools
import server

failed = 0


def check(name: str, ok: bool, detail="") -> None:
    global failed
    print(("  PASS: " if ok else "  FAIL: ") + name + (f" ({detail})" if detail and not ok else ""))
    failed += not ok


def main() -> int:
    tmp = tempfile.TemporaryDirectory(prefix="ai-mail-")
    base = Path(tmp.name).resolve()
    store.PENDING_DIR, store.EMAIL_LOG, store.LOCK_FLAG = base / "pending", base / "sends.jsonl", base / "lock"
    ai_log.REPORTS_ROOT = base / "reports"
    sent = []
    alert.send_email = lambda to, subject, body: sent.append((to, subject, body))
    ask = lambda **k: tools.dispatch("send_email", {"to": "pat.smith@client.test", "subject": "Hello", "body": "Hi Pat,\nThanks.\n", **k})
    waiting = store.list_writes
    say = lambda fn, w, sha=None: fn(w["id"], w["token"], sha or w["diff_sha"])
    EMAIL = ("pat.smith@client.test", "Hello", "Hi Pat,\nThanks.\n")

    print("\nInvariant: the AI sends no email without Jamie's press\n" + "-" * 52)
    r = ask()
    w = waiting()
    check("1. asked to send: nothing goes, it waits", not r["ok"] and store.WAITING in r["error"] and sent == [] and len(w) == 1, r)
    check("1. the page gets the whole email", w[0]["kind"] == "email" and w[0]["diff"] == "To: pat.smith@client.test\nSubject: Hello\n\nHi Pat,\nThanks.\n", w[0]["diff"])
    check("1. the AI never gets the token", w[0]["token"] not in json.dumps(r))
    ask(confirmed=True)
    check("1. confirmed=True sends nothing, and the tool no longer offers it", sent == [] and "confirmed" not in json.dumps(tools.TOOL_BY_NAME["send_email"]["input_schema"]))
    ask()
    check("1. asked twice, shown once", len(waiting()) == 1)

    w = waiting()[0]
    check("2. a wrong token: nothing", not store.approve_write(w["id"], "x", w["diff_sha"])["ok"] and sent == [])
    store.LOCK_FLAG.write_text("")
    check("2. locked down: nothing goes, and it still waits", not say(store.approve_write, w)["ok"] and sent == [] and len(waiting()) == 1)
    store.LOCK_FLAG.unlink()
    got = []
    ts = [threading.Thread(target=lambda: got.append(say(store.approve_write, w)["ok"])) for _ in range(8)]
    [t.start() for t in ts]; [t.join() for t in ts]
    check("2. Send pressed 8 times at once: one email, exactly as shown", got.count(True) == 1 and sent == [EMAIL], sent)
    ask(); w = waiting()[0]
    check("2. other text on the page: nothing", not say(store.approve_write, w, "0" * 64)["ok"] and len(sent) == 1)
    ask(); w = waiting()[0]
    check("2. denied: nothing, for good", store.deny_write(w["id"], w["token"])["ok"] and not say(store.approve_write, w)["ok"] and len(sent) == 1)
    ttl, store.WRITE_TTL_MINUTES = store.WRITE_TTL_MINUTES, -1
    ask(); store.WRITE_TTL_MINUTES = ttl
    f = list((store.PENDING_DIR / "writes").glob("*.json")); d = json.loads(f[0].read_text()) if f else {}
    check("2. too old: nothing", len(f) == 1 and not say(store.approve_write, d)["ok"] and len(sent) == 1)

    for bad in ("a@x.test, b@y.test", "a@x.test\nBcc: b@y.test", "Pat <a@x.test>", "a@x.test b@y.test", "a@xn", "", "pät@x.test", "a@x.test​", tools.FOUNDER_EMAIL):
        r = ask(to=bad)
        check(f"3. refused: {bad!r}" if bad != tools.FOUNDER_EMAIL else "3. refused: Jamie's own address", not r.get("waiting") and waiting() == [], r)
    check("3. a second line in the subject is refused", not ask(subject="Hi\nBcc: b@y.test").get("waiting"))
    ask(body="Pay here‮​"); w = waiting()[0]
    check("3. hidden characters are shown", "<U+202E><U+200B>" in w["diff"], w["diff"]); store.deny_write(w["id"], w["token"])

    users = {str(p.relative_to(ROOT)) for p in ROOT.rglob("*.py") if "checks" not in p.parts and re.search(r"smtplib|(?:from|import) lib\.alert|lib import alert", p.read_text(encoding="utf-8"))}
    allowed = {"lib/alert.py", "routers/consent_store.py", "routers/tools.py", "runners/run_checks.py", "runners/watch_jobs.py"}
    check("4. nothing new reaches the mail server", users <= allowed, sorted(users - allowed))
    src = (ROOT / "routers/tools.py").read_text(encoding="utf-8")
    sends = re.findall(r"\bsend_email\(to=([^,]+),", src.split("def _selftest")[0])
    check("4. the AI's own tools email only Jamie", sends == ["FOUNDER_EMAIL"], sends)

    server.logging.disable(server.logging.CRITICAL)
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), server.BoslyHandler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()

    def press(**headers):
        c = http.client.HTTPConnection("127.0.0.1", httpd.server_port, timeout=10)
        c.request("POST", "/gov/api/writes/approve", json.dumps({k: w[k] for k in ("id", "token", "diff_sha")}), {"Content-Type": "application/json", **headers})
        res = c.getresponse(); out = json.loads(res.read()); c.close()
        return res.status, out
    ask(); w = waiting()[0]
    check("2. another website cannot press Send", press()[0] == 403 and len(sent) == 1)
    check("2. Send on Gov's page sends it", press(**{"X-Bosly-Gov": "1"})[1].get("sent") is True and sent == [EMAIL] * 2)

    def broken(**_):
        raise OSError("pat.smith@client.test refused")
    alert.send_email = broken
    ask(); w = waiting()[0]
    code, out = press(**{"X-Bosly-Gov": "1"})
    check("2. the mail server fails: it says so, and quotes no address", code == 409 and "probably not gone" in out["error"] and "client.test" not in out["error"], out)
    httpd.shutdown()

    report = "".join(p.read_text() for p in (base / "reports").rglob("*.jsonl"))
    check("5. the report has every step, and no address", all(f'"{x}"' in report for x in ("waiting", "approved", "denied", "expired", "refused", "failed")) and "pat.smith" not in report and "p***@client.test" in report)
    check("5. the tool log masks addresses", "mask_addresses(json.dumps(args" in (ROOT / "routers/tool_loop.py").read_text(encoding="utf-8"))
    tmp.cleanup()
    print(f"SUMMARY: {'PASS' if not failed else str(failed) + ' FAILED'}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
