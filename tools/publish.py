"""Merge this racer's progress with GitHub's and push it.

Two racers (GitHub Actions and the local Mac) solve the same puzzle at once.
Each keeps its own progress in state/day_XX.json and its code in
work/day_XX.py, both gitignored. Publishing:

1. fetches origin/main and resets this checkout to it (everything tracked
   that it writes is derived, so nothing is lost);
2. merges: for each part, the earliest accepted time wins; the solution file
   comes from whoever got part 2 accepted first (or part 1, before then);
3. commits and pushes, retrying from step 1 if the other racer pushed first.

Only runs when AOC_PUBLISH=1 (set by race.sh), because step 1 throws away
uncommitted changes: never run it in a working copy you're editing.
With --animation it commits animations/ instead of a solve.
"""

import argparse
import fcntl
import json
import os
import shutil
import subprocess

from aoclib import ROOT, day_id, load_results, load_state, parse_args, racer, results_path
from readme import update_readme

ATTEMPTS = 6


def git(*args: str, check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(ROOT), *args], check=check, capture_output=True, text=True)


def merge(results: dict | None, state: dict, me: str) -> tuple[dict, str | None]:
    """Merge this racer's state into the committed results; return (results, solution owner)."""
    results = results or {"year": state["year"], "day": state["day"]}
    for key in ("unlock", "title"):
        if state.get(key) and not results.get(key):
            results[key] = state[key]
    racers = results.setdefault("racers", {})
    racers[me] = {k: v for k, v in state.items() if k not in ("year", "day", "title", "racer")}

    parts = {}
    for part in ("1", "2"):
        accepted = [
            (info["parts"][part].get("late", False), info["parts"][part]["accepted_at"], name)
            for name, info in racers.items()
            if info.get("parts", {}).get(part, {}).get("accepted_at")
        ]
        if accepted:
            _, _, winner = min(accepted)
            won = racers[winner]["parts"][part]
            parts[part] = {"racer": winner, "accepted_at": won["accepted_at"], "seconds": won.get("seconds")}
    results["parts"] = parts
    owner = (parts.get("2") or parts.get("1") or {}).get("racer")
    return results, owner


def publish_solve(year: int, day: int) -> str | None:
    """Write the merged results (and our solution, if it won). Returns a commit message."""
    name = day_id(day)
    me = racer()
    state = load_state(year, day)
    previous = load_results(year, day) or {}
    already = previous.get("racers", {}).get(me, {}).get("parts", {})
    results, owner = merge(previous or None, state, me)
    results_path(day).parent.mkdir(exist_ok=True)
    results_path(day).write_text(json.dumps(results, indent=2) + "\n")

    work = ROOT / "work" / f"{name}.py"
    if owner == me and work.exists():
        shutil.copy(work, ROOT / "solutions" / f"{name}.py")
    update_readme()

    git("add", "results", "solutions", "README.md")
    # Name only the parts newly accepted since this racer's last publish
    new = [
        p
        for p in ("1", "2")
        if state["parts"].get(p, {}).get("accepted_at")
        and not already.get(p, {}).get("accepted_at")
    ]
    if not new:
        return f"Day {day}: update from {me}"
    late = all(state["parts"][p].get("late") for p in new)
    return f"Day {day}: part {' and '.join(new)} by {me}" + (" (after the other racer)" if late else "")


def publish_animation(day: int) -> str:
    update_readme()
    git("add", "animations", "README.md")
    return f"Day {day}: animation"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--animation", action="store_true")
    args = parse_args(__doc__, parser)
    if os.environ.get("AOC_PUBLISH") != "1":
        print("Not publishing: AOC_PUBLISH is not 1 (see this script's docstring).")
        return
    # Publishing resets tracked files to origin/main. Race clones and CI never have edits of
    # their own, but make animate runs in your working copy: refuse rather than lose edits.
    if git("status", "--porcelain", "--untracked-files=no").stdout.strip():
        raise SystemExit("Not publishing: commit or stash the uncommitted changes here first")

    lock_file = ROOT / "state" / ".publish.lock"
    lock_file.parent.mkdir(exist_ok=True)
    with lock_file.open("w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        for attempt in range(1, ATTEMPTS + 1):
            git("fetch", "--quiet", "origin", "main")
            git("reset", "--quiet", "--hard", "origin/main")
            if args.animation:
                message = publish_animation(args.day)
            else:
                message = publish_solve(args.year, args.day)
            if git("diff", "--cached", "--quiet", check=False).returncode == 0:
                print("Nothing new to publish")
                return
            git("commit", "--quiet", "-m", message)
            if git("push", "--quiet", "origin", "HEAD:main", check=False).returncode == 0:
                print(f"Published: {message}")
                return
            print(f"Push rejected (attempt {attempt}); merging with the other racer and retrying")
        raise SystemExit("Could not publish: the push kept being rejected")


if __name__ == "__main__":
    main()
