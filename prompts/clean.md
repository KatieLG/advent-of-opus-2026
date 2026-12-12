Advent of Code {{YEAR}} day {{DAY}} is solved. The puzzle text is in `puzzle/day_{{DD}}.md`, the
input in `inputs/day_{{DD}}.txt`, and the quick solution written against the clock in
`solutions/fast/day_{{DD}}.py`. Now write the model solution: the one worth reading. There is no
time pressure: aim for code that is clean, simple and correct.

Write `work/clean/day_{{DD}}.py` in exactly this shape:

```python
import sys
from pathlib import Path


def parse(text: str) -> ...:
    ...


def part_one(data) -> int:
    ...


def part_two(data) -> int:
    ...


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "inputs/day_{{DD}}.txt"
    data = parse(Path(path).read_text())
    print(part_one(data))
    print(part_two(data))
```

Day 12, the last day, usually has only one part. On day 12 only, if part 2 has no `accepted_at` in
`results/day_{{DD}}.json`, leave out `part_two` and print only part 1's answer. Wherever these
instructions mention both parts, part 1 alone is then enough.

- **Small functions:** split the work into short, well-named functions that `part_one` and
  `part_two` share where they can. `parse` turns the text into a convenient structure. Change the
  return types to whatever the answers are.
- **The right algorithm:** use the approach that fits the problem, such as dynamic programming,
  BFS, Dijkstra, a closed form or memoisation, with sensible complexity. Don't overcomplicate it,
  and don't hand-roll what a library already does well: use the standard library (`itertools`,
  `functools.cache`, `collections`, `heapq`, `math`, `re`) and `numpy`, `networkx`, `sympy` or
  `z3` when they make the code simpler.
- **Docstrings:** give each function a concise one-line docstring, unless its name and signature
  already make it obvious (`parse`, `part_one` and `part_two` usually are). Use two lines only
  when one can't say it. No comments that restate the code.
- **Style:** type hints on signatures, no globals besides constants, no debug output. It must print
  exactly two lines: part 1's answer, then part 2's.
- **Example:** if the puzzle's example is quick to check, save it as
  `inputs/day_{{DD}}_example.txt` and check your solution against it.

When it's written, run `uv run tools/verify.py`. It runs your solution and compares the output
with the answers AoC accepted. Fix it until both parts MATCH, then read the file once more and
make it as clean as you can without changing the answers, and verify again.

Stop once both parts MATCH and the code is clean. Don't write a summary.
