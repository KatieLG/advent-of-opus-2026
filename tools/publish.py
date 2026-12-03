"""Commit this run's results and push them: the solve by default, or with --clean the
clean solution, or with --animation the animation.

The solve keeps its progress in state/day_XX.json and its code in work/day_XX.py (the
clean solution in work/clean/day_XX.py), all gitignored. Publishing fetches origin/main,
resets this checkout to it, writes results/, solutions/ and the README from those,
commits and pushes. Everything it commits is derived, so if the push is rejected (say
the animation job pushed meanwhile) it just starts again from the new origin/main.

Only runs when AOC_PUBLISH=1 (solve.sh, CI and in-clone.sh in scripts/ set it), because the
reset throws away uncommitted changes: it belongs in a dedicated checkout, never in a
working copy you're editing.
"""

import argparse
import fcntl
import json
import os
import shutil
import subprocess
from pathlib import Path

from aoclib import ROOT, day_id, load_results, load_state, parse_args, results_path
from readme import update_readme

ATTEMPTS = 5


def git(*args: str, check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(ROOT), *args], check=check, capture_output=True, text=True)


def write_results(results: dict) -> None:
    path = results_path(results["day"])
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(results, indent=2) + "\n")


def copy_solution(work: Path, kind: str) -> None:
    if work.exists():
        folder = ROOT / "solutions" / kind
        folder.mkdir(parents=True, exist_ok=True)
        shutil.copy(work, folder / work.name)


def mark_done(year: int, day: int, flag: str) -> None:
    """Record in the results that the day is animated or has a clean solution."""
    if results := load_results(year, day):
        results[flag] = True
        write_results(results)


def stale(state: dict, committed: dict) -> list[str]:
    """Parts the committed results have accepted but this run's state hasn't."""
    return [
        p
        for p, part in committed.get("parts", {}).items()
        if part.get("accepted_at") and not state["parts"].get(p, {}).get("accepted_at")
    ]


def publish_solve(year: int, day: int) -> str | None:
    """Write the results and solution; return the commit message, or None to publish nothing."""
    state = load_state(year, day)
    committed = load_results(year, day) or {}
    before = committed.get("parts", {})
    # A run that started from an old checkout must never undo an earlier solve. FORCE=1
    # deliberately redoes the solve, so it may replace the record.
    if (lost := stale(state, committed)) and os.environ.get("FORCE") != "1":
        print(f"Not publishing: the committed results have part {' and '.join(lost)} "
              "accepted, which this run's state is missing")
        return None
    # The clean and animate jobs set these; the solve's state never has them.
    for flag in ("clean", "animated"):
        if committed.get(flag):
            state[flag] = True
    write_results(state)
    copy_solution(ROOT / "work" / f"{day_id(day)}.py", "fast")
    update_readme()
    git("add", "results", "solutions", "README.md")

    new = [
        p
        for p in ("1", "2")
        if state["parts"].get(p, {}).get("accepted_at")
        and not before.get(p, {}).get("accepted_at")
    ]
    return f"Day {day}: part {' and '.join(new)}" if new else f"Day {day}: update"


def publish_clean(year: int, day: int) -> str:
    copy_solution(ROOT / "work" / "clean" / f"{day_id(day)}.py", "clean")
    mark_done(year, day, "clean")
    update_readme()
    git("add", "solutions", "results", "README.md")
    return f"Day {day}: clean solution"


def publish_animation(year: int, day: int) -> str:
    mark_done(year, day, "animated")
    update_readme()
    git("add", "animations", "results", "README.md")
    return f"Day {day}: animation"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    kind = parser.add_mutually_exclusive_group()
    kind.add_argument("--clean", action="store_true")
    kind.add_argument("--animation", action="store_true")
    args = parse_args(__doc__, parser)
    if os.environ.get("AOC_PUBLISH") != "1":
        print("Not publishing: AOC_PUBLISH is not 1 (see this script's docstring).")
        return
    if git("status", "--porcelain", "--untracked-files=no").stdout.strip():
        raise SystemExit("Not publishing: this checkout has uncommitted changes the reset would lose")

    # The background publish after each part and the final one in solve.sh take turns
    lock_file = ROOT / "state" / ".publish.lock"
    lock_file.parent.mkdir(exist_ok=True)
    with lock_file.open("w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        for attempt in range(1, ATTEMPTS + 1):
            git("fetch", "--quiet", "origin", "main")
            git("reset", "--quiet", "--hard", "origin/main")
            if args.animation:
                message = publish_animation(args.year, args.day)
            elif args.clean:
                message = publish_clean(args.year, args.day)
            else:
                message = publish_solve(args.year, args.day)
                if message is None:
                    return
            if git("diff", "--cached", "--quiet", check=False).returncode == 0:
                print("Nothing new to publish")
                return
            git("commit", "--quiet", "-m", message)
            if git("push", "--quiet", "origin", "HEAD:main", check=False).returncode == 0:
                print(f"Published: {message}")
                return
            print(f"Push rejected (attempt {attempt}); starting again from origin/main")
        raise SystemExit("Could not publish: the push kept being rejected")


if __name__ == "__main__":
    main()
