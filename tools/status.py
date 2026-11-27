"""Say whether there is work to do for a day. Exit 0 means "go ahead", 1 means "skip".

Default: go ahead unless the committed results already show part 2 accepted, so a
backup run stands down. With --clean or --animation: go ahead only once part 2 is
accepted and that follow-on isn't done yet. FORCE=1 always goes ahead once solved.
"""

import argparse
import os
import sys

from aoclib import load_results, parse_args


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    kind = parser.add_mutually_exclusive_group()
    kind.add_argument("--clean", action="store_true")
    kind.add_argument("--animation", action="store_true")
    args = parse_args(__doc__, parser)

    results = load_results(args.year, args.day) or {}
    solved = bool(results.get("parts", {}).get("2", {}).get("accepted_at"))
    force = os.environ.get("FORCE") == "1"

    if not (args.clean or args.animation):
        if solved and not force:
            print(f"Day {args.day} is already solved: nothing to do")
            sys.exit(1)
        print(f"Day {args.day}: solving")
        return

    task, flag = ("clean solution", "clean") if args.clean else ("animation", "animated")
    if not solved:
        print(f"Part 2 of day {args.day} isn't solved: no {task}")
        sys.exit(1)
    if results.get(flag) and not force:
        print(f"Day {args.day} already has its {task}: nothing to do")
        sys.exit(1)
    print(f"Day {args.day} is solved: making its {task}")


if __name__ == "__main__":
    main()
