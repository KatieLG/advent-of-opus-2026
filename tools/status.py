"""Say whether there is work to do for a day. Exit 0 means "go ahead", 1 means "skip".

Default: go ahead unless the committed results already show part 2 accepted, so a
backup run stands down. With --animation: go ahead only once part 2 is accepted and
the day isn't animated yet. FORCE=1 always goes ahead.
"""

import argparse
import os
import sys

from aoclib import load_results, parse_args


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--animation", action="store_true")
    args = parse_args(__doc__, parser)

    results = load_results(args.year, args.day) or {}
    solved = bool(results.get("parts", {}).get("2", {}).get("accepted_at"))
    force = os.environ.get("FORCE") == "1"

    if not args.animation:
        if solved and not force:
            print(f"Day {args.day} is already solved: nothing to do")
            sys.exit(1)
        print(f"Day {args.day}: solving")
    elif not solved:
        print(f"Part 2 of day {args.day} isn't solved: no animation")
        sys.exit(1)
    elif results.get("animated") and not force:
        print(f"Day {args.day} is already animated: nothing to do")
        sys.exit(1)
    else:
        print(f"Day {args.day} is solved: animating")


if __name__ == "__main__":
    main()
