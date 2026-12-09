#!/usr/bin/env python3
"""A long build batches; a short one runs sync; the choice is recorded.

gov.the_batch_is_a_policy_not_a_flag (9 Dec 2026). The night job passed
use_batch=True for every build, so a three-step build sat in the batch
queue and the threshold was decoration. Now one rule, build.should_batch
(more than BATCH_MIN_STEPS = 10 steps), decides for run_build and for
the night job.

Pure: the build store and the model are stubbed, so nothing is written
and nothing is called.

Checks:
  1. should_batch: 3 and 10 steps -> sync; 11 -> batch; none -> sync.
  2. run_build with no use_batch: a 3-step build calls the model sync,
     an 11-step build calls it batched, and the result records it.
  3. A caller can still force it (use_batch=False on a long build).
  4. scripts/night_build.py passes should_batch(...), never a bare True.

Run:
    python3 checks/a_long_build_batches.py
"""
import re
import sys
from pathlib import Path

GOV = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GOV))


class _Stop(Exception):
    pass


def _run(build, build_loop, n_steps, **kw):
    """run_build on a fake n-step build; return the use_batch the model saw."""
    seen = {}
    fake = {"ok": True, "result": {"spec": "", "steps": [{"title": f"s{i}", "check": "x"} for i in range(n_steps)],
                                   "state": {"current": 0, "status": "running"}}}

    def fake_ask(prompt, model=None, use_batch=False, build=""):
        seen["use_batch"] = use_batch
        raise _Stop()

    saved = (build.load_build, build._load_base_spec, build_loop._ask_model)
    build.load_build = lambda name: fake
    build._load_base_spec = lambda: []
    build_loop._ask_model = fake_ask
    try:
        build_loop.run_build("check-long-build-batches", **kw)
    except _Stop:
        pass
    finally:
        build.load_build, build._load_base_spec, build_loop._ask_model = saved
    return seen.get("use_batch")


def main() -> int:
    print("")
    print("Invariant: a long build batches, a short one runs sync")
    print("-" * 52)
    ok = True
    try:
        from routers import build, build_loop
    except Exception as e:
        print(f"  FAIL: cannot import: {e}")
        print("SUMMARY: FAIL")
        return 1

    # 1. The rule.
    sb = getattr(build, "should_batch", None)
    r1 = bool(sb) and sb([0] * 3) is False and sb([0] * 10) is False and sb([0] * 11) is True and sb(None) is False
    print(f"  should_batch: 3 sync, 10 sync, 11 batch, none sync: {r1}")
    ok = ok and r1

    # 2. run_build follows it.
    if sb:
        short = _run(build, build_loop, 3)
        long_ = _run(build, build_loop, 11)
        r2 = short is False and long_ is True
        print(f"  run_build: 3 steps -> {short}, 11 steps -> {long_}: {r2}")
        ok = ok and r2
        src = (GOV / "routers" / "build_loop.py").read_text(encoding="utf-8")
        r2b = bool(re.search(r'"use_batch":\s*use_batch', src))
        print(f"  the result records the choice: {r2b}")
        ok = ok and r2b

        # 3. A caller can force it.
        forced = _run(build, build_loop, 11, use_batch=False)
        r3 = forced is False
        print(f"  use_batch=False on 11 steps -> {forced}: {r3}")
        ok = ok and r3

    # 4. The night job uses the rule.
    night = (GOV / "scripts" / "night_build.py").read_text(encoding="utf-8")
    code = "\n".join(l for l in night.splitlines() if not l.strip().startswith("#"))
    r4 = bool(re.search(r"run_build\([^)]*use_batch=_?build\.should_batch\(", code)) and not re.search(r"use_batch\s*=\s*True", code)
    print(f"  night_build uses should_batch, not True: {r4}")
    ok = ok and r4

    print("")
    print("SUMMARY: " + ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
