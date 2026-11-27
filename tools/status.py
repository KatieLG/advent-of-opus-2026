"""Say whether there is work to do for a day. Exit 0 means "go ahead", 1 means "skip".

Default: go ahead unless the committed results already show part 2 accepted, so a
backup run, or a racer starting late, can stand down.

--animation: go ahead only once part 2 is accepted and there is no GIF yet. The
winning racer may still be pushing, so it pulls and waits up to --wait seconds for
part 2 to appear.
"""

import argparse
import os
import subprocess
import sys
import time

from aoclib import ROOT, day_id, load_results, parse_args


def part_2_winner(year: int, day: int) -> str | None:
    results = load_results(year, day) or {}
    return results.get("parts", {}).get("2", {}).get("racer")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--animation", action="store_true")
    parser.add_argument("--wait", type=int, default=300)
    args = parse_args(__doc__, parser)

    if not args.animation:
        if winner := part_2_winner(args.year, args.day):
            print(f"Day {args.day} is already solved (part 2 by {winner}): nothing to do")
            sys.exit(1)
        print(f"Day {args.day} still needs solving")
        return

    deadline = time.monotonic() + args.wait
    while not part_2_winner(args.year, args.day):
        if time.monotonic() > deadline:
            print(f"Part 2 of day {args.day} isn't solved: no animation")
            sys.exit(1)
        print("Waiting for part 2 to be published", flush=True)
        time.sleep(30)
        subprocess.run(["git", "-C", str(ROOT), "pull", "--quiet", "--ff-only"], check=False)

    gif = ROOT / "animations" / day_id(args.day) / f"{day_id(args.day)}.gif"
    if gif.exists() and os.environ.get("FORCE") != "1":
        print(f"Day {args.day} is already animated: nothing to do")
        sys.exit(1)
    print(f"Day {args.day} is solved: animating")


if __name__ == "__main__":
    main()
