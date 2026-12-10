"""Consultancy enquiries: which are open, and marking one handled.

gov.enquiry_status_clears (Jamie, 10 Dec 2026, QUEUE-7 question 15): an
enquiry is cleared when Jamie replies to it (Accord's cron/outbox does
that, lib/consultancy/enquiries.ts) or when Jamie tells the butler
"mark it handled" (enquiry_mark_handled, here).

Two files in Accord's .data/governor, both append-only:
  consultancy-enquiries.jsonl          written by Accord's enquiry form
  consultancy-enquiries-handled.jsonl  {"enquiry_ts", "handled_at", "by"}
An enquiry is open when its status is "new" and its ts is not in the
handled file. The same rule as Accord's lib/consultancy/enquiryStatus.ts.

WHAT THE BUTLER SEES. Every tool result goes to the model, so the list
gives the time, the business name the sender typed, the sender's email
domain and how many days it has waited: never the name, the address or
the message. Jamie reads those in the email the form sends.

Overridable for tests: BOSLY_ENQUIRIES_FILE, BOSLY_ENQUIRIES_HANDLED_FILE.

Self-test: python3 routers/enquiries.py (temp files only).
"""
from __future__ import annotations

import json
import os
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

GOVERNOR = Path("/mnt/bosly/bosly-data/.data/governor")


def _enquiries_file() -> Path:
    return Path(os.environ.get("BOSLY_ENQUIRIES_FILE", str(GOVERNOR / "consultancy-enquiries.jsonl")))


def _handled_file() -> Path:
    return Path(os.environ.get("BOSLY_ENQUIRIES_HANDLED_FILE", str(GOVERNOR / "consultancy-enquiries-handled.jsonl")))


def _lines(path: Path) -> List[Any]:
    out: List[Any] = []
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return out
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            out.append(json.loads(line))
        except ValueError:
            pass  # a bad line is skipped
    return out


def handled_times() -> set:
    return {r["enquiry_ts"] for r in _lines(_handled_file())
            if isinstance(r, dict) and isinstance(r.get("enquiry_ts"), str) and r["enquiry_ts"]}


def _open_rows() -> List[Dict[str, Any]]:
    done = handled_times()
    return [r for r in _lines(_enquiries_file())
            if isinstance(r, dict) and r.get("status") == "new"
            and isinstance(r.get("ts"), str) and r["ts"] and r["ts"] not in done]


def count_open() -> int:
    return len(_open_rows())


def _days_since(ts: str, now: float) -> int:
    try:
        t = datetime.fromisoformat(ts.replace("Z", "+00:00")).timestamp()
    except ValueError:
        return 0
    return max(0, int((now - t) // 86400))


def open_enquiries() -> Dict[str, Any]:
    """The open enquiries, oldest first, with nothing personal in them."""
    now = time.time()
    rows = []
    for r in sorted(_open_rows(), key=lambda r: r["ts"]):
        email = r.get("email") if isinstance(r.get("email"), str) else ""
        rows.append({
            "ts": r["ts"],
            "business": (r.get("business") or "")[:80] if isinstance(r.get("business"), str) else "",
            "email_domain": email.rsplit("@", 1)[1].lower()[:80] if "@" in email else "",
            "days_waiting": _days_since(r["ts"], now),
        })
    return {"ok": True, "result": {"open": rows, "count": len(rows)}}


def mark_handled(ts: str, by: str = "butler") -> Dict[str, Any]:
    """Mark one enquiry handled, by its ts. Appends; never rewrites."""
    ts = str(ts or "").strip()
    if not ts:
        return {"ok": False, "error": "ts required: the enquiry's time, from enquiries_open"}
    if by not in ("butler", "reply"):
        return {"ok": False, "error": "by must be butler or reply"}
    known = {r["ts"] for r in _lines(_enquiries_file()) if isinstance(r, dict) and isinstance(r.get("ts"), str)}
    if ts not in known:
        return {"ok": False, "error": "no enquiry has that ts; call enquiries_open for the list"}
    if ts in handled_times():
        return {"ok": True, "result": {"ts": ts, "already_handled": True, "open_left": count_open()}}
    path = _handled_file()
    path.parent.mkdir(parents=True, exist_ok=True)
    line = json.dumps({"enquiry_ts": ts, "handled_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z"), "by": by})
    with open(path, "a", encoding="utf-8") as f:
        f.write(line + "\n")
    return {"ok": True, "result": {"ts": ts, "already_handled": False, "open_left": count_open()}}


def _selftest() -> int:
    bad = 0

    def check(name: str, ok: bool, detail: Any = None) -> None:
        nonlocal bad
        print(("  PASS: " if ok else "  FAIL: ") + name + ("" if ok or detail is None else f"  got: {detail!r}"))
        bad += 0 if ok else 1

    with tempfile.TemporaryDirectory() as d:
        os.environ["BOSLY_ENQUIRIES_FILE"] = str(Path(d) / "e.jsonl")
        os.environ["BOSLY_ENQUIRIES_HANDLED_FILE"] = str(Path(d) / "h.jsonl")
        rows = [
            {"ts": "2026-11-10T09:00:00.000Z", "name": "Jo Smith", "email": "jo@Example.com", "business": "Jo's Café", "message": "secret words", "status": "new"},
            {"ts": "2026-11-12T09:00:00.000Z", "name": "Ann", "email": "ann@shop.example", "business": None, "message": "x", "status": "new"},
            {"ts": "2026-11-13T09:00:00.000Z", "name": "Old", "email": "o@x.example", "business": None, "message": "y", "status": "done"},
        ]
        Path(d, "e.jsonl").write_text("\n".join(json.dumps(r) for r in rows) + "\nnot json\n", encoding="utf-8")
        before = Path(d, "e.jsonl").read_bytes()

        o = open_enquiries()["result"]
        check("two open", o["count"] == 2, o)
        text = json.dumps(o)
        check("the list holds no name, address or message", not any(w in text for w in ("Jo Smith", "jo@", "secret words", "ann@")), text)
        check("it gives the business and the domain", o["open"][0]["business"] == "Jo's Café" and o["open"][0]["email_domain"] == "example.com", o["open"][0])
        r = mark_handled("2026-11-12T09:00:00.000Z")
        check("mark handled", r["ok"] and r["result"]["open_left"] == 1, r)
        check("twice is fine", mark_handled("2026-11-12T09:00:00.000Z")["result"]["already_handled"] is True)
        check("an unknown ts is refused", not mark_handled("2026-01-01T00:00:00.000Z")["ok"])
        check("an empty ts is refused", not mark_handled("")["ok"])
        check("the enquiry file is never rewritten", Path(d, "e.jsonl").read_bytes() == before)
        h = [json.loads(x) for x in Path(d, "h.jsonl").read_text(encoding="utf-8").splitlines()]
        check("one handled line, nothing personal", len(h) == 1 and sorted(h[0]) == ["by", "enquiry_ts", "handled_at"] and h[0]["by"] == "butler", h)
        check("count_open agrees", count_open() == 1)
        os.environ.pop("BOSLY_ENQUIRIES_FILE")
        os.environ.pop("BOSLY_ENQUIRIES_HANDLED_FILE")
    print("SELFTEST: " + ("PASS" if bad == 0 else f"FAIL ({bad})"))
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    sys.exit(_selftest())
