import sys
from collections import Counter
from math import prod
from pathlib import Path


def parse(text: str) -> list[int]:
    """Return the distinct IDs ordered from most to least common."""
    return [id_ for id_, _ in Counter(map(int, text.split())).most_common()]


def part_one(ranked: list[int]) -> int:
    return prod(ranked[:3])


def part_two(ranked: list[int]) -> int:
    return prod(ranked[-3:])


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "inputs/day_01.txt"
    data = parse(Path(path).read_text())
    print(part_one(data))
    print(part_two(data))
