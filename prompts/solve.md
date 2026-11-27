Advent of Code {{YEAR}} day {{DAY}} unlocked seconds ago. Solve both parts and get them accepted
as fast as possible. Wall-clock time until part 2 is accepted is the only thing that matters:
not code quality, not style, not tidiness.

The puzzle text is already in `puzzle/day_{{DD}}.md` and your input is in `inputs/day_{{DD}}.txt`.

1. Read the puzzle. Look at the first few lines of the input to see its shape; don't read a big
   input in full.
2. Write `work/day_{{DD}}.py`. It reads `inputs/day_{{DD}}.txt` by default (or a path given
   as its first argument) and prints part 1's answer, then part 2's on the next line once you
   have it.
3. If the puzzle's example is quick to check, save it as `inputs/day_{{DD}}_example.txt` and check
   your answer against it. Then run on the real input.
4. Submit with `uv run tools/submit.py 1 <answer>`.
   - On WRONG, use the too high/too low hint, find the bug, and submit a different answer.
   - Never guess blindly. Each wrong answer costs a growing wait.
5. Once part 1 is CORRECT, run `uv run tools/fetch.py` to get part 2's text, then extend the same
   file, run it and submit with `uv run tools/submit.py 2 <answer>`.
6. When part 2 is CORRECT, or any tool prints STOP, stop at once. Don't refactor or tidy the
   code, and don't write a summary.

If the input is large or part 2 needs a smarter algorithm, think about complexity before
running something that could take minutes.
