import re
import sys
from math import isqrt
from pathlib import Path

PART_TWO_OFFSET = 100_000_000_000_000


def parse(text: str) -> tuple[str, int, int]:
    seed = re.search(r"Seed: (\w+)", text).group(1)
    start = int(re.search(r"Password start: (\d+)", text).group(1))
    length = int(re.search(r"Password length: (\d+)", text).group(1))
    return seed, start, length


def source_index(index: int, seed_length: int) -> int:
    """Map a 0-based index past the seed to the earlier index its letter was copied from."""
    offset = index - seed_length
    step = (isqrt(8 * offset + 1) + 1) // 2
    within = offset - step * (step - 1) // 2
    return 2 * step - 2 - within


def letter_at(seed: str, index: int) -> str:
    """Return the letter at a 0-based index of the extended string."""
    while index >= len(seed):
        index = source_index(index, len(seed))
    return seed[index]


def password(seed: str, start: int, length: int) -> str:
    """Read `length` letters starting at the 1-based position `start`."""
    return "".join(letter_at(seed, start - 1 + i) for i in range(length))


def part_one(data: tuple[str, int, int]) -> str:
    return password(*data)


def part_two(data: tuple[str, int, int]) -> str:
    seed, start, length = data
    return password(seed, start + PART_TWO_OFFSET, length)


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "inputs/day_08.txt"
    data = parse(Path(path).read_text())
    print(part_one(data))
    print(part_two(data))
