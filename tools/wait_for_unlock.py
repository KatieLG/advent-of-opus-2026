"""Sleep until the day's puzzle unlocks, then start the clock in results/day_XX.json.

Makes one request first, to the year's page, to check the session still logs in.
After that it only watches the clock.
"""

import os
import time

from aoclib import check_login, load_results, now, parse_args, save_results, unlock_time


def main() -> None:
    args = parse_args(__doc__)
    unlock = unlock_time(args.year, args.day)
    check_login(args.year)
    print("Session is logged in", flush=True)

    while (remaining := (unlock - now()).total_seconds()) > 0:
        print(f"{remaining:.0f}s until {args.year} day {args.day} unlocks", flush=True)
        time.sleep(min(remaining, 300))

    results = load_results(args.year, args.day)
    started = now()
    results.update(
        {
            "unlock": unlock.isoformat(),
            "started": started.isoformat(),
            "model": os.environ.get("CLAUDE_MODEL", "unknown"),
            "effort": os.environ.get("CLAUDE_EFFORT", "unknown"),
            "parts": {"1": {"attempts": []}, "2": {"attempts": []}},
        }
    )
    save_results(results)
    print(f"Unlocked. Clock started at {started:%H:%M:%S} UTC", flush=True)


if __name__ == "__main__":
    main()
