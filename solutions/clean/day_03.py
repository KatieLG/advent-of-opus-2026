import sys
from collections.abc import Iterator
from itertools import permutations
from pathlib import Path


def parse(text: str) -> set[complex]:
    """Return tree positions as complex numbers x + y*i."""
    return {
        complex(x, y)
        for y, row in enumerate(text.split())
        for x, cell in enumerate(row)
        if cell == "#"
    }


def square_sides(trees: set[complex]) -> Iterator[complex]:
    """Yield one side vector per square of trees, the side pointing right and not up."""
    for corner, other in permutations(trees, 2):
        side = other - corner
        if side.real > 0 and side.imag >= 0:
            turned = side * 1j
            if corner + turned in trees and other + turned in trees:
                yield side


def part_one(trees: set[complex]) -> int:
    return sum(side.imag == 0 for side in square_sides(trees))


def part_two(trees: set[complex]) -> int:
    return sum(1 for _ in square_sides(trees))


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "inputs/day_03.txt"
    data = parse(Path(path).read_text())
    print(part_one(data))
    print(part_two(data))
