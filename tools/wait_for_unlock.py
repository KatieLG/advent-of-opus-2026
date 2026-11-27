"""Sleep until the day's puzzle unlocks, then start the clock in state/day_XX.json.

Makes one request first, to the year's page, to check the session still logs in.
After that it only watches the clock. A restarted run keeps the original start time
and the parts already accepted, unless FORCE=1 asks for a fresh solve.
"""

import os
import time

from aoclib import check_login, load_state, new_state, now, parse_args, runner, save_state, unlock_time


def main() -> None:
    args = parse_args(__doc__)
    unlock = unlock_time(args.year, args.day)
    print(f"Logged in to AoC as: {check_login(args.year)}", flush=True)

    while (remaining := (unlock - now()).total_seconds()) > 0:
        print(f"{remaining:.0f}s until {args.year} day {args.day} unlocks", flush=True)
        time.sleep(min(remaining, 60 if remaining < 600 else 300))

    fresh = os.environ.get("FORCE") == "1"
    state = new_state(args.year, args.day) if fresh else load_state(args.year, args.day)
    if not state.get("started"):
        state.update(
            runner=runner(),
            unlock=unlock.isoformat(),
            started=now().isoformat(),
            model=os.environ.get("CLAUDE_MODEL", "unknown"),
            effort=os.environ.get("CLAUDE_EFFORT", "unknown"),
        )
    save_state(state)
    print(f"Unlocked. Clock started at {state['started'][11:19]} UTC", flush=True)


if __name__ == "__main__":
    main()
