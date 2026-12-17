"""
Where a check finds the database: one rule for every check (q112, 17 Dec).

The 7am run starts from cron. Its shell does not load DATABASE_URL, though
Jamie's own terminal does. Checks that read only the environment passed in
bapply and failed every time cron ran them, with COULD NOT EVALUATE: not a
breach, but nothing was being checked either.

The environment first, then the DATABASE_URL line of the app's
.env.production, as checks/email_password_plaintext.py has always done.
The address is a secret: nothing here prints it, and callers must not.
"""
from __future__ import annotations

import os
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

ENV_FILE = Path(os.environ.get("ACCORD_ROOT", "/home/bosly_accord/bosly-1.0")) / ".env.production"

# Settings for Prisma, not Postgres: psql refuses an address that has them.
PRISMA_ONLY = {"schema", "connection_limit", "pool_timeout", "pgbouncer", "socket_timeout", "statement_cache_size"}


def for_psql(url: str) -> str:
    """The same address without the settings psql does not know."""
    parts = urlsplit(url)
    keep = [(k, v) for k, v in parse_qsl(parts.query, keep_blank_values=True) if k not in PRISMA_ONLY]
    return urlunsplit(parts._replace(query=urlencode(keep)))


def database_url(env_file: Path | None = None) -> str:
    """The address for psql, or "" if there is none to be found."""
    url = os.environ.get("DATABASE_URL", "").strip()
    if not url:
        try:
            for line in (env_file or ENV_FILE).read_text(encoding="utf-8").splitlines():
                line = line.strip().removeprefix("export ")
                if line.startswith("DATABASE_URL="):
                    url = line.split("=", 1)[1].strip().strip("\"'")
        except OSError:
            url = ""
    return for_psql(url) if url else ""
