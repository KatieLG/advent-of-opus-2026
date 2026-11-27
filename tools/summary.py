"""Print a short Markdown summary of a claude -p stream-json log, for the job summary.

Only totals are printed, never the transcript: the log quotes the puzzle text,
and workflow logs on a public repo are public.
"""

import json
import sys
from pathlib import Path


def main() -> None:
    log = Path(sys.argv[1])
    title = sys.argv[2] if len(sys.argv) > 2 else log.stem
    result = None
    if log.exists():
        for line in log.read_text().splitlines():
            try:
                event = json.loads(line)
            except json.JSONDecodeError:
                continue
            if event.get("type") == "result":
                result = event

    print(f"### {title}\n")
    if result is None:
        print("No result event: the run did not finish.")
        return
    print(f"- Outcome: {result.get('subtype', 'unknown')}{' (error)' if result.get('is_error') else ''}")
    if (ms := result.get("duration_ms")) is not None:
        print(f"- Claude run time: {ms / 1000:.0f}s")
    if (turns := result.get("num_turns")) is not None:
        print(f"- Turns: {turns}")


if __name__ == "__main__":
    main()
