import sys
from collections import Counter
from collections.abc import Iterable, Iterator
from pathlib import Path

COLORS = "roygbv"


def parse(text: str) -> list[int]:
    return [COLORS.index(c) for c in text.strip()]


def distance(src: int, dst: int) -> int:
    """Distance from a waypoint of colour `src` to the next one of colour `dst`."""
    return (dst - src - 1) % len(COLORS) + 1


def travel(program: Iterable[int]) -> int:
    """Total distance travelled by a robot starting at red."""
    total, here = 0, 0
    for there in program:
        total += distance(here, there)
        here = there
    return total


def rearrange(program: list[int]) -> Iterator[int]:
    """Greedily yield the remaining colour that moves the robot furthest."""
    left = Counter(program)
    here = 0
    for _ in program:
        here = max((c for c in left if left[c]), key=lambda c: distance(here, c))
        left[here] -= 1
        yield here


def part_one(program: list[int]) -> int:
    return travel(program)


def part_two(program: list[int]) -> int:
    return travel(rearrange(program))


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "inputs/day_02.txt"
    data = parse(Path(path).read_text())
    print(part_one(data))
    print(part_two(data))
