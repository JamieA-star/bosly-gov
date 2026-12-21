"""
Counts from Accord's database for the orientation report (q169).

Read only: one psql session with default_transaction_read_only on and a
15-second limit. The SQL goes in on stdin and the address in psql's own
settings, so neither shows in the process list. Only counts leave this
module. Emails are compared as md5 hashes inside the database, so no email
is ever read here, and nothing about a person is printed.

Left out of every count: the founder's account (User.isFounder) and the
test accounts Jamie lists, one sign-in email per line, in
~/.config/bosly-gov/test-accounts.txt (Jamie, 21 Dec 2026). Blank lines
and lines starting with # are skipped; case and spaces do not matter.

The billing rule is Accord's own (lib/billing/access.ts), copied here as
access_reason(). checks/orientation_customers.py runs both on the same
cases, so the copy cannot drift from Accord without failing.
"""
from __future__ import annotations

import hashlib
import os
import subprocess
from pathlib import Path
from urllib.parse import parse_qsl, unquote, urlsplit

from lib.db_url import database_url

TEST_ACCOUNTS = Path(os.environ.get("BOSLY_TEST_ACCOUNTS", str(Path.home() / ".config" / "bosly-gov" / "test-accounts.txt")))
DAY = 24 * 60 * 60
TRIAL_DAYS = 7
GRACE_DAYS = 7
PRICE_GBP = 25  # one price: £25 a month (Accord's pricing pages)


class CannotRead(Exception):
    """Accord's database could not be read. The message names no address."""


# --- the test accounts ------------------------------------------------------

def test_hashes(path: Path | None = None) -> tuple[set[str], bool]:
    """md5 of each listed email (lower case, trimmed), and whether the list exists."""
    path = path or TEST_ACCOUNTS
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return set(), False
    except OSError as e:
        raise CannotRead(f"the test-accounts list cannot be read ({e.strerror})")
    out = set()
    for line in text.splitlines():
        s = line.strip().lower()
        if s and not s.startswith("#"):
            out.add(hashlib.md5(s.encode("utf-8")).hexdigest())
    return out, True


# --- psql -------------------------------------------------------------------

def _pg_env(url: str) -> dict[str, str]:
    """The address as psql's own settings (PGHOST, PGPASSWORD, ...)."""
    u = urlsplit(url)
    env = {}
    if u.hostname:
        env["PGHOST"] = u.hostname
    if u.port:
        env["PGPORT"] = str(u.port)
    if u.username:
        env["PGUSER"] = unquote(u.username)
    if u.password:
        env["PGPASSWORD"] = unquote(u.password)
    db = unquote(u.path.lstrip("/"))
    if db:
        env["PGDATABASE"] = db
    for k, v in parse_qsl(u.query):
        if k == "host":
            env["PGHOST"] = v
        elif k == "port":
            env["PGPORT"] = v
        elif k == "sslmode":
            env["PGSSLMODE"] = v
    return env


def query(sql: str, url: str | None = None) -> list[list[str]]:
    """Rows of a read-only query, as tab-separated strings."""
    url = url if url is not None else database_url()
    if not url:
        raise CannotRead("no DATABASE_URL in the environment or Accord's .env.production")
    env = {k: v for k, v in os.environ.items() if not k.startswith("PG") and k != "DATABASE_URL"}
    env.update(_pg_env(url))
    env["PGOPTIONS"] = "-c default_transaction_read_only=on -c statement_timeout=15000"
    env["PGCONNECT_TIMEOUT"] = "5"
    env["PGAPPNAME"] = "gov-orientation"
    try:
        r = subprocess.run(["psql", "-X", "-q", "-A", "-t", "-F", "\t", "-v", "ON_ERROR_STOP=1", "-f", "-"],
                           input=sql, env=env, capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.TimeoutExpired) as e:
        raise CannotRead(f"psql did not run ({type(e).__name__})")
    if r.returncode != 0:
        first = (r.stderr or "").strip().splitlines()[:1]
        # psql's first line names the problem, not the address or password.
        raise CannotRead("psql failed: " + (first[0][:160] if first else f"exit {r.returncode}"))
    return [line.split("\t") for line in r.stdout.splitlines() if line.strip()]


def _sql_list(hashes: set[str]) -> str:
    """md5 hex strings only, so they are safe in SQL as they are."""
    safe = sorted(h for h in hashes if len(h) == 32 and all(c in "0123456789abcdef" for c in h))
    return "ARRAY[" + ",".join(f"'{h}'" for h in safe) + "]::text[]"


def left_out_sql(hashes: set[str]) -> str:
    """The ids of the accounts left out: the founder and the test accounts."""
    return f'SELECT id FROM "User" WHERE "isFounder" OR md5(lower(trim(email))) = ANY({_sql_list(hashes)})'


# --- Accord's billing rule (lib/billing/access.ts), copied ------------------

PAYING = {"active", "trialing"}
SUBSCRIBED = {"active", "trialing", "past_due", "unpaid"}


def trial_days_left(created: float | None, now: float) -> int | None:
    if created is None:
        return None
    elapsed = int((now - created) // DAY)
    return max(0, TRIAL_DAYS - elapsed)


def access_reason(founder: bool, created: float | None, status: str | None,
                  failed: float | None, locked: float | None, now: float) -> tuple[str, int | None]:
    """(reason, trial days left) exactly as accessFrom() in Accord decides it."""
    status = (status or "").lower()
    grace_ends = failed + GRACE_DAYS * DAY if failed is not None else None
    subscribed = status in SUBSCRIBED
    trial = None if subscribed else trial_days_left(created, now)
    if founder:
        return "founder", trial
    if locked is not None:
        return "locked_refund_or_dispute", trial
    if grace_ends is not None:
        if now < grace_ends and subscribed:
            return "grace", trial
        if subscribed or status == "canceled":
            return "locked_payment_failed", trial
    if status in PAYING:
        return "active", trial
    if status == "past_due":
        return "grace", trial
    if trial is not None and trial > 0:
        return "trial", trial
    return ("locked_payment_failed" if subscribed else "locked_no_subscription"), trial


# --- CUSTOMERS --------------------------------------------------------------

def _num(s: str) -> float | None:
    return float(s) if s not in ("", None) else None


def customers(now: float, url: str | None = None, hashes: set[str] | None = None) -> dict:
    hashes = hashes if hashes is not None else test_hashes()[0]
    rows = query(f'''
        SELECT (id IN ({left_out_sql(hashes)}))::int,
               extract(epoch from "createdAt"),
               coalesce(lower("subscriptionStatus"), ''),
               coalesce(extract(epoch from "paymentFailedAt")::text, ''),
               coalesce(extract(epoch from "billingLockedAt")::text, '')
        FROM "User";''', url)
    c = {"left_out": 0, "signups": 0, "signups_7d": 0, "trial": 0, "trial_days": {}, "subscribed_in_trial": 0,
         "paying": 0, "grace": 0, "paused": 0, "cancelled": 0, "trial_ended": 0, "past_trial": 0, "paying_past_trial": 0}
    for out, created, status, failed, locked in rows:
        if out == "1":
            c["left_out"] += 1
            continue
        created = _num(created)
        reason, days = access_reason(False, created, status, _num(failed), _num(locked), now)
        c["signups"] += 1
        if created is not None and now - created < 7 * DAY:
            c["signups_7d"] += 1
        if reason == "trial":
            c["trial"] += 1
            c["trial_days"][days] = c["trial_days"].get(days, 0) + 1
        elif reason == "active" and status == "trialing":
            c["subscribed_in_trial"] += 1
        elif reason == "active":
            c["paying"] += 1
        elif reason == "grace":
            c["grace"] += 1
        elif reason in ("locked_payment_failed", "locked_refund_or_dispute"):
            c["paused"] += 1
        if status == "canceled":
            c["cancelled"] += 1
        elif reason == "locked_no_subscription":
            c["trial_ended"] += 1
        if created is not None and now - created >= TRIAL_DAYS * DAY:
            c["past_trial"] += 1
            if reason in ("active", "grace"):
                c["paying_past_trial"] += 1
    return c


def customers_lines(c: dict, have_list: bool) -> list[str]:
    def days(d):
        return f"{d} day{'s' if d != 1 else ''} left"
    lines = [f"Sign-ups: {c['signups']} in all, {c['signups_7d']} in the last 7 days"]
    t = f"In trial: {c['trial']}"
    if c["trial"]:
        t += " (" + ", ".join(f"{n} with {days(d)}" for d, n in sorted(c["trial_days"].items(), reverse=True)) + ")"
    lines.append(t)
    if c["subscribed_in_trial"]:
        lines.append(f"Subscribed in their trial, first £{PRICE_GBP} at its end: {c['subscribed_in_trial']}")
    lines.append(f"Paying: {c['paying']}, about £{c['paying'] * PRICE_GBP} a month "
                 f"({c['paying']} × £{PRICE_GBP}, before Stripe's fees)")
    if c["grace"]:
        lines.append(f"Card failed, in the 7 days' grace: {c['grace']}")
    if c["paused"]:
        lines.append(f"Paused (payment failed, refund or dispute): {c['paused']}")
    lines.append(f"Cancelled: {c['cancelled']}")
    lines.append(f"Trial ended without subscribing: {c['trial_ended']}")
    if c["past_trial"]:
        pct = round(100 * c["paying_past_trial"] / c["past_trial"])
        lines.append(f"Trial to paid: {c['paying_past_trial']} of {c['past_trial']} accounts past their trial "
                     f"are paying now ({pct}%)")
    else:
        lines.append("Trial to paid: no account is past its trial yet")
    left = f"Left out: {c['left_out']} (the founder and test accounts)"
    if not have_list:
        left += ". No test-accounts list yet: ~/.config/bosly-gov/test-accounts.txt"
    lines.append(left)
    return lines


def left_out_ids(url: str | None = None, hashes: set[str] | None = None) -> set[str]:
    """Account ids (not emails) of the founder and test accounts, to leave out of file counts."""
    hashes = hashes if hashes is not None else test_hashes()[0]
    return {r[0] for r in query(left_out_sql(hashes) + ";", url)}


# --- USAGE (q170) -------------------------------------------------------------

# Synced or imported calendars are the user's other calendars, not
# appointments made in Bosly (app/api/calendar/add makes those).
NOT_MADE_IN_BOSLY = ("icloud", "ics-import")


def usage(url: str | None = None, hashes: set[str] | None = None, days: int = 7) -> dict:
    """Last `days` days, the founder and test accounts left out. Counts only:
    no text, and nothing encrypted is opened."""
    hashes = hashes if hashes is not None else test_hashes()[0]
    out = left_out_sql(hashes)
    since = f"now() - interval '{int(days)} days'"
    synced = ",".join(f"'{s}'" for s in NOT_MADE_IN_BOSLY)
    chat = f"""FROM "ActivityLog" WHERE action = 'chat_interaction' AND "createdAt" >= {since}
               AND details->>'source' = 'chat_message' AND "userId" NOT IN ({out})"""
    row = query(f"""
        SELECT
          (SELECT count(DISTINCT uid) FROM (
              SELECT "userId" AS uid FROM "UserSession" WHERE "createdAt" >= {since}
              UNION SELECT "userId" FROM "Invoice" WHERE "createdAt" >= {since}
              UNION SELECT "userId" FROM "FinanceTransaction" WHERE "createdAt" >= {since}
              UNION SELECT "userId" FROM "CalendarEvent" WHERE "createdAt" >= {since} AND source NOT IN ({synced})
              UNION SELECT "userId" FROM "ActivityLog" WHERE "createdAt" >= {since} AND action = 'chat_interaction'
            ) a WHERE uid NOT IN ({out})),
          (SELECT count(*) FROM "Invoice" WHERE "createdAt" >= {since} AND "userId" NOT IN ({out})),
          (SELECT coalesce(sum(jsonb_array_length(receipts)), 0) FROM "FinanceTransaction"
             WHERE "createdAt" >= {since} AND jsonb_typeof(receipts) = 'array' AND "userId" NOT IN ({out})),
          (SELECT count(DISTINCT coalesce("recurringGroupId", id)) FROM "CalendarEvent"
             WHERE "createdAt" >= {since} AND NOT "isDeleted" AND source NOT IN ({synced}) AND "userId" NOT IN ({out})),
          (SELECT count(*) {chat}),
          (SELECT count(*) {chat} AND details->>'answered' = 'false' AND details->>'outcome' <> 'capped'),
          (SELECT count(*) {chat} AND details->>'outcome' = 'capped');""", url)
    keys = ["active", "invoices", "receipts", "appointments", "chat", "not_answered", "capped"]
    return {k: int(v) for k, v in zip(keys, row[0])}


def usage_lines(u: dict) -> list[str]:
    lines = [
        "In the last 7 days:",
        f"Active users: {u['active']}",
        f"Invoices made: {u['invoices']}",
        f"Receipts added: {u['receipts']}",
        f"Appointments added: {u['appointments']}",
        f"Chat questions: {u['chat']}",
    ]
    nc = f"Chat questions Bosly could not answer: {u['not_answered']}"
    if u["capped"]:
        nc += f" (and {u['capped']} stopped by the usage limit)"
    return lines + [nc]
