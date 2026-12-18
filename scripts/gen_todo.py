#!/usr/bin/env python3
"""Generate TODO.md and NEXT.md from PLAN.md. The front door; never hand-edited.

TODO.md: the one next action, then the top ten in priority order, then how
many more there are and where (q140). NEXT.md: the next action as its first
line (q139), then every active item in the same order, so
gov.next_md_tracks_plan passes by construction. The order is
lib/next_action.py's.
"""
import sys, re, pathlib, datetime
sys.path.insert(0, "/home/bosly_accord/bosly-gov")
from routers.tools import plan_query
from lib.next_action import ranked, next_action, next_line, nice

TOP = 10

r = plan_query(status="active")["result"]
if r["count"] < 0:
    print(f"ABORT: plan_query failed: {r}"); sys.exit(1)

rows = ranked()
# Two readings of one file must agree on what is open, or the list is wrong.
if sorted(x["id"] for x in rows) != sorted(x["id"] for x in r["rows"]):
    print("ABORT: lib/next_action.py and plan_query disagree on the open items"); sys.exit(1)

def still_open(block):
    for l in block:
        m = re.search(r"STILL OPEN[^.]*\.", l)
        if m: return m.group(0).strip()
    return None

def label(x):
    bits = [b for b in (x["when"], x["size"], "BLOCKED" if x["tag"] == "BLOCKED" else "") if b]
    return f"  ({', '.join(bits)})" if bits else ""

inprog = sum(1 for x in rows if x["marker"] == "~")
today = datetime.date.today().isoformat()
n = next_action(rows)
# An item with a start date to come is not in the top ten until that day (q141).
ready = [x for x in rows if not x["waiting"]]
later = [x for x in rows if x["waiting"]]
top, rest = ready[:TOP], ready[TOP:]

doc = [f"# TODO — generated {today} from PLAN.md", ""]
if n:
    doc += [f"**Next: {n['summary']}** ({n['id']})", f"Why: {n['why']}", ""]
else:
    doc += [f"**{next_line(rows)}**", ""]
doc += [f"## Top {len(top)} of {len(ready)}, most important first", "",
        "BEFORE LAUNCH, then BEFORE ADS, then the smallest.", ""]
for i, x in enumerate(top, 1):
    line = f"{i}. [{x['marker']}] {x['id']} — {x['summary']}{label(x)}"
    so = still_open(x["block"]) if x["marker"] == "~" else None
    if so: line += f"  [{so}]"
    doc.append(line)
doc.append("")
if rest:
    doc.append(f"**{len(rest)} more are not shown here** ({inprog} of all {len(rows)} are in progress). "
               f"NEXT.md lists every one in the same order; PLAN.md has the detail. Parked and done items are in neither.")
else:
    doc.append("That is everything that can start now. Parked and done items are not shown.")
if later:
    first = nice(min(x["starts"] for x in later))
    doc += ["", f"**{len(later)} wait for a start date** (the first on {first}). They join the list on that day; NEXT.md has them at the end."]
pathlib.Path("/home/bosly_accord/bosly-gov/TODO.md").write_text("\n".join(doc) + "\n", encoding="utf-8")

nextdoc = [next_line(rows), "",
           f"# NEXT — generated {today} from PLAN.md", "",
           f"**{len(rows)} active: {inprog} in progress, {len(rows) - inprog} not started.** Most important first.", "",
           "## Open items", ""]
for x in rows:
    nextdoc.append(f"- [ ] {x['id']} — {x['summary']}" + (f"  (starts {nice(x['starts'])})" if x["waiting"] else ""))
pathlib.Path("/home/bosly_accord/bosly-gov/NEXT.md").write_text("\n".join(nextdoc) + "\n", encoding="utf-8")
print(f"WROTE NEXT.md — {len(rows)} open items, generated")
print(f"WROTE TODO.md — top {len(top)} of {len(ready)}, {len(later)} waiting for a date; next: {n['id'] if n else 'nothing'}")
