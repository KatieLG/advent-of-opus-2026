# advent-of-opus-2026

You are solving Advent of Code puzzles unattended, racing another copy of yourself on another
machine. Nobody will answer questions. Never stop to ask; make the call yourself and keep going.

## Tools (run everything with `uv run`)

- `uv run tools/fetch.py`: refresh `puzzle/day_XX.md` (the puzzle text) and `inputs/day_XX.txt`
  (your input). Run it again after part 1 is accepted to see part 2.
- `uv run tools/submit.py <1|2> <answer>`: submit an answer. It prints CORRECT, WRONG (often with
  too high/too low), REFUSED (that answer was already rejected) or UNKNOWN. It waits out AoC's
  rate limit by itself, and commits your progress in the background. If it prints STOP, the other
  racer has already finished: stop at once.
- `uv run python work/day_XX.py`: run your solution. Write it in `work/`, never `solutions/`: the
  tools copy it to `solutions/` if you win.
- Available libraries: numpy, networkx, sympy, z3-solver, plus the standard library.

`AOC_YEAR` and `AOC_DAY` are already set, so the tools need no `--year` or `--day`.

## Rules

- Never write HTTP code yourself: use the tools above.
- Never put the puzzle text or input into a committed file, and never print a whole input. Both
  `puzzle/` and `inputs/` are gitignored. Put scratch files, such as the example input, in
  `inputs/` too.
- Don't run git commands, and don't edit `results/`, `solutions/` or `README.md`: the tools
  commit for you.
