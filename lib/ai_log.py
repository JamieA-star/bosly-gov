"""Every file the AI tried to write and every check it tried to run (q132).

One line per event, approved or not, in the day's report folder:
    /mnt/bosly/bosly-data/reports/YYYY-MM-DD/ai-attempts.jsonl
runners/run_checks.py puts them in the daily report. Facts only: never the
content of a file, which could hold a secret.

log_attempt raises if it cannot write. The callers then refuse: something
that cannot be recorded does not happen.
"""

import json
import os
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path

REPORTS_ROOT = Path("/mnt/bosly/bosly-data/reports")
NAME = "ai-attempts.jsonl"


def mask_addresses(text: str) -> str:
    """j***@example.com: enough to know which one, not the address."""
    return re.sub(r"([\w.+!#$%&'*/=?^`{|}~-])[\w.+!#$%&'*/=?^`{|}~-]*@", r"\1***@", str(text))


def log_attempt(kind: str, outcome: str, target: str, why: str = "", **facts) -> None:
    """kind: write, email, run or read. outcome: refused, waiting, approved, denied, started, passed, failed."""
    now = datetime.now(timezone.utc)
    day = REPORTS_ROOT / now.strftime("%Y-%m-%d")
    day.mkdir(parents=True, exist_ok=True)
    row = {"ts": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "kind": kind, "outcome": outcome,
           "target": str(target)[:300], "why": str(why)[:300],
           "by": "check" if os.environ.get("BOSLY_IN_A_CHECK") else "ai", **facts}
    with (day / NAME).open("a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")


def attempts_since(hours: int = 24) -> list:
    """The events of the last hours, oldest first. A line that is not JSON is shown, not hidden."""
    now = datetime.now(timezone.utc)
    start = now - timedelta(hours=hours)
    out = []
    for back in range(hours // 24 + 1, -1, -1):
        p = REPORTS_ROOT / (now - timedelta(days=back)).strftime("%Y-%m-%d") / NAME
        if not p.exists():
            continue
        for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
            try:
                row = json.loads(line)
                if datetime.fromisoformat(row["ts"].replace("Z", "+00:00")) >= start:
                    out.append(row)
            except (ValueError, KeyError, TypeError):
                out.append({"ts": "", "kind": "log", "outcome": "unreadable", "target": line[:100], "why": ""})
    return out
