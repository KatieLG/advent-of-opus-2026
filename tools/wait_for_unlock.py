"""Sleep until the day's puzzle unlocks, then start this racer's clock in state/day_XX.json.

Makes one request first, to the year's page, to check the session still logs in.
After that it only watches the clock.
"""

import os
import time

from aoclib import check_login, now, parse_args, racer, save_state, unlock_time


def main() -> None:
    args = parse_args(__doc__)
    unlock = unlock_time(args.year, args.day)
    check_login(args.year)
    print("Session is logged in", flush=True)

    while (remaining := (unlock - now()).total_seconds()) > 0:
        print(f"{remaining:.0f}s until {args.year} day {args.day} unlocks", flush=True)
        time.sleep(min(remaining, 60 if remaining < 600 else 300))

    started = now()
    save_state(
        {
            "year": args.year,
            "day": args.day,
            "racer": racer(),
            "unlock": unlock.isoformat(),
            "started": started.isoformat(),
            "model": os.environ.get("CLAUDE_MODEL", "unknown"),
            "effort": os.environ.get("CLAUDE_EFFORT", "unknown"),
            "parts": {"1": {"attempts": []}, "2": {"attempts": []}},
        }
    )
    print(f"Unlocked. Clock started at {started:%H:%M:%S} UTC", flush=True)


if __name__ == "__main__":
    main()
