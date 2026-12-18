#!/usr/bin/env python3
"""Gov names one next action, with one sentence of why (q139).

Jamie, 18 Dec 2026: no menu. BEFORE LAUNCH first, then BEFORE ADS, then the
smallest. It is the first line of NEXT.md and the top of Gov's page.

  1. The order, on a made-up plan: when, then size, then started, then place.
     Done, LIVE and GATED items are left out; BLOCKED go last.
  2. The why is one sentence and says the reason.
  3. NEXT.md's first line is today's next action from the real PLAN.md.
  4. Gov's page gets it from /api/next, and only Gov's own page can.
  5. The page shows it as text, so nothing in PLAN.md can run there.

Run:
    python3 checks/one_next_action.py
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

import lib.next_action as na

failed = 0


def check(name, ok, detail=""):
    global failed
    print(("  PASS: " if ok else "  FAIL: ") + name + (f" ({detail})" if detail and not ok else ""))
    failed += not ok


PLAN = """# Plan

[x] a.done — DONE 1 Dec. BEFORE LAUNCH. Finished.

[ ] [LIVE] a.live — BEFORE LAUNCH. Running.

[ ] [GATED] a.gated — BEFORE LAUNCH. Waits for a date.

[ ] a.idea — IDEA 12 Dec (after launch): a thought. 1 patch.

[ ] a.after — FOUND 17 Dec. Do the after thing. AFTER LAUNCH. 1 patch.

[ ] a.plain_big — Do the plain big thing. size L.

[ ] a.plain — Do the plain thing.

[~] a.plain_started — Carry on with the plain started thing.

[ ] a.plain_small — Do the plain small thing. size S.

[ ] [BLOCKED] a.blocked — Cannot be done yet. BEFORE LAUNCH. size XS.

[ ] a.ads_big — OPEN 17 Dec (Jamie). Do the ads big thing. BEFORE ADS. 3 patches.

[ ] a.ads_small — Do the ads small thing.
    BEFORE ADS. 1 patch.

[ ] a.launch_unsized — Do the launch thing with no size. BEFORE LAUNCH.

[ ] a.launch_small — Do the launch small thing. BEFORE LAUNCH. size S.
"""

WANT = ["a.launch_small", "a.launch_unsized", "a.ads_small", "a.ads_big",
        "a.plain_small", "a.plain_big", "a.plain_started", "a.plain",
        "a.after", "a.idea", "a.blocked"]


def main():
    # 1
    rows = na.ranked(PLAN)
    got = [r["id"] for r in rows]
    check("1. BEFORE LAUNCH, BEFORE ADS, not marked, AFTER LAUNCH, IDEA; smallest first; BLOCKED last", got == WANT, got)
    check("1. done, LIVE and GATED are left out", not {"a.done", "a.live", "a.gated"} & set(got))
    check("1. a label at the start is not the summary", rows[3]["summary"] == "Do the ads big thing", rows[3]["summary"])

    # 2
    n = na.next_action(rows)
    check("2. one item: the smallest BEFORE LAUNCH one", n["id"] == "a.launch_small", n)
    one = lambda s: s.endswith(".") and not re.search(r"[.!?]\s", s[:-1])
    check("2. the why is one sentence and gives the reason", one(n["why"]) and "BEFORE LAUNCH" in n["why"] and "smallest" in n["why"], n["why"])
    rest = na.ranked(PLAN.replace("BEFORE LAUNCH", "later"))
    n2 = na.next_action(rest)
    check("2. with no BEFORE LAUNCH, BEFORE ADS comes next", n2["id"] == "a.ads_small" and "BEFORE ADS" in n2["why"] and one(n2["why"]), n2)
    only = na.next_action(na.ranked("[ ] b.x — Do it. AFTER LAUNCH.\n"))
    check("2. with nothing before launch, it says so", "Nothing is marked BEFORE LAUNCH or BEFORE ADS" in only["why"] and one(only["why"]), only)
    check("2. an empty plan says so, without failing", na.next_action([]) is None and "nothing" in na.next_line([]))

    # 3
    first = (ROOT / "NEXT.md").read_text(encoding="utf-8").split("\n", 1)[0]
    check("3. NEXT.md starts with today's next action (run scripts/gen_todo.py)", first == na.next_line(), f"{first!r} vs {na.next_line()!r}")

    # 4
    import server
    server.logging.disable(server.logging.CRITICAL)
    tmp = tempfile.TemporaryDirectory()
    plan = Path(tmp.name) / "PLAN.md"
    plan.write_text(PLAN.replace("Do the launch small thing", "Do <img src=x onerror=alert(1)> now"), encoding="utf-8")
    na.PLAN = plan
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), server.BoslyHandler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()

    def ask(path, **headers):
        c = http.client.HTTPConnection("127.0.0.1", httpd.server_port, timeout=10)
        c.request("GET", path, None, {k.replace("_", "-"): v for k, v in headers.items()})
        res = c.getresponse(); text = res.read().decode(); c.close()
        return res.status, json.loads(text)

    mine = {"X_Bosly_Gov": "1"}
    st, body = ask("/gov/api/next", **mine)
    check("4. Gov's page gets the next action", st == 200 and body["next"]["id"] == "a.launch_small" and body["next"]["why"] == na.next_action()["why"], body)
    check("4. without the page's own header: no", ask("/gov/api/next")[0] == 403)
    check("4. another name, or another website: no", ask("/api/next", Host="evil.example", **mine)[0] == 403 and ask("/api/next", Sec_Fetch_Site="cross-site", **mine)[0] == 403)
    plan.write_text("# nothing open\n", encoding="utf-8")
    st, body = ask("/gov/api/next", **mine)
    check("4. nothing open: it says so, not an error", st == 200 and body == {"ok": True, "next": None}, body)
    httpd.shutdown()
    tmp.cleanup()

    # 5
    js = (ROOT / "static/app.js").read_text(encoding="utf-8")
    fn = js[js.index("async function loadNext"):]
    fn = fn[:fn.index("\n  }\n")]
    html = (ROOT / "static/index.html").read_text(encoding="utf-8")
    check("5. the page has the box above the approvals", 0 < html.find('id="nextAction"') < html.find('id="writes"'))
    check("5. it is filled as text only", "/gov/api/next" in fn and "el(" in fn and not re.search(r"innerHTML|outerHTML|insertAdjacentHTML|document\.write", fn), fn)
    check("5. the page asks for it when it opens", re.search(r"init\(\)[\s\S]*loadNext\(\)", js[js.index("async function init"):]) is not None)

    print(f"SUMMARY: {'PASS' if not failed else str(failed) + ' FAILED'}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
