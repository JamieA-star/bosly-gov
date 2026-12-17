"""Is what is about to run the code that was committed? (q132)

A check runs the files in a repo. So a repo with a new or changed file that
could run is not checked at all: the answer is the list of those files, and
the runner refuses. Words (.md, .txt, logs) and backups do not count.

Deny by default: if git cannot answer, that is a reason to refuse.
"""

import os
import re
import subprocess
from pathlib import Path

# Never run by anything.
_HARMLESS = re.compile(r"(\.(md|txt|log|csv|png|jpe?g|svg|ico|pdf)|\.bak(-[^/]*)?|\.(orig|rej|swp))$", re.I)

# Folders where every file is run by name pattern. A file that .gitignore
# hides from git status would still be run there, so these are asked for by name.
RUN_FOLDERS = ("tests/invariants", "scripts/diagnostics", "checks", "runners")


def _git(root: Path, *args: str) -> list:
    env = {**os.environ, "GIT_OPTIONAL_LOCKS": "0", "GIT_CONFIG_NOSYSTEM": "1"}
    r = subprocess.run(["git", "-c", "core.fsmonitor=false", "-C", str(root), *args],
                       capture_output=True, timeout=60, env=env)
    if r.returncode != 0:
        raise RuntimeError((r.stderr or b"").decode("utf-8", "replace").strip()[:200] or f"git {r.returncode}")
    return [p for p in r.stdout.decode("utf-8", "surrogateescape").split("\0") if p]


def not_committed(root) -> list:
    """Files in this repo that could run and are new, changed or removed since the last commit."""
    root = Path(root)
    try:
        if Path(_git(root, "rev-parse", "--show-toplevel")[0].strip()).resolve() != root.resolve():
            return [f"{root.name}: not a git repo of its own"]
        changed = {p[3:] for p in _git(root, "status", "--porcelain=v1", "-z", "--no-renames", "--untracked-files=all")}
        folders = [f for f in RUN_FOLDERS if (root / f).is_dir()]
        if folders:
            changed |= {p for p in _git(root, "ls-files", "-z", "--others", "--", *folders) if "__pycache__/" not in p}
    except Exception as e:
        return [f"{root.name}: git could not say ({e})"]
    return sorted(p for p in changed if not _HARMLESS.search(p))
