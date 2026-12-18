"""The open items in priority order, and the one next action (q139, q140).

Jamie, 18 Dec 2026: Gov picks one item, not a menu. BEFORE LAUNCH first,
then BEFORE ADS, then the smallest. The same order is used by TODO.md (the
top ten), NEXT.md (its first line, then every item), Gov's page and the
bosly command, so they never disagree.

The order, one rule at a time, each only breaking ties left by the one
before:
  1. When: BEFORE LAUNCH, BEFORE ADS, not marked, AFTER LAUNCH, IDEA.
     BLOCKED items go last, because nothing can be done on them.
  2. Size: smallest first (size XS to XL, or "1 patch", "2 patches").
     An item with no size goes after the ones that have one.
  3. Started ([~]) before not started.
  4. Its place in PLAN.md.

An item with a start date still to come waits at the end: it is never the
next action and not in TODO.md's top ten until that day (q141). A start
date is written "On 2 Jan 2027" at the start of the item, or "not before
2 Jan 2027", or "start 2 Jan 2027" anywhere in it. Other dates, such as
"fails daily from 17 Jan 2027", do not count.
"""
import datetime
import re
from pathlib import Path

PLAN = Path("/home/bosly_accord/bosly-gov/PLAN.md")

ITEM = re.compile(r"^\[([ x~])\]\s+(?:\[(LIVE|GATED|BLOCKED|DECISION)\]\s+)?([\w.\-]+)")
WHEN = ["BEFORE LAUNCH", "BEFORE ADS", None, "AFTER LAUNCH", "IDEA"]
WHEN_MARK = re.compile(r"\b(BEFORE LAUNCH|BEFORE ADS|AFTER LAUNCH)\b")
SIZES = {"XS": 1, "S": 2, "M": 3, "L": 4, "XL": 5}
SIZE_MARK = re.compile(r"\bsize (XS|S|M|L|XL)\b|\b(\d+) (?:more )?patch(?:es)?\b")
NO_SIZE = 9
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
START_MARK = re.compile(r"(?:^\[[ x~]\][^—]*—\s*On|\bnot before|\bstarts?(?: on)?)\s+(\d{1,2}) (" + "|".join(MONTHS) + r")[a-z]* (20\d\d)\b")

# A label at the start says when or how far, not what to do: "FOUND 7 Nov.",
# "OPEN 17 Dec (Jamie).", "FINANCE A7, size M.", "DECISION, FINANCE." The
# list shows when and size beside each item, so the labels are dropped.
STATUS = re.compile(r"^(?i:FOUND|DECIDED|BUILT|RECORDED|DONE|PART DONE|IN PROGRESS|PARTIAL(?: FIX)?|READ SIDE TESTED)\b[^.:]*[.:]\s*"
                    # in capitals only, so "Open the page." and "Check it." stay
                    r"|^(?:OPEN|CHECK|DECISION|FINANCE|IDEA|BEFORE LAUNCH|BEFORE ADS|AFTER LAUNCH)\b[^.:]*[.:]\s*"
                    # or any short label in capitals: "PARKED 12 Nov.", "THE PRINCIPLE.", "LOW."
                    r"|^[A-Z]{2,}(?:[ ,]+[A-Z]{2,})*(?: \d{1,2} [A-Z][a-z]{2})?(?: \([^)]*\))?[.:]\s*")


def _block(lines, i):
    j = i
    while j + 1 < len(lines) and (lines[j+1].startswith("    ") or (lines[j+1] == "" and j+2 < len(lines) and lines[j+2].startswith("    "))):
        j += 1
    return lines[i:j+1]


def summary(block):
    """The item's first sentence, at most 140 characters."""
    if not block: return ""
    # build the whole text first, then cap once — capping during the walk
    # cuts mid-clause and drops the ellipsis
    first = block[0]
    m = re.search(r"—\s*(.*)$", first)
    text = (m.group(1) if m else first).strip()
    for cont in block[1:]:
        if text.endswith((".", "!", "?")):
            break
        text += " " + cont.strip()
    for _ in range(4):
        cut = STATUS.sub("", text, count=1).strip()
        if not cut or cut == text:
            break
        text = cut
    text = re.sub(r"\s{2,}", " ", text)
    sent = re.split(r"(?<=[.!?])\s", text, maxsplit=1)[0]
    if len(sent) > 140:
        sent = sent[:140].rsplit(" ", 1)[0] + "…"
    return sent.rstrip(" .")


def _when(block):
    text = " ".join(x.strip() for x in block)
    m = WHEN_MARK.search(text)
    if m:
        return m.group(1)
    after = re.search(r"—\s*(.*)$", block[0])
    if after and re.match(r"IDEA\b", after.group(1)):
        return "IDEA"
    return None


def _size(block):
    m = SIZE_MARK.search(" ".join(x.strip() for x in block))
    if not m:
        return NO_SIZE, ""
    if m.group(1):
        return SIZES[m.group(1)], "size " + m.group(1)
    n = int(m.group(2))
    return min(n, 3) + 1, f"{n} patch" + ("" if n == 1 else "es")


def _starts(block):
    """The item's start date, or None. With two, the later one."""
    found = []
    for m in START_MARK.finditer(" ".join(x.strip() for x in block)):
        try:
            found.append(datetime.date(int(m.group(3)), MONTHS.index(m.group(2)) + 1, int(m.group(1))))
        except ValueError:
            pass
    return max(found) if found else None


def nice(iso):
    """2027-01-02 as 2 Jan 2027."""
    d = datetime.date.fromisoformat(iso)
    return f"{d.day} {MONTHS[d.month - 1]} {d.year}"


def ranked(text=None, today=None):
    """Every active item (open, not LIVE or GATED), most important first.
    Items whose start date is after today come last, marked waiting."""
    today = today or datetime.date.today()
    lines = (PLAN.read_text(encoding="utf-8") if text is None else text).splitlines()
    out = []
    for i, line in enumerate(lines):
        m = ITEM.match(line)
        if not m or m.group(1) == "x" or m.group(2) in ("LIVE", "GATED"):
            continue
        b = _block(lines, i)
        when = _when(b)
        size, size_text = _size(b)
        blocked = m.group(2) == "BLOCKED"
        starts = _starts(b)
        waiting = bool(starts and starts > today)
        out.append({
            "id": m.group(3), "marker": m.group(1), "tag": m.group(2) or "",
            "summary": summary(b), "block": b, "when": when or "", "size": size_text,
            "starts": starts.isoformat() if starts else "", "waiting": waiting,
            "key": (2 if waiting else 1 if blocked else 0, starts.isoformat() if waiting else "", WHEN.index(when), size, 0 if m.group(1) == "~" else 1, len(out)),
        })
    out.sort(key=lambda r: r["key"])
    return out


def next_action(rows=None, today=None):
    """The one item to do now and one sentence of why, or None."""
    rows = ranked(today=today) if rows is None else rows
    rows = [r for r in rows if not r["waiting"]]
    if not rows:
        return None
    top = rows[0]
    same = [r for r in rows if r["key"][:3] == top["key"][:3]]
    if top["key"][0]:
        return {"id": top["id"], "summary": top["summary"], "when": top["when"], "size": top["size"],
                "why": "Everything open is BLOCKED, and this one is first in PLAN.md."}
    if top["when"] in ("BEFORE LAUNCH", "BEFORE ADS"):
        when = f"It is {top['when']}"
    elif top["when"] == "":
        when = "Nothing is marked BEFORE LAUNCH or BEFORE ADS"
    else:
        when = f"Nothing is marked BEFORE LAUNCH or BEFORE ADS, so {top['when']} items are next"
    smallest = [r for r in same if r["key"][3] == top["key"][3]]
    started = top["marker"] == "~" and any(r["marker"] == " " for r in smallest)
    first = "already started" if started else "first in PLAN.md"
    if len(same) == 1:
        why = f"{when}, and the only one."
    elif not top["size"]:
        why = f"{when}, and it is {first} (none of the {len(same)} has a size)."
    elif len(smallest) == 1:
        why = f"{when}, and the smallest of the {len(same)} ({top['size']})."
    else:
        why = f"{when}, and of the {len(same)} it is one of the smallest ({top['size']}) and {first}."
    return {"id": top["id"], "summary": top["summary"], "why": why,
            "when": top["when"], "size": top["size"]}


def next_line(rows=None, today=None):
    """NEXT.md's first line."""
    rows = ranked(today=today) if rows is None else rows
    n = next_action(rows)
    if n is None:
        later = sorted(r["starts"] for r in rows if r["waiting"])
        if later:
            return f"Next: nothing open can start before {nice(later[0])}."
        return "Next: nothing is open in PLAN.md."
    return f"Next: {n['summary']} ({n['id']}). Why: {n['why']}"
