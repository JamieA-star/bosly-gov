"""Gov's AI is kept out of Bosly Keep (q158).

KEEP-AUDIT: Gov's AI could read Keep's folder (its README has balances, and
a small database file could be read whole), propose writes there, run Keep's
tests, and so run code as the server user next to Keep. With a broker token
about to go into Keep's .env, none of that may stay.

One rule, used everywhere the AI touches files or runs checks:
nothing inside Keep's folder, and no database file anywhere.

Jamie's own runner (runners/run_checks.py) still runs Keep's tests; only the
AI's tools are fenced. Terminal Claude is not affected.
"""
from __future__ import annotations

from pathlib import Path

KEEP_ROOT = Path("/home/bosly_accord/bosly-keep")
REFUSAL = "Gov's AI does not read, write or run anything in Bosly Keep (q158)."
DATABASE_SUFFIXES = {".db", ".sqlite", ".sqlite3", ".db-journal", ".db-wal", ".db-shm"}


def in_keep(path) -> bool:
    """True when path is Keep's folder or anything inside it, links followed."""
    if path is None:
        return False
    p = Path(str(path))
    root = KEEP_ROOT.resolve()
    for candidate in (p, p.resolve() if p.is_absolute() else p):
        try:
            Path(candidate).relative_to(root)
            return True
        except ValueError:
            pass
        try:
            Path(candidate).relative_to(KEEP_ROOT)
            return True
        except ValueError:
            pass
    # "bosly-keep/..." as the tools accept it, before it is resolved.
    parts = p.parts
    return bool(parts) and not p.is_absolute() and parts[0] == KEEP_ROOT.name


def is_database(path) -> bool:
    name = Path(str(path)).name.lower()
    return any(name.endswith(s) for s in DATABASE_SUFFIXES)
