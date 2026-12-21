#!/usr/bin/env python3
"""
Bosly Gov v4 - Consent Store (with transactional apply + backup cleanup P4)
"""

from __future__ import annotations

import difflib
import hashlib
import hmac
import json
import os
import re
import secrets
import time
import unicodedata
from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from lib.ai_log import log_attempt, mask_addresses
from lib.keep_fence import REFUSAL as KEEP_REFUSAL, in_keep, is_database

PENDING_DIR = Path("/mnt/bosly/bosly-data/governor/pending")
PENDING_FILE = PENDING_DIR / "pending.json"
LOG_FILE = PENDING_DIR / "consent-log.jsonl"

# q158: Bosly Keep is not a write root. Gov's AI never writes there.
ALLOWED_WRITE_ROOTS = [
    Path("/home/bosly_accord/bosly-1.0").resolve(),
    Path("/home/bosly_accord/bosly-gov").resolve(),
]

DENY_PATH_PATTERNS = [
    re.compile(r"(^|/)\.env(\.|$)"),
    re.compile(r"(^|/)id_rsa(\.|$)"),
    re.compile(r"(^|/)authorized_keys$"),
    re.compile(r"(^|/)shadow$"),
    re.compile(r"(^|/)passwd$"),
    re.compile(r"(^|/)etc/"),
    # Extended 16 Sept 2026 — standard sensitive set
    re.compile(r"\.pem$"),
    re.compile(r"\.p12$"),
    re.compile(r"\.pfx$"),
    re.compile(r"(^|/)\.ssh/"),
    re.compile(r"(^|/)\.gnupg/"),
    re.compile(r"(^|/)\.aws/credentials$"),
    re.compile(r"(^|/)\.npmrc$"),
    re.compile(r"(^|/)\.pypirc$"),
    re.compile(r"(^|/)\.git/config$"),
    re.compile(r"(^|/)credentials$"),
]

# q132 (Jamie, 17 Dec 2026): folders whose files get run. Terminal Claude
# only: the AI can never write here, not even with an approval.
EXECUTED_DIRS = {"test", "tests", "__tests__", "scripts", "runners", "checks", "bin", "manifests",
                 "prisma", "migrations", "patches", "node_modules", "__pycache__"}
EXECUTED_FILES = re.compile(
    r"(\.(sh|bash|zsh|py|pyc|pl|rb|mjs|cjs|node|so|sql|ya?ml|toml)"
    r"|^(package|package-lock|npm-shrinkwrap|[tj]sconfig[^/]*)\.json"
    r"|\.config\.[a-z]+|^(makefile|dockerfile|procfile))$", re.I)
WORDS = {".md", ".txt"}


def never_writable(path: Path) -> str:
    """Why the AI may never write this file, or "". path is resolved."""
    if in_keep(path):
        return KEEP_REFUSAL
    if is_database(path):
        return "database files are never written"
    for root in ALLOWED_WRITE_ROOTS:
        try:
            parts = path.relative_to(root).parts
            break
        except ValueError:
            continue
    else:
        return "it is outside the three repos"
    if not parts:
        return "it is a whole repo"
    if any(p.startswith(".") for p in parts):
        return "hidden files and folders are never written"
    if path.suffix.lower() in WORDS and not any(p.lower() in EXECUTED_DIRS for p in parts[:-1]):
        return ""
    # Gov runs itself: its code, its page and its settings hold this gate.
    if root.name == "bosly-gov":
        return "in Gov only .md and .txt files can be written"
    if any(p.lower() in EXECUTED_DIRS for p in parts[:-1]):
        return "its folder holds files that are run"
    if len(parts) == 1:
        return "files at the top of a repo are run or set things up"
    if EXECUTED_FILES.search(path.name) or (path.exists() and os.access(path, os.X_OK)):
        return "it is a file that is run"
    return ""


MAX_FILE_SIZE_BYTES = 2 * 1024 * 1024
PENDING_TTL_HOURS = 24
BACKUP_RETENTION_DAYS = 7
BACKUP_SUFFIX = ".bosly.bak"


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _now_iso() -> str:
    return _now().isoformat()


def _ensure_dirs() -> None:
    PENDING_DIR.mkdir(parents=True, exist_ok=True)


def _short_token(nbytes: int = 6) -> str:
    return secrets.token_urlsafe(nbytes).replace("-", "").replace("_", "")[:10]


def _atomic_write_json(path: Path, data: Dict[str, Any]) -> None:
    tmp = path.with_suffix(path.suffix + ".tmp")
    with tmp.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    os.replace(tmp, path)


def _append_log(event: Dict[str, Any]) -> None:
    _ensure_dirs()
    with LOG_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(event, ensure_ascii=False) + "\n")


def _read_pending_file() -> Optional[Dict[str, Any]]:
    if not PENDING_FILE.exists():
        return None
    try:
        with PENDING_FILE.open("r", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, dict):
            return None

        created_at = str(data.get("created_at") or "")
        if created_at:
            try:
                dt = datetime.fromisoformat(created_at.replace("Z", "+00:00"))
                if _now() - dt > timedelta(hours=PENDING_TTL_HOURS):
                    _append_log({"ts": _now_iso(), "event": "expired", "token": data.get("token")})
                    _clear_pending_file()
                    return None
            except Exception:
                pass

        return data
    except Exception:
        return None


def _clear_pending_file() -> None:
    try:
        if PENDING_FILE.exists():
            PENDING_FILE.unlink()
    except Exception:
        pass


def _is_allowed_path(path_str: str) -> Tuple[bool, str]:
    if not path_str or not isinstance(path_str, str):
        return False, "Missing file path."
    p = Path(path_str)
    if not p.is_absolute():
        return False, f"Path must be absolute: {path_str}"
    try:
        resolved = p.resolve()
    except Exception:
        return False, f"Invalid path: {path_str}"

    for pat in DENY_PATH_PATTERNS:
        if pat.search(str(resolved)):
            return False, f"Blocked sensitive path: {resolved}"

    why = never_writable(resolved)
    if why:
        return False, f"Only terminal Claude can write {resolved}: {why}."
    return True, ""


def _safe_write_file(path_str: str, content: str, mode: str = "overwrite") -> Dict[str, Any]:
    ok, reason = _is_allowed_path(path_str)
    if not ok:
        return {"ok": False, "path": path_str, "error": reason}

    encoded = (content or "").encode("utf-8", errors="replace")
    if len(encoded) > MAX_FILE_SIZE_BYTES:
        return {
            "ok": False,
            "path": path_str,
            "error": f"Content too large ({len(encoded)} bytes > {MAX_FILE_SIZE_BYTES}).",
        }

    target = Path(path_str)
    target.parent.mkdir(parents=True, exist_ok=True)

    backup_path = str(target) + BACKUP_SUFFIX
    try:
        old_content = ""
        if target.exists():
            old_content = target.read_text(encoding="utf-8", errors="replace")
            Path(backup_path).write_text(old_content, encoding="utf-8", errors="replace")

        if mode == "append":
            with target.open("a", encoding="utf-8") as f:
                f.write(content or "")
        else:
            with target.open("w", encoding="utf-8") as f:
                f.write(content or "")
    except Exception as e:
        return {"ok": False, "path": path_str, "error": str(e)}

    return {
        "ok": True,
        "path": path_str,
        "bytes_written": len(encoded),
        "mode": mode,
        "backup_path": backup_path if os.path.exists(backup_path) else None,
    }


def _cleanup_old_backups() -> Dict[str, Any]:
    cutoff_epoch = time.time() - (BACKUP_RETENTION_DAYS * 24 * 60 * 60)
    removed = 0
    errors = 0
    scanned = 0

    roots = [r for r in ALLOWED_WRITE_ROOTS if r.exists() and r.is_dir()]
    for root in roots:
        for base, dirs, files in os.walk(root):
            dirs[:] = [d for d in dirs if d not in {".git", "node_modules", ".next", "dist", "build", "__pycache__"}]
            for f in files:
                if not f.endswith(BACKUP_SUFFIX):
                    continue
                scanned += 1
                p = Path(base) / f
                try:
                    st = p.stat()
                    if st.st_mtime < cutoff_epoch:
                        p.unlink(missing_ok=True)
                        removed += 1
                except Exception:
                    errors += 1

    return {"scanned": scanned, "removed": removed, "errors": errors, "retention_days": BACKUP_RETENTION_DAYS}


def _extract_file_ops(payload: Dict[str, Any]) -> List[Dict[str, Any]]:
    ops: List[Dict[str, Any]] = []
    raw_ops = payload.get("file_ops")

    if isinstance(raw_ops, list):
        for op in raw_ops:
            if not isinstance(op, dict):
                continue
            path = str(op.get("path", "")).strip()
            content = op.get("content", "")
            mode = str(op.get("mode", "overwrite")).strip().lower()
            if mode not in ("overwrite", "append"):
                mode = "overwrite"
            if path:
                ops.append({"path": path, "content": str(content), "mode": mode})
        if ops:
            return ops

    proposed = str(payload.get("proposed_text", "") or "")
    if not proposed:
        return ops

    pattern = re.compile(r"(?ms)^\s*FILE:\s*(?P<path>/[^\n]+)\n\s*<<<\n(?P<content>.*?)\n\s*>>>\s*$")
    for match in pattern.finditer(proposed):
        path = match.group("path").strip()
        content = match.group("content")
        ops.append({"path": path, "content": content, "mode": "overwrite"})
    return ops


def _public_pending_view(data: Dict[str, Any]) -> Dict[str, Any]:
    payload = data.get("payload", {}) if isinstance(data.get("payload"), dict) else {}
    file_ops = _extract_file_ops(payload)

    return {
        "token": data.get("token"),
        "created_at": data.get("created_at"),
        "expires_at": data.get("expires_at"),
        "summary": data.get("summary") or "Pending action awaiting consent.",
        "type": data.get("type"),
        "request_id": data.get("request_id"),
        "has_file_ops": bool(file_ops),
        "file_ops_preview": [{"path": op.get("path"), "mode": op.get("mode", "overwrite")} for op in file_ops[:10]],
        "meta": payload.get("meta", {}) if isinstance(payload.get("meta"), dict) else {},
    }


def create_pending_action(payload: Dict[str, Any]) -> Dict[str, str]:
    _ensure_dirs()
    token = _short_token()
    created_at = _now()
    expires_at = created_at + timedelta(hours=PENDING_TTL_HOURS)

    record = {
        "token": token,
        "created_at": created_at.isoformat(),
        "expires_at": expires_at.isoformat(),
        "type": str(payload.get("type", "pending_action")),
        "summary": str(payload.get("summary", "Pending action awaiting consent.")),
        "request_id": str(payload.get("request_id", "")),
        "payload": payload,
    }

    _atomic_write_json(PENDING_FILE, record)
    _append_log({
        "ts": _now_iso(),
        "event": "created",
        "token": token,
        "summary": record["summary"],
        "request_id": record["request_id"],
    })
    return {"token": token}


def get_pending_action() -> Optional[Dict[str, Any]]:
    data = _read_pending_file()
    if not data:
        return None
    return _public_pending_view(data)


def approve_pending_action(token: str) -> Dict[str, Any]:
    data = _read_pending_file()
    if not data:
        return {"ok": False, "error": "No pending action."}
    if str(data.get("token")) != str(token):
        return {"ok": False, "error": "Invalid token."}

    payload = data.get("payload", {})
    if not isinstance(payload, dict):
        return {"ok": False, "error": "Invalid pending payload."}

    file_ops = _extract_file_ops(payload)
    if not file_ops:
        _clear_pending_file()
        _append_log({
            "ts": _now_iso(),
            "event": "approved_noop",
            "token": token,
            "reason": "No safe file operations parsed.",
        })
        return {
            "ok": False,
            "action": "approve",
            "token": token,
            "error": "No executable safe file operations found in pending action.",
            "cleared": True,
        }

    results: List[Dict[str, Any]] = []
    backups: List[Dict[str, Any]] = []
    all_ok = True

    # Pre-validation + snapshot
    for op in file_ops:
        path_str = op.get("path", "")
        ok, reason = _is_allowed_path(path_str)
        if not ok:
            results.append({"ok": False, "path": path_str, "error": reason})
            all_ok = False
            continue
        target = Path(path_str)
        prev_exists = target.exists()
        prev_content = ""
        if prev_exists:
            try:
                prev_content = target.read_text(encoding="utf-8", errors="replace")
            except Exception as e:
                results.append({"ok": False, "path": path_str, "error": f"Failed reading existing file for backup: {e}"})
                all_ok = False
                continue
        backups.append({"path": path_str, "existed": prev_exists, "content": prev_content})

    if not all_ok:
        _clear_pending_file()
        cleanup = _cleanup_old_backups()
        _append_log({
            "ts": _now_iso(),
            "event": "approved_failed_precheck",
            "token": token,
            "results": results,
            "backup_cleanup": cleanup,
        })
        return {
            "ok": False,
            "action": "approve",
            "token": token,
            "executed": 0,
            "results": results,
            "rolled_back": True,
            "backup_cleanup": cleanup,
            "cleared": True,
        }

    # Apply all writes
    apply_failed = False
    failure_reason = ""
    for op in file_ops:
        result = _safe_write_file(path_str=op["path"], content=op["content"], mode=op.get("mode", "overwrite"))
        results.append(result)
        if not result.get("ok"):
            apply_failed = True
            all_ok = False
            failure_reason = str(result.get("error") or "write failed")
            break

    rolled_back = False
    if apply_failed:
        rolled_back = True
        for b in backups:
            p = Path(b["path"])
            try:
                if b["existed"]:
                    p.parent.mkdir(parents=True, exist_ok=True)
                    p.write_text(b["content"], encoding="utf-8", errors="replace")
                else:
                    if p.exists():
                        p.unlink()
            except Exception as e:
                results.append({"ok": False, "path": b["path"], "error": f"Rollback failed: {e}"})

    _clear_pending_file()
    cleanup = _cleanup_old_backups()
    _append_log({
        "ts": _now_iso(),
        "event": "approved",
        "token": token,
        "ok": all_ok,
        "file_ops_count": len(file_ops),
        "rolled_back": rolled_back,
        "backup_cleanup": cleanup,
        "results": results,
    })

    return {
        "ok": all_ok,
        "action": "approve",
        "token": token,
        "executed": len(file_ops) if all_ok else 0,
        "results": results,
        "rolled_back": rolled_back,
        "backup_cleanup": cleanup,
        "error": None if all_ok else failure_reason,
        "cleared": True,
    }


def deny_pending_action(token: str) -> Dict[str, Any]:
    data = _read_pending_file()
    if not data:
        return {"ok": False, "error": "No pending action."}
    if str(data.get("token")) != str(token):
        return {"ok": False, "error": "Invalid token."}

    _clear_pending_file()
    _append_log({
        "ts": _now_iso(),
        "event": "denied",
        "token": token,
        "request_id": data.get("request_id", ""),
    })
    return {"ok": True, "action": "deny", "token": token, "cleared": True}


# ---------------------------------------------------------------------------
# One file the AI wants to write (q132): write_file and patch_file
# ---------------------------------------------------------------------------
# Each proposal is its own file, so a second one never replaces the first
# under Jamie's finger. The page shows `diff`, which is made here from the
# exact text that will be written. Nothing is written until it is approved,
# once, with its token. The token is never given to the model.

# bosly-lockdown (bin/bosly-lockdown, q137) leaves this while Bosly is locked:
# nothing is written or sent, approved or not.
LOCK_FLAG = Path("/mnt/bosly/bosly-data/.data/governor/lockdown.flag")
LOCKED = "Bosly is locked down. Unlock it first: bosly-lockdown --unlock"
EMAIL_LOG = Path("/mnt/bosly/bosly-data/.data/governor/email-sends.jsonl")
MAX_EMAIL_CHARS = 50_000
# One plain address. No list, no name in front, nothing a mail server could
# read as a second address.
ONE_ADDRESS = re.compile(r"[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]{1,64}@(?:[A-Za-z0-9-]+\.)+[A-Za-z0-9-]{2,}")
WRITE_TTL_MINUTES = 60
MAX_WAITING = 20
MAX_REVIEW_BYTES = 400_000
WAITING = "WAITING FOR APPROVAL"


def _writes_dir() -> Path:
    d = PENDING_DIR / "writes"
    d.mkdir(parents=True, exist_ok=True, mode=0o700)
    return d


def _sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def _plain(line: str) -> str:
    """A line with every character that cannot be seen written out, so a diff
    cannot look like something it is not (hidden or right-to-left characters)."""
    return "".join(c if c == "\t" or not (unicodedata.category(c) in ("Cc", "Cf", "Cs", "Co", "Cn", "Zl", "Zp"))
                   else f"<U+{ord(c):04X}>" for c in line)


def make_diff(name: str, before: Optional[str], after: str) -> str:
    def rows(t: str) -> List[str]:
        out = t.split("\n")
        if out[-1] == "":
            out.pop()
        elif t:
            out[-1] += "  <no new line at the end>"
        return [_plain(x) for x in out]
    old = "(new file)" if before is None else name
    return "\n".join(difflib.unified_diff(rows(before or ""), rows(after), old, name, lineterm="", n=3))


def _read_write(wid: str) -> Optional[Dict[str, Any]]:
    """A waiting proposal, or None: unknown, used, expired or unreadable."""
    if not re.fullmatch(r"[0-9a-f]{16}", str(wid or "")):
        return None
    f = _writes_dir() / f"{wid}.json"
    try:
        d = json.loads(f.read_text(encoding="utf-8"))
        if datetime.fromisoformat(d["expires_at"]) > _now():
            return d
        os.unlink(f)
        log_attempt(d.get("kind", "write"), "expired", mask_addresses(d["path"]), "nobody approved it in time", id=wid)
    except (OSError, ValueError, KeyError, TypeError):
        pass
    return None


def list_writes() -> List[Dict[str, Any]]:
    """What is waiting, oldest first, with the exact diff. For Gov's page only."""
    found = [_read_write(f.stem) for f in _writes_dir().glob("*.json")]
    keep = ("id", "token", "path", "new_file", "diff", "diff_sha", "created_at", "expires_at", "added", "removed")
    return sorted(({**{k: d[k] for k in keep}, "kind": d.get("kind", "write")} for d in found if d), key=lambda d: d["created_at"])


def propose_write(path: str, content: str) -> Dict[str, Any]:
    """Keep a write for Jamie to look at. Writes nothing in any repo."""
    ok, reason = _is_allowed_path(str(path))
    if not ok:
        return {"ok": False, "error": reason}
    target = Path(path).resolve()
    if not isinstance(content, str):
        return {"ok": False, "error": "content must be text"}
    try:
        after = content.encode("utf-8")
        before = target.read_bytes() if target.exists() else None
        old_text = before.decode("utf-8") if before is not None else None
    except (OSError, UnicodeError) as e:
        return {"ok": False, "error": f"cannot show a diff for {target}: {type(e).__name__}"}
    if len(after) > MAX_REVIEW_BYTES or len(before or b"") > MAX_REVIEW_BYTES:
        return {"ok": False, "error": f"too big to review (max {MAX_REVIEW_BYTES} bytes)"}
    if before == after:
        return {"ok": False, "error": "that is already what the file says; nothing to write"}
    waiting = list_writes()
    diff = make_diff(target.name, old_text, content)
    same = next((w for w in waiting if w["path"] == str(target) and w["diff_sha"] == _sha(diff.encode("utf-8"))), None)
    if same is None and len(waiting) >= MAX_WAITING:
        return {"ok": False, "error": f"{MAX_WAITING} writes are already waiting for Jamie. Ask for those first."}
    wid = same["id"] if same else secrets.token_hex(8)
    if same is None:
        now = _now()
        lines = diff.split("\n")[2:]
        rec = {
            "id": wid, "token": secrets.token_urlsafe(32), "path": str(target), "new_file": before is None,
            "before_sha": _sha(before) if before is not None else None, "content": content, "diff": diff,
            "diff_sha": _sha(diff.encode("utf-8")),
            "added": sum(x.startswith("+") for x in lines), "removed": sum(x.startswith("-") for x in lines),
            "created_at": now.isoformat(), "expires_at": (now + timedelta(minutes=WRITE_TTL_MINUTES)).isoformat(),
        }
        log_attempt("write", "waiting", str(target), id=wid, added=rec["added"], removed=rec["removed"])
        _atomic_write_json(_writes_dir() / f"{wid}.json", rec)
    return {
        "ok": False, "waiting": True,
        "error": f"{WAITING}. Nothing has been written. Jamie sees the diff on Gov's page and approves or "
                 "denies it there. Do not try again and do not say it is done.",
        "result": {"id": wid, "path": str(target)},
    }


def propose_email(to: str, subject: str, body: str) -> Dict[str, Any]:
    """Keep an email for Jamie to look at (q135). Sends nothing."""
    to, subject = str(to or "").strip(), str(subject or "").strip()
    if not ONE_ADDRESS.fullmatch(to):
        return {"ok": False, "error": f"{to!r} is not one valid email address"}
    if not subject or re.search(r"[\r\n]", subject):
        return {"ok": False, "error": "subject is required, on one line"}
    if not isinstance(body, str) or not body.strip():
        return {"ok": False, "error": "body is empty"}
    if len(body) > MAX_EMAIL_CHARS:
        return {"ok": False, "error": f"body is {len(body)} characters (max {MAX_EMAIL_CHARS})"}
    shown = "\n".join([f"To: {to}", f"Subject: {_plain(subject)}", "", *(_plain(x) for x in body.replace("\r\n", "\n").split("\n"))])
    # What was read is what is sent: the fingerprint covers the real text too.
    sha = _sha(json.dumps([to, subject, body, shown]).encode("utf-8"))
    waiting = list_writes()
    same = next((w for w in waiting if w["diff_sha"] == sha), None)
    if same is None and len(waiting) >= MAX_WAITING:
        return {"ok": False, "error": f"{MAX_WAITING} things are already waiting for Jamie. Ask for those first."}
    wid = same["id"] if same else secrets.token_hex(8)
    if same is None:
        now = _now()
        log_attempt("email", "waiting", mask_addresses(to), id=wid)
        _atomic_write_json(_writes_dir() / f"{wid}.json", {
            "kind": "email", "id": wid, "token": secrets.token_urlsafe(32), "path": f"Email to {to}", "new_file": False,
            "to": to, "subject": subject, "body": body, "diff": shown, "diff_sha": sha, "added": 0, "removed": 0,
            "created_at": now.isoformat(), "expires_at": (now + timedelta(minutes=WRITE_TTL_MINUTES)).isoformat(),
        })
    return {
        "ok": False, "waiting": True,
        "error": f"{WAITING}. Nothing has been sent. Jamie reads the whole email on Gov's page and sends or "
                 "denies it there. Do not try again and do not say it is sent.",
        "result": {"id": wid, "to": to},
    }


def _send_approved(d: Dict[str, Any]) -> Dict[str, Any]:
    """Send one approved email. Only approve_write calls this, after the claim."""
    from lib.alert import send_email
    log_attempt("email", "approved", mask_addresses(d["to"]), id=d["id"])
    status, why = "sent", ""
    try:
        send_email(to=d["to"], subject=d["subject"], body=d["body"])
    except Exception as e:
        status, why = "failed", type(e).__name__
    try:
        EMAIL_LOG.parent.mkdir(parents=True, exist_ok=True)
        with EMAIL_LOG.open("a", encoding="utf-8") as f:
            f.write(json.dumps({"ts": _now_iso(), "to": d["to"], "subject": d["subject"], "body_chars": len(d["body"]),
                                "body": d["body"], "status": status, "detail": why}) + "\n")
    except OSError:
        pass  # the approval is already in the day's report
    if status == "failed":
        log_attempt("email", "failed", mask_addresses(d["to"]), why, id=d["id"])
        return {"ok": False, "error": f"The mail server did not take it ({why}). It has probably not gone. Ask for it again to retry.", "path": d["path"]}
    return {"ok": True, "sent": True, "path": d["path"]}


def _claim_write(wid: str, token: str) -> Optional[Dict[str, Any]]:
    """Take a proposal, once. The second of two presses gets None."""
    d = _read_write(wid)
    if not d or not token or not hmac.compare_digest(str(d["token"]).encode(), str(token).encode()):
        return None
    try:
        os.unlink(_writes_dir() / f"{wid}.json")
    except FileNotFoundError:
        return None
    return d


NOT_WAITING = "That is not waiting any more: it was used, denied or too old. Nothing was written or sent."


def deny_write(wid: str, token: str) -> Dict[str, Any]:
    d = _claim_write(wid, token)
    if not d:
        return {"ok": False, "error": NOT_WAITING}
    log_attempt(d.get("kind", "write"), "denied", mask_addresses(d["path"]), id=wid)
    return {"ok": True, "denied": True, "path": d["path"]}


def approve_write(wid: str, token: str, diff_sha: str) -> Dict[str, Any]:
    """Write one approved file, or send one approved email. Everything is checked again: time has passed.

    diff_sha is the fingerprint of the diff that was on the page, so what is
    written is what was read.
    """
    if LOCK_FLAG.exists():
        return {"ok": False, "error": LOCKED}
    d = _claim_write(wid, token)
    if not d:
        return {"ok": False, "error": NOT_WAITING}
    email = d.get("kind") == "email"

    def refuse(why: str) -> Dict[str, Any]:
        log_attempt("email" if email else "write", "refused", mask_addresses(d["path"]), why, id=wid)
        return {"ok": False, "error": f"Nothing was {'sent' if email else 'written'}: {why}", "path": d["path"]}

    if not hmac.compare_digest(str(d["diff_sha"]).encode(), str(diff_sha or "").encode()):
        return refuse("what was on the page was not this one. Look again.")
    if email:
        return _send_approved(d)
    target = Path(d["path"])
    ok, reason = _is_allowed_path(d["path"])
    if not ok or target.resolve() != target:
        return refuse(reason or "the path leads somewhere else now")
    try:
        now_sha = _sha(target.read_bytes()) if target.exists() else None
    except OSError as e:
        return refuse(f"the file cannot be read ({type(e).__name__})")
    if now_sha != d["before_sha"]:
        return refuse("the file has changed since. Ask the AI to look again.")
    # Recorded first: what cannot be recorded does not happen.
    log_attempt("write", "approved", d["path"], id=wid, added=d["added"], removed=d["removed"])
    tmp = target.with_name(f"{target.name}.{wid}.bak-tmp")
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        with tmp.open("xb") as f:
            f.write(d["content"].encode("utf-8"))
        if now_sha is not None:
            os.chmod(tmp, target.stat().st_mode & 0o666)
        os.replace(tmp, target)
    except OSError as e:
        tmp.unlink(missing_ok=True)
        return refuse(f"the disk refused ({type(e).__name__})")
    return {"ok": True, "written": True, "path": d["path"]}
