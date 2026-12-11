import re
import sys
from math import inf
from pathlib import Path
from typing import NamedTuple

ITEM = 2026
LINE = re.compile(r"acc = (?:acc \+ (-?\d+)|(-?\d+) - acc)(?: if acc ([<>]) (-?\d+))?")

Interval = tuple[float, float]


class Instruction(NamedTuple):
    adds: bool
    x: int
    low: float
    high: float


def parse_line(line: str) -> Instruction:
    """Turn one line into an instruction whose condition is the range [low, high]."""
    add, sub, op, y = LINE.fullmatch(line).groups()
    low, high = -inf, inf
    if op == "<":
        high = int(y) - 1
    elif op == ">":
        low = int(y) + 1
    return Instruction(add is not None, int(add or sub), low, high)


def parse(text: str) -> list[Instruction]:
    return [parse_line(line) for line in text.splitlines()]


def step(ins: Instruction, acc: int) -> int:
    """Run one instruction on the accumulator."""
    if not ins.low <= acc <= ins.high:
        return acc
    return acc + ins.x if ins.adds else ins.x - acc


def inverse(ins: Instruction, lo: float, hi: float) -> Interval:
    """Return the values the instruction's operation maps into [lo, hi]."""
    return (lo - ins.x, hi - ins.x) if ins.adds else (ins.x - hi, ins.x - lo)


def merge(intervals: list[Interval]) -> list[Interval]:
    """Sort the integer intervals, drop empty ones and join touching ones."""
    merged: list[list[float]] = []
    for lo, hi in sorted(i for i in intervals if i[0] <= i[1]):
        if merged and lo <= merged[-1][1] + 1:
            merged[-1][1] = max(merged[-1][1], hi)
        else:
            merged.append([lo, hi])
    return [(lo, hi) for lo, hi in merged]


def preimage(ins: Instruction, targets: list[Interval]) -> list[Interval]:
    """Return the accumulator values that the instruction sends into the targets."""
    result = []
    for lo, hi in targets:
        p, q = inverse(ins, lo, hi)
        result.append((max(p, ins.low), min(q, ins.high)))
        result.append((lo, min(hi, ins.low - 1)))
        result.append((max(lo, ins.high + 1), hi))
    return merge(result)


def part_one(program: list[Instruction]) -> int:
    acc = ITEM
    for ins in program:
        acc = step(ins, acc)
    return acc


def part_two(program: list[Instruction]) -> int:
    targets: list[Interval] = [(ITEM, ITEM)]
    for ins in reversed(program):
        targets = preimage(ins, targets)
    return sum(hi - lo + 1 for lo, hi in targets)


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "inputs/day_11.txt"
    data = parse(Path(path).read_text())
    print(part_one(data))
    print(part_two(data))
