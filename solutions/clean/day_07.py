import re
import sys
from pathlib import Path

import sympy

Point = tuple[int, int]
# Each instruction is a linear equation per axis: {name: coefficient}, constant per axis.
Equation = tuple[dict[str, int], Point]

AT = re.compile(r"(\w+) is at (-?\d+),(-?\d+)")
OFFSET = re.compile(r"(\w+) is ([+-]\d+),([+-]\d+) from (\w+)")
BETWEEN = re.compile(r"(\w+) is between (\w+) and (\w+)")


def parse_line(line: str) -> Equation:
    """Turn one instruction into the linear equation `sum(coef * position) = constant`."""
    if m := AT.fullmatch(line):
        name, x, y = m.groups()
        return {name: 1}, (int(x), int(y))
    if m := OFFSET.fullmatch(line):
        name, dx, dy, origin = m.groups()
        return {name: 1, origin: -1}, (int(dx), int(dy))
    if m := BETWEEN.fullmatch(line):
        name, a, b = m.groups()
        return {name: 2, a: -1, b: -1}, (0, 0)
    raise ValueError(f"unrecognised instruction: {line!r}")


def parse(text: str) -> list[Equation]:
    return [parse_line(line) for line in text.splitlines() if line]


def solve_axis(equations: list[Equation], axis: int, target: str) -> int:
    """Solve the instructions exactly along one axis and return the target's coordinate."""
    names = sorted({name for coefs, _ in equations for name in coefs})
    symbols = dict(zip(names, sympy.symbols(names)))
    system = [
        sum(coef * symbols[name] for name, coef in coefs.items()) - constant[axis]
        for coefs, constant in equations
    ]
    (solution,) = sympy.linsolve(system, list(symbols.values()))
    value = solution[names.index(target)]
    if not value.is_Integer:
        raise ValueError(f"{target} is not pinned to an integer: {value}")
    return int(value)


def locate(equations: list[Equation], target: str) -> str:
    """Return the target's coordinates formatted as `x,y`."""
    return ",".join(str(solve_axis(equations, axis, target)) for axis in (0, 1))


def part_one(data: list[Equation]) -> str:
    return locate(data, "SHOVEL")


def part_two(data: list[Equation]) -> str:
    return locate(data, "X")


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "inputs/day_07.txt"
    data = parse(Path(path).read_text())
    print(part_one(data))
    print(part_two(data))
