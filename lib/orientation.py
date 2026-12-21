"""
The orientation report: what `bosly` prints (bin/bosly runs this).

Most important first (Jamie, 21 Dec 2026, QUEUE-42):
  CUSTOMERS, USAGE, NEEDS YOU, NEXT, MARKETING, then one line for the
  checks, the recent commits and the locations.

Counts only: no names, emails, subjects, message text, or anything that
encryption hides. The output is pasted into a chat with an AI, so nothing
about a person goes in it.

NEEDS YOU lists only what needs Jamie: failed checks (never the passing
ones), new consultancy enquiries, emails Bosly gave up sending, Waiting
Well when something is stale or broken, and what Gov's AI tried.

Run:  python3 -m lib.orientation      (from bosly-gov; bin/bosly does it)
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import yaml

GOV_DIR = Path(__file__).resolve().parent.parent
ACCORD_DIR = Path(os.environ.get("ACCORD_ROOT", "/home/bosly_accord/bosly-1.0"))
# Keep's folder is named only in lib/keep_fence.py (q158). The report shows
# Keep's last three commit lines, as before; it reads nothing else there.
from lib.keep_fence import KEEP_ROOT as KEEP_DIR  # noqa: E402
DATA = Path(os.environ.get("BOSLY_DATA_DIR", "/mnt/bosly/bosly-data"))
GOVERNOR = DATA / ".data" / "governor"
KNOWLEDGE_DIR = DATA / "copilot-knowledge"

RULE = "-" * 64

# The runner's own lines (runners/run_checks.py). checks/orientation_report.py
# holds these to the runner's print statements, so they cannot drift apart.
CHECK_LINE = re.compile(r"^\s+\[(PASS|FAIL|NOT RUN)\] (\S+) \((\d+)ms\)$")
SUMMARY_LINE = re.compile(r"SUMMARY: (\d+) passed, (\d+) failed")
AI_HEAD = re.compile(r"THE AI, LAST 24 HOURS: (\d+) line\(s\)")
AI_TESTS = re.compile(r"^and \d+ from Gov's own tests$")


# --- the checks -------------------------------------------------------------

def run_checks() -> tuple[str, float]:
    """The fast tier, as `python3 runners/run_checks.py --tier fast` runs it."""
    started = time.time()
    r = subprocess.run([sys.executable, "runners/run_checks.py", "--tier", "fast"],
                       cwd=GOV_DIR, capture_output=True, text=True)
    return (r.stdout or "") + (r.stderr or ""), time.time() - started


def severities(manifest: Path | None = None) -> dict[str, str]:
    try:
        m = yaml.safe_load((manifest or GOV_DIR / "manifests" / "checks.yml").read_text(encoding="utf-8"))
    except Exception:
        return {}
    out = {}
    for project in (m.get("projects") or {}).values():
        for checks in (project.get("tiers") or {}).values():
            for c in checks or []:
                out[c["id"]] = c.get("severity", "medium")
    return out


def parse_checks(text: str) -> dict:
    """What the runner printed: each check's result, the summary, the AI's lines."""
    checks, summary, ai_lines, in_ai = [], None, [], False
    for line in text.splitlines():
        m = CHECK_LINE.match(line)
        if m:
            checks.append({"status": m.group(1), "id": m.group(2), "ms": int(m.group(3))})
            continue
        m = SUMMARY_LINE.search(line)
        if m:
            summary = (int(m.group(1)), int(m.group(2)))
            in_ai = False
            continue
        if AI_HEAD.search(line):
            in_ai = True
            continue
        if in_ai:
            s = line.strip()
            if s.startswith("="):
                in_ai = False
            elif s and not AI_TESTS.match(s):
                ai_lines.append(s)
    return {"checks": checks, "summary": summary, "ai": len(ai_lines)}


def check_line(parsed: dict, seconds: float) -> str:
    c = parsed["checks"]
    if parsed["summary"] is None:
        return "Checks: did not finish. Run: cd ~/bosly-gov && python3 runners/run_checks.py --tier fast"
    passed = sum(1 for x in c if x["status"] == "PASS")
    failed = sum(1 for x in c if x["status"] == "FAIL")
    not_run = sum(1 for x in c if x["status"] == "NOT RUN")
    return f"Checks: {passed} passed, {failed} failed, {not_run} not run (fast tier, {round(seconds)}s)"


# --- what needs Jamie -------------------------------------------------------

def _jsonl(path: Path):
    try:
        for line in path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                yield json.loads(line)
            except Exception:
                pass
    except OSError:
        return


def new_enquiries(path: Path | None = None) -> int:
    """Open = status "new" and not in the handled file (gov.enquiry_status_clears)."""
    path = path or GOVERNOR / "consultancy-enquiries.jsonl"
    done = set()
    for r in _jsonl(path.with_name(path.stem + "-handled.jsonl")):
        ts = r.get("enquiry_ts") if isinstance(r, dict) else None
        if isinstance(ts, str) and ts:
            done.add(ts)
    n = 0
    for r in _jsonl(path):
        if isinstance(r, dict) and r.get("status") == "new" and r.get("ts") not in done:
            n += 1
    return n


# Accord's own rule (app/api/outbox/not-sent/route.ts): given up on.
OUTBOX_MAX_ATTEMPTS = 3


def emails_not_sent(path: Path | None = None, leave_out: set[str] | None = None) -> int | None:
    """Emails Bosly gave up sending, as the Inbox's "Not sent" shows them.
    leave_out: user ids not to count (the founder, test accounts)."""
    path = path or GOVERNOR / "outbox-queue.json"
    try:
        rows = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return 0
    except Exception:
        return None
    if not isinstance(rows, list):
        return None
    n = 0
    for e in rows:
        if not isinstance(e, dict) or (leave_out and e.get("userId") in leave_out):
            continue
        if isinstance(e.get("failedAt"), (int, float)) or e.get("stale") is True or \
                (isinstance(e.get("attempts"), (int, float)) and e["attempts"] >= OUTBOX_MAX_ATTEMPTS):
            n += 1
    return n


def waiting_well(path: Path | None = None, questions: Path | None = None, now: datetime | None = None) -> list[str]:
    """Only when something is wrong: counts, and where to look."""
    path = path or GOVERNOR / "waiting-well-status.json"
    questions = questions or GOVERNOR / "waiting-well-questions.jsonl"
    out = []
    try:
        d = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        d = None
    except Exception:
        out.append("Waiting Well: its status file cannot be read (python3 checks/waiting_well.py)")
        d = None
    if isinstance(d, dict):
        checked = d.get("checkedAt", "")
        age = None
        try:
            age = ((now or datetime.now(timezone.utc)) - datetime.fromisoformat(checked.replace("Z", "+00:00"))).days
        except Exception:
            pass
        if age is not None and age > 2:
            out.append(f"Waiting Well has not run since {checked[:10]}: is its cron running?")
        else:
            parts = [(len(d.get("stale") or []), "claim(s) to re-verify"),
                     (len(d.get("broken") or []), "broken source(s)"),
                     (len(d.get("placeholder") or []), "placeholder URL(s)")]
            parts = [f"{n} {what}" for n, what in parts if n]
            if parts:
                out.append("Waiting Well: " + ", ".join(parts) + " (python3 checks/waiting_well.py)")
    asked = sum(1 for r in _jsonl(questions) if isinstance(r, dict) and r.get("status") == "new")
    if asked:
        out.append(f"{asked} new Waiting Well question(s) to answer")
    return out


def needs_you(parsed: dict, sev: dict[str, str], enquiries: int, not_sent: int | None,
              ww: list[str]) -> list[str]:
    out = []
    if parsed["summary"] is None:
        out.append("The checks did not finish: cd ~/bosly-gov && python3 runners/run_checks.py --tier fast")
    for c in parsed["checks"]:
        if c["status"] != "PASS":
            out.append(f"{c['status']} {c['id']} ({sev.get(c['id'], 'medium')})")
    if enquiries:
        out.append(f"{enquiries} new consultancy enquiry(ies)")
    if not_sent is None:
        out.append("Emails not sent: the outbox file cannot be read")
    elif not_sent:
        out.append(f"{not_sent} email(s) Bosly gave up sending (Inbox, Not sent)")
    out += ww
    if parsed["ai"]:
        out.append(f"Gov's AI tried {parsed['ai']} thing(s) in the last 24 hours: python3 runners/run_checks.py --tier fast")
    return out or ["Nothing needs you."]


# --- the rest ---------------------------------------------------------------

def next_line() -> str:
    try:
        sys.path.insert(0, str(GOV_DIR))
        from lib.next_action import next_line as nl
        return nl()
    except Exception:
        return "(could not read PLAN.md)"


def marketing() -> list[str]:
    # Jamie, 21 Dec 2026: Buffer stays off the server for now, so the
    # report cannot see what is scheduled there.
    return ["Buffer is not linked to the server: see what is scheduled in Buffer itself."]


def commits() -> list[str]:
    out = []
    for name, path in (("bosly-1.0", ACCORD_DIR), ("bosly-keep", KEEP_DIR), ("bosly-gov", GOV_DIR)):
        out.append(f"{name}:")
        r = subprocess.run(["git", "-C", str(path), "log", "--oneline", "-3"], capture_output=True, text=True)
        out += ["  " + l for l in r.stdout.splitlines()] if r.returncode == 0 else ["  (not a git repo)"]
        out.append("")
    return out[:-1]


def locations() -> list[str]:
    return [
        f"Accord:     {ACCORD_DIR}",
        f"Keep:       {KEEP_DIR}",
        f"Gov:        {GOV_DIR}",
        f"Plan:       {GOV_DIR / 'PLAN.md'}",
        f"Agreement:  {GOV_DIR / 'WORKING_AGREEMENT.md'}",
        f"Knowledge:  {KNOWLEDGE_DIR}",
        "",
        f"Run checks: cd {GOV_DIR} && python3 runners/run_checks.py --tier fast",
    ]


def section(title: str, lines: list[str]) -> list[str]:
    return [RULE, title, RULE, ""] + ["  " + l if l else "" for l in lines] + [""]


def accord(now: datetime) -> tuple[list[tuple[str, list[str]]], set[str] | None]:
    """CUSTOMERS (q169) and USAGE (q170), from Accord's database, and the ids left out of
    every count. If the database cannot be read, the sections say so and
    nothing is left out of the file counts (None)."""
    from lib import accord_counts as A
    try:
        hashes, have_list = A.test_hashes()
        ids = A.left_out_ids(hashes=hashes)
        c = A.customers(now.timestamp(), hashes=hashes)
        u = A.usage(hashes=hashes)
    except A.CannotRead as e:
        return [("CUSTOMERS", [f"Accord's database cannot be read: {e}"]), ("USAGE", ["(as above)"])], None
    return [("CUSTOMERS", A.customers_lines(c, have_list)), ("USAGE", A.usage_lines(u))], ids


def report(runner_text: str, seconds: float, now: datetime | None = None) -> str:
    parsed = parse_checks(runner_text)
    sev = severities()
    out = ["", "=" * 64, "  BOSLY — PROJECT ORIENTATION", "=" * 64, "",
           "Generated: " + (now or datetime.now(timezone.utc)).strftime("%Y-%m-%d %H:%M UTC"), ""]
    now = now or datetime.now(timezone.utc)
    before, ids = accord(now)
    for title, lines in before:
        out += section(title, lines)
    out += section("NEEDS YOU", needs_you(parsed, sev, new_enquiries(), emails_not_sent(leave_out=ids), waiting_well(now=now)))
    out += section("NEXT", [next_line()])
    out += section("MARKETING", marketing())
    out += [check_line(parsed, seconds), ""]
    out += section("RECENT COMMITS", commits())
    out += section("LOCATIONS", locations())
    out += ["=" * 64,
            "  Paste this output into a new chat.",
            "  Then paste WORKING_AGREEMENT.md.",
            "  Then a short paragraph: what you're working on.",
            "=" * 64, ""]
    return "\n".join(out)


def main() -> int:
    print("Running Gov's fast checks first (about two minutes)...", file=sys.stderr, flush=True)
    text, seconds = run_checks()
    print(report(text, seconds))
    return 0


if __name__ == "__main__":
    sys.exit(main())
