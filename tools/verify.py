"""Check the clean solution gets the accepted answers: uv run tools/verify.py

Runs work/clean/day_XX.py on the input and compares the two lines it prints (one if
the last day has only part 1 accepted) with the answers AoC accepted for the fast
solution. Exits 1 unless they all MATCH.
"""

import subprocess
import sys
import time

from aoclib import ROOT, day_id, load_state, needed_parts, parse_args

TIMEOUT_SECONDS = 120


def accepted_answer(state: dict, part: str) -> str | None:
    attempts = state["parts"].get(part, {}).get("attempts", [])
    return next((a["answer"] for a in attempts if a["outcome"] == "CORRECT"), None)


def main() -> None:
    args = parse_args(__doc__)
    script = ROOT / "work" / "clean" / f"{day_id(args.day)}.py"
    if not script.exists():
        raise SystemExit(f"No {script.relative_to(ROOT)} to verify")

    start = time.monotonic()
    try:
        run = subprocess.run(
            [sys.executable, str(script)], cwd=ROOT, capture_output=True, text=True,
            timeout=TIMEOUT_SECONDS,
        )
    except subprocess.TimeoutExpired:
        raise SystemExit(f"Took over {TIMEOUT_SECONDS}s: find a faster approach") from None
    seconds = time.monotonic() - start
    if run.returncode != 0:
        print(run.stderr[-2000:])
        raise SystemExit(f"It exited with status {run.returncode}")

    state = load_state(args.year, args.day)
    parts = needed_parts(args.day, state)
    lines = run.stdout.strip().splitlines()
    if len(lines) != len(parts):
        raise SystemExit(f"Expected exactly {len(parts)} line(s) of output, got {len(lines)}")

    ok = True
    for part, got in zip(parts, lines):
        want = accepted_answer(state, part)
        if want is None:
            raise SystemExit(f"Part {part} has no accepted answer to compare with")
        match = got.strip() == want
        ok &= match
        print(f"Part {part}: {'MATCH' if match else f'MISMATCH (got {got.strip()}, expected {want})'}")
    print(f"Ran in {seconds:.1f}s")
    if not ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
