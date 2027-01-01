#!/usr/bin/env python3
"""
Check: every paid (Accord) route refuses a user without access, first,
using the one access rule.

The free/paid boundary is drawn around features, not pills, and it
cuts across prefixes. Finance is the clear case: manual invoicing
(free, the lead magnet) shares the prefix with transactions (paid).
So this check names routes explicitly — a prefix scan cannot tell
them apart.

The inbox is NOT here. It is count-gated, not feature-gated: free
for one connected account, up to five on Accord, enforced in
/api/email-connection. See accord.free_paid_boundary in PLAN.md.

billing-1 (2 Dec 2026). Access is no longer the tier. It is one rule,
lib/billing/access.ts (accessFrom): subscription status, the 7-day
grace after a failed payment, the refund/chargeback lock, the trial.
The old check passed a route if the file merely contained one of
"requireAccord", "hasAccord", "hasAccordAccess" or "subscriptionTier"
anywhere, comments included: a tier read or a comment counted as a
gate. It failed chat when chat moved from hasAccord(tier) to
accessFrom(me), the same rule. Now, stricter:

  1. The rule is one place: lib/billing/access.ts exports accessFrom
     and reads no tier; requireAccord calls accessFrom on a row read
     with BILLING_SELECT; hasAccord returns accessFrom(facts).ok.
  2. Every exported handler (GET, POST, PUT, PATCH, DELETE) of a paid
     route, comments removed, is gated BEFORE it reads the body or
     touches any other data, in one of these forms:
       a. const gate = await requireAccord(req); if (!gate.ok) ... return
       b. the user read with BILLING_SELECT, then
          const x = accessFrom(user); if (!x.ok) ... return
          or if (!hasAccord(user)) / if (!<helper>(user)) ... return,
          where <helper> in the same file returns hasAccord(...) or
          accessFrom(...).ok.
     The only exception is a handler that touches nothing: its whole
     body is `return NextResponse.json({ ok: true });`.
  3. No paid route decides on the tier (subscriptionTier compared to
     "accord").
  4. Self-check: the rules above refuse known bad shapes.

billing-2 (2 Dec 2026). Jamie decided: after the trial, without
payment, the whole workspace is locked except Pay, Export, Settings,
Delete account and sign-in. So, stricter again:

  5. Not only the 8 routes below: EVERY route under app/api that reads a
     signed-in user (getSession, getUserIdFromCookies,
     requireUserIdFromCookies, requireAccord, requireFounder) must pass
     rule 2 for every handler, unless it is on EXEMPT. EXEMPT is fixed
     here and holds only sign-in (auth/), Pay (billing/), Export
     (settings/export GET), Delete account (user/delete DELETE),
     Settings (user, user/settings, user/password, settings/branding/
     upload, account/, push/subscribe, email-connection GET and DELETE)
     and the cron jobs (cron/, CRON_SECRET), and its own self-check
     refuses anything else.
     One more since q240 (Jamie, 31 Dec 2026), and only one: outbox/not-sent
     GET. A locked person's lock screen says which of their emails did not go,
     and why; they can see nothing else, so it has to ask somewhere. It gives
     who, what about and why for that person's own unsent emails, never the
     words or a file, and nothing that is paid for. It is open only while the
     handler and lib/email/unsentEmails.ts, which picks the fields, are word
     for word what was read here (rule 7). POST there is still shut.
  6. The background jobs skip an account without access: the outbox
     cron, the IMAP sync and the reminders cron read the user with
     BILLING_SELECT and ask accessFrom before they do any work for it.
  7. The one open list of unsent emails is exactly as it was read. A change
     to it is a new decision, made here, not a side effect.
  8. The exempt list is written out twice (EXEMPT and EXEMPT_IS), so one more
     open route cannot slip in, and every other route is asked with it.

Exit 0 if every signed-in route is gated, 1 otherwise.

Run:
    python3 checks/paid_routes_gated.py
    ACCORD_ROOT=/path/to/bosly-1.0 python3 checks/paid_routes_gated.py
"""

import hashlib
import os
import re
import sys
from pathlib import Path

ACCORD = Path(os.environ.get("ACCORD_ROOT", "/home/bosly_accord/bosly-1.0"))
APP = ACCORD / "app" / "api"

# Routes that must enforce Accord. Explicit, because the boundary cuts
# across prefixes. Add a route here when it becomes paid; remove it when
# it stops being paid.
# q229 (24 Dec 2026): finance/parse-statement is gone. Statement files are
# read on the device (q214). Rule 5 would still catch it if it came back.
PAID_ROUTES = [
    "finance/categories",
    "finance/ftx",
    "finance/import-transactions",
    "finance/transactions",
    "data-health/check",
    "data-health/identities",
    "chat",
]

VERBS = ["GET", "POST", "PUT", "PATCH", "DELETE"]

# billing-2: what a locked account may still reach. Nothing else.
EXEMPT_PREFIXES = {
    "auth/": "sign-in and sign-out",
    "billing/": "Pay",
    "account/": "Settings: managed mode, revoke access",
    "cron/": "CRON_SECRET jobs (rule 6)",
}
EXEMPT = {
    "settings/export": (["GET"], "Export"),
    "user/delete": (["DELETE"], "Delete account"),
    "user": ("*", "Settings"),
    "user/settings": ("*", "Settings"),
    "user/password": ("*", "Settings"),
    "settings/branding/upload": ("*", "Settings"),
    "push/subscribe": ("*", "Settings"),
    "email-connection": (["GET", "DELETE"], "Settings"),
    "outbox/not-sent": (["GET"], "Lock screen"),
}
ALLOWED_WHY = {"Export", "Delete account", "Settings", "Lock screen"}
# Rule 8: every handler a locked account can reach outside the prefixes.
EXEMPT_IS = {
    "settings/export GET", "user/delete DELETE", "user *", "user/settings *", "user/password *",
    "settings/branding/upload *", "push/subscribe *", "email-connection GET", "email-connection DELETE",
    "outbox/not-sent GET",
}
# Rule 7: comments out, spaces made one.
UNSENT_ROUTE = "outbox/not-sent"
UNSENT_GET = (
    "{ const session = await getSession(req); "
    'if (!session?.uid) return NextResponse.json({ ok: false, error: "unauthorized" }, { status: 401 }); '
    "return NextResponse.json({ ok: true, ...unsentEmailsOf(readOutbox(), session.uid) }); }"
)
UNSENT_IMPORT = 'import { isNotSent, unsentEmailsOf, type OutboxRow } from "@/lib/email/unsentEmails";'
UNSENT_LIB = "lib/email/unsentEmails.ts"
UNSENT_LIB_SHA = "b4f9fb1fb351ec5f4182c74a1556c3276e0e6425691489ab27a0c0784c2963cb"
SIGNED_IN = re.compile(r"\b(?:getSession|getUserIdFromCookies|requireUserIdFromCookies|requireAccord|requireFounder)\s*\(")


def exempt(rel: str, verb: str):
    for p, why in EXEMPT_PREFIXES.items():
        if rel.startswith(p):
            return why
    e = EXEMPT.get(rel)
    if not e:
        return None
    verbs, why = e
    return why if verbs == "*" or verb in verbs else None


def exempt_list_problems() -> list:
    problems = []
    if sorted(EXEMPT_PREFIXES) != ["account/", "auth/", "billing/", "cron/"]:
        problems.append("exempt prefixes are not exactly auth/, billing/, account/, cron/")
    for rel, (verbs, why) in EXEMPT.items():
        if why not in ALLOWED_WHY:
            problems.append(f"exempt {rel}: '{why}' is not Pay, Export, Settings or Delete account")
    if EXEMPT["settings/export"][0] != ["GET"] or EXEMPT["user/delete"][0] != ["DELETE"]:
        problems.append("Export must be GET only and Delete account DELETE only")
    now = {f"{rel} {v}" for rel, (verbs, _) in EXEMPT.items() for v in (["*"] if verbs == "*" else verbs)}
    for x in sorted(now ^ EXEMPT_IS):
        problems.append(f"the exempt list changed: {x}")
    if exempt(UNSENT_ROUTE, "GET") != "Lock screen" or any(exempt(UNSENT_ROUTE, v) for v in VERBS if v != "GET"):
        problems.append(f"{UNSENT_ROUTE} must be open for GET only")
    if [r for r in PAID_ROUTES for v in VERBS if exempt(r, v)]:
        problems.append("a named paid route is on the exempt list")
    return problems


def squeezed(src: str) -> str:
    return " ".join(strip_comments(src).split())


def unsent_list_ok(route_src: str, lib_src: str) -> tuple:
    """Rule 7: may a locked account have this GET?"""
    if handler_ok(handlers(strip_comments(route_src)).get("GET"), set())[0]:
        return True, "gated"
    if squeezed(handlers(strip_comments(route_src)).get("GET") or "") != UNSENT_GET:
        return False, "its GET is not the one that was read"
    if UNSENT_IMPORT not in strip_comments(route_src):
        return False, "it does not use lib/email/unsentEmails.ts as read"
    if hashlib.sha256(squeezed(lib_src).encode()).hexdigest() != UNSENT_LIB_SHA:
        return False, f"{UNSENT_LIB}, which picks what is shown, is not the one that was read"
    return True, "own unsent emails: who, what about, why"


def signed_in_routes() -> list:
    out = []
    for route in sorted(APP.rglob("route.ts")):
        rel = route.parent.relative_to(APP).as_posix()
        if SIGNED_IN.search(strip_comments(route.read_text(encoding="utf-8"))):
            out.append(rel)
    return out


def jobs_skip_locked() -> list:
    problems = []
    jobs = {
        "app/api/cron/outbox/route.ts": r"if\s*\(\s*e\.userId\s*&&\s*!\s*\(\s*await\s+ownerHasAccess\(\s*e\.userId\s*\)\s*\)\s*\)",
        "app/api/cron/reminders/route.ts": r"if\s*\(\s*!\s*\(\s*await\s+ownerHasAccess\(\s*owner\s*\)\s*\)\s*\)\s*continue\s*;",
        "lib/email/imap-worker.ts": r"for\s*\(\s*const\s+account\s+of\s+accounts\s*\)\s*\{\s*if\s*\(\s*!\s*accessFrom\(\s*account\.user\s*\)\.ok\s*\)\s*continue\s*;",
    }
    for rel, skip in jobs.items():
        f = ACCORD / rel
        src = strip_comments(f.read_text(encoding="utf-8")) if f.exists() else ""
        m = re.search(skip, src)
        if not src or not m:
            problems.append(f"{rel} does not skip an account without access")
            continue
        if not re.search(r"select:\s*BILLING_SELECT\b", src) or "accessFrom(" not in src:
            problems.append(f"{rel} does not read the user with BILLING_SELECT and ask accessFrom")
        # Nothing is sent before the skip.
        send = re.search(r"await\s+sendMail\(|imap\.connect\(|sendReminder\(", src)
        if rel != "lib/email/imap-worker.ts" and send and send.start() < m.start():
            problems.append(f"{rel} sends before it asks the access rule")
    return problems


def strip_comments(src: str) -> str:
    """Remove // and /* */ comments, keeping strings (and their slashes)."""
    out = []
    i, n, quote = 0, len(src), None
    while i < n:
        c = src[i]
        d = src[i + 1] if i + 1 < n else ""
        if quote:
            out.append(c)
            if c == "\\":
                out.append(d)
                i += 2
                continue
            if c == quote:
                quote = None
            i += 1
            continue
        if c in "\"'`":
            quote = c
            out.append(c)
            i += 1
            continue
        if c == "/" and d == "/":
            while i < n and src[i] != "\n":
                i += 1
            continue
        if c == "/" and d == "*":
            i += 2
            while i < n and not (src[i] == "*" and i + 1 < n and src[i + 1] == "/"):
                if src[i] == "\n":
                    out.append("\n")
                i += 1
            i += 2
            continue
        out.append(c)
        i += 1
    return "".join(out)


def balanced(src: str, start: int) -> str:
    pairs = {"(": ")", "{": "}"}
    first = src[start] if start < len(src) else ""
    close = pairs.get(first)
    if not close:
        return ""
    depth = 0
    for i in range(start, len(src)):
        if src[i] == first:
            depth += 1
        elif src[i] == close:
            depth -= 1
            if depth == 0:
                return src[start:i + 1]
    return ""


def handlers(src: str) -> dict:
    """Exported route handlers: verb -> body text."""
    out = {}
    for verb in VERBS:
        m = re.search(r"export\s+async\s+function\s+" + verb + r"\s*\(", src)
        if not m:
            if re.search(r"export\s+(?:const|let|var)\s+" + verb + r"\b", src):
                out[verb] = None  # a form this check cannot read: fail it
            continue
        params = balanced(src, m.end() - 1)
        brace = src.find("{", m.end() - 1 + len(params))
        out[verb] = balanced(src, brace) if brace >= 0 else ""
    return out


TRIVIAL = re.compile(r"^\{\s*return\s+NextResponse\.json\(\s*\{\s*ok:\s*true\s*\}\s*\)\s*;?\s*\}$")
# Anything that reads the request or touches data.
WORK = re.compile(r"\breq\.(?:json|formData|text|arrayBuffer)\s*\(|\bprisma\.|\bfetch\s*\(|\bfs\.|\brun[A-Z]\w*\s*\(")
BILLING_READ = re.compile(r"prisma\.user\.findUnique\(\s*\{[^;]*?select:\s*(?:BILLING_SELECT\b|\{[^}]*\.\.\.BILLING_SELECT\b)", re.S)


def access_helpers(src: str) -> set:
    """Local functions that return the one rule: hasAccord(...) or accessFrom(...).ok."""
    names = set()
    for m in re.finditer(r"function\s+(\w+)\s*\(", src):
        params = balanced(src, m.end() - 1)
        brace = src.find("{", m.end() - 1 + len(params))
        body = balanced(src, brace) if brace >= 0 else ""
        if re.fullmatch(r"\{\s*return\s+(?:hasAccord\(\s*\w+\s*\)|accessFrom\(\s*\w+\s*\)\.ok)\s*;?\s*\}", body):
            names.add(m.group(1))
    return names


def gate_position(body: str, helpers: set):
    """Index where the handler refuses a user without access, or None."""
    m = re.search(r"const\s+(\w+)\s*=\s*await\s+requireAccord\(\s*req\s*\)\s*;\s*if\s*\(\s*!\s*\1\.ok\s*\)\s*\{?[^}]*?\breturn\b", body)
    if m:
        return m.start()
    read = BILLING_READ.search(body)
    if not read:
        return None
    after = body[read.end():]
    forms = [
        r"const\s+(\w+)\s*=\s*accessFrom\(\s*\w+\s*\)\s*;\s*if\s*\(\s*!\s*\1\.ok\s*\)\s*\{?[^}]*?\breturn\b",
        r"if\s*\(\s*!\s*hasAccord\(\s*\w+\s*\)\s*\)\s*\{?[^}]*?\breturn\b",
    ]
    if helpers:
        forms.append(r"if\s*\(\s*!\s*(?:" + "|".join(map(re.escape, helpers)) + r")\(\s*\w+\s*\)\s*\)\s*\{?[^}]*?\breturn\b")
    for f in forms:
        g = re.search(f, after, re.S)
        if g:
            return read.end() + g.start()
    return None


def handler_ok(body, helpers: set) -> tuple:
    if body is None:
        return False, "handler form not readable"
    if TRIVIAL.match(body.strip()):
        return True, "touches nothing"
    at = gate_position(body, helpers)
    if at is None:
        return False, "no gate from the access rule"
    # Nothing before the gate may read the request or touch data, except
    # the one user read the rule needs.
    before = body[:at]
    before = BILLING_READ.sub("", before)
    w = WORK.search(before)
    if w:
        return False, f"works before the gate: {w.group(0)}"
    return True, "gated"


def rule_is_one_place() -> list:
    problems = []
    access = ACCORD / "lib" / "billing" / "access.ts"
    gate = ACCORD / "lib" / "requireAccord.ts"
    usage = ACCORD / "lib" / "usage-tracking.ts"
    if not access.exists():
        return ["lib/billing/access.ts is missing"]
    a = strip_comments(access.read_text(encoding="utf-8"))
    if not re.search(r"export\s+function\s+accessFrom\s*\(", a):
        problems.append("lib/billing/access.ts does not export accessFrom")
    if "subscriptionTier" in a:
        problems.append("lib/billing/access.ts reads subscriptionTier")
    g = strip_comments(gate.read_text(encoding="utf-8")) if gate.exists() else ""
    if not (re.search(r"select:\s*BILLING_SELECT\b", g) and re.search(r"accessFrom\(\s*user\s*\)\.ok", g)) or "subscriptionTier" in g:
        problems.append("lib/requireAccord.ts does not decide by accessFrom on a BILLING_SELECT row")
    u = strip_comments(usage.read_text(encoding="utf-8")) if usage.exists() else ""
    if not re.search(r"export\s+function\s+hasAccord\s*\([^)]*\)[^{]*\{\s*return\s+accessFrom\(\s*\w+\s*\)\.ok\s*;?\s*\}", u):
        problems.append("lib/usage-tracking.ts hasAccord does not return accessFrom(...).ok")
    return problems


def self_check() -> list:
    """The rules must refuse known bad shapes and pass known good ones."""
    good_require = "{ const gate = await requireAccord(req); if (!gate.ok) { return NextResponse.json({}, { status: 403 }); } const b = await req.json(); }"
    good_access = "{ const me = await prisma.user.findUnique({ where: { id }, select: BILLING_SELECT }); const access = accessFrom(me); if (!access.ok) { return x; } const body = await req.json(); }"
    good_helper = "{ const user = await prisma.user.findUnique({ where: { id }, select: { id: true, ...BILLING_SELECT } }); if (!check(user)) { return x; } await runFullScan(); }"
    bad_tier = "{ const u = await prisma.user.findUnique({ where: { id }, select: { subscriptionTier: true } }); if (u.subscriptionTier !== 'accord') { return x; } }"
    bad_late = "{ const body = await req.json(); const gate = await requireAccord(req); if (!gate.ok) { return x; } }"
    bad_unchecked = "{ const gate = await requireAccord(req); const b = await req.json(); }"
    bad_comment = "{ /* requireAccord */ // hasAccord(user)\n const b = await req.json(); }"
    bad_no_select = "{ const me = await prisma.user.findUnique({ where: { id } }); const access = accessFrom(me); if (!access.ok) { return x; } }"
    helpers = access_helpers("function check(u) { return hasAccord(u); }")
    cases = [
        ("requireAccord then return", good_require, True),
        ("BILLING_SELECT read then accessFrom", good_access, True),
        ("BILLING_SELECT read then a helper over hasAccord", good_helper, True),
        ("a tier comparison", bad_tier, False),
        ("the body read before the gate", bad_late, False),
        ("requireAccord without a check", bad_unchecked, False),
        ("only comments", bad_comment, False),
        ("accessFrom on a row without BILLING_SELECT", bad_no_select, False),
        ("a ping that touches nothing", "{ return NextResponse.json({ ok: true }); }", True),
    ]
    problems = []
    for name, body, want in cases:
        got, _ = handler_ok(strip_comments(body), helpers)
        if got != want:
            problems.append(f"self-check: {name}: expected {'pass' if want else 'fail'}")
    # Rule 7 refuses the open list if it is changed in any way.
    good = 'import { isNotSent, unsentEmailsOf, type OutboxRow } from "@/lib/email/unsentEmails";\nexport async function GET(req: Request) ' + UNSENT_GET
    for name, src in (
        ("the whole outbox", good.replace("unsentEmailsOf(readOutbox(), session.uid)", "rows: readOutbox()")),
        ("somebody else's", good.replace("session.uid) });", 'new URL(req.url).searchParams.get("u")) });')),
        ("a database read beside it", good.replace("return NextResponse.json({ ok: true,", "const m = await prisma.message.findMany(); return NextResponse.json({ ok: true, m,")),
        ("no sign-in", good.replace("if (!session?.uid) return", "if (!session?.uid) void")),
    ):
        if src == good or unsent_list_ok(src, "")[1] != "its GET is not the one that was read":
            problems.append(f"self-check: the open list with {name} was let through")
    if unsent_list_ok(good, "export const unsentEmailsOf = (rows) => rows;")[0]:
        problems.append("self-check: another way of picking the fields was let through")
    if access_helpers("function check(u) { return u.subscriptionTier === 'accord'; }"):
        problems.append("self-check: a tier helper was taken for the access rule")
    return problems


def main() -> int:
    print("")
    print("Invariant: every paid route refuses first, by the one access rule")
    print("-----------------------------------------------------------------")

    failures = []
    for p in self_check() + rule_is_one_place() + exempt_list_problems() + jobs_skip_locked():
        print(f"  FAIL  {p}")
        failures.append(p)

    discovered = signed_in_routes()
    if len(discovered) < 60:
        print(f"  FAIL  only {len(discovered)} signed-in routes found under {APP}")
        failures.append("too few routes found")
    # The 8 named paid routes, then every other signed-in route.
    to_check = list(PAID_ROUTES) + [r for r in discovered if r not in PAID_ROUTES]
    for rel in to_check:
        route = APP / rel / "route.ts"
        if not route.exists():
            print(f"  MISSING  {rel}/route.ts")
            failures.append(rel + " (missing)")
            continue
        src = strip_comments(route.read_text(encoding="utf-8"))
        hs = handlers(src)
        if not hs:
            print(f"  UNGATED  {rel}: no handler found")
            failures.append(rel + " (no handler)")
            continue
        if re.search(r"subscriptionTier[^\n;]*[!=]==?\s*[\"']accord[\"']", src):
            print(f"  UNGATED  {rel}: decides on the tier")
            failures.append(rel + " (tier)")
        helpers = access_helpers(src)
        for verb, body in hs.items():
            if rel == UNSENT_ROUTE and verb == "GET":
                lib = ACCORD / UNSENT_LIB
                ok, why = unsent_list_ok(route.read_text(encoding="utf-8"), lib.read_text(encoding="utf-8") if lib.exists() else "")
                print(f"  {'OPEN' if ok and why != 'gated' else 'OK' if ok else 'UNGATED'}  {rel} GET: {why}")
                if not ok:
                    failures.append(f"{rel} GET ({why})")
                continue
            if rel not in PAID_ROUTES and exempt(rel, verb):
                print(f"  OPEN  {rel} {verb}: {exempt(rel, verb)}")
                continue
            ok, why = handler_ok(body, helpers)
            print(f"  {'OK' if ok else 'UNGATED'}  {rel} {verb}: {why}")
            if not ok:
                failures.append(f"{rel} {verb} ({why})")

    print("")
    if failures:
        print(f"  FAIL: {len(failures)} problem(s):")
        for r in failures:
            print(f"        {r}")
        print("")
    print(
        f"SUMMARY: {'PASS' if not failures else 'FAIL'} "
        f"({len(to_check)} routes, {len(failures)} problems)"
    )
    print("")
    return 0 if not failures else 1


if __name__ == "__main__":
    sys.exit(main())
