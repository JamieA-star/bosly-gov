"""
A throwaway copy of Accord's database for checks (q169): empty, made from
Accord's own prisma/schema.prisma, so a renamed column fails the check
instead of passing it. Not a check itself; the orientation checks use it.

It runs its own PostgreSQL in a temporary folder, reachable only through a
socket in that folder (no network port), and deletes everything at the
end, however the check ends. Accord's real database is never touched.

Needs PostgreSQL's server programs (initdb, pg_ctl) and Accord's packages
(node_modules/.bin/prisma) under ACCORD_ROOT.
"""
from __future__ import annotations

import glob
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

ACCORD = Path(os.environ.get("ACCORD_ROOT", "/home/bosly_accord/bosly-1.0"))


def pg_bin() -> Path | None:
    found = sorted(glob.glob("/usr/lib/postgresql/*/bin/initdb"), key=lambda p: int(p.split("/")[4]) if p.split("/")[4].isdigit() else 0)
    return Path(found[-1]).parent if found else None


class ThrowawayAccord:
    """with ThrowawayAccord() as db: db.url, db.run(sql)"""

    def __enter__(self):
        self.bin = pg_bin()
        if self.bin is None:
            raise RuntimeError("PostgreSQL's server programs (initdb) are not installed")
        prisma = ACCORD / "node_modules" / ".bin" / "prisma"
        if not prisma.exists():
            raise RuntimeError(f"Accord's packages are not at ACCORD_ROOT ({ACCORD}/node_modules)")
        self.dir = Path(tempfile.mkdtemp(prefix="gov-accord-"))
        data = self.dir / "data"
        try:
            # Prisma only reads the schema here and never connects. It is
            # given a dummy address, never Accord's real one (q176), and so
            # works whatever DATABASE_URL the shell has.
            penv = {k: v for k, v in os.environ.items() if k != "DATABASE_URL"}
            penv["DATABASE_URL"] = "postgresql://check@localhost:1/not-used"
            ddl = subprocess.run([str(prisma), "migrate", "diff", "--from-empty", "--to-schema-datamodel",
                                  str(ACCORD / "prisma" / "schema.prisma"), "--script"],
                                 cwd=ACCORD, env=penv, capture_output=True, text=True, timeout=120)
            if ddl.returncode != 0 or "CREATE TABLE" not in ddl.stdout:
                raise RuntimeError("prisma could not make Accord's tables: " + (ddl.stderr.strip().splitlines() or ["?"])[-1][:200])
            r = subprocess.run([str(self.bin / "initdb"), "-D", str(data), "-A", "trust", "-U", "check",
                                "--no-sync", "-E", "UTF8"], capture_output=True, text=True, timeout=120)
            if r.returncode != 0:
                raise RuntimeError("initdb failed: " + r.stderr.strip()[-200:])
            r = subprocess.run([str(self.bin / "pg_ctl"), "-D", str(data), "-w", "-l", str(self.dir / "pg.log"),
                                "-o", f"-c listen_addresses='' -k {self.dir} -c fsync=off", "start"],
                               capture_output=True, text=True, timeout=60)
            if r.returncode != 0:
                raise RuntimeError("the throwaway PostgreSQL did not start")
            self.started = True
            self.url = f"postgresql://check@/postgres?host={self.dir}"
            self.run(ddl.stdout)
        except Exception:
            self.__exit__(None, None, None)
            raise
        return self

    def run(self, sql: str) -> str:
        env = {k: v for k, v in os.environ.items() if not k.startswith("PG")}
        r = subprocess.run(["psql", "-X", "-q", "-A", "-t", "-v", "ON_ERROR_STOP=1", "-h", str(self.dir),
                            "-U", "check", "-d", "postgres", "-f", "-"],
                           input=sql, env=env, capture_output=True, text=True, timeout=60)
        if r.returncode != 0:
            raise RuntimeError("SQL failed: " + r.stderr.strip()[:300])
        return r.stdout

    def __exit__(self, *exc):
        if getattr(self, "started", False):
            subprocess.run([str(self.bin / "pg_ctl"), "-D", str(self.dir / "data"), "-m", "immediate", "stop"],
                           capture_output=True, timeout=60)
            self.started = False
        if getattr(self, "dir", None) and self.dir.name.startswith("gov-accord-"):
            shutil.rmtree(self.dir, ignore_errors=True)
        return False
