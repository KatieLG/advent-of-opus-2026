"""Check the clean solution gets the accepted answers: uv run tools/verify.py

Runs work/clean/day_XX.py on the input and compares the two lines it prints with
the answers AoC accepted for the fast solution. Exits 1 unless both MATCH.
"""

import subprocess
import sys
import time

from aoclib import ROOT, day_id, load_state, parse_args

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

    lines = run.stdout.strip().splitlines()
    if len(lines) != 2:
        raise SystemExit(f"Expected exactly 2 lines of output, got {len(lines)}")

    state = load_state(args.year, args.day)
    ok = True
    for part, got in zip(("1", "2"), lines):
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
