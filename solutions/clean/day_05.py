import re
import sys
from collections.abc import Callable, Iterable
from pathlib import Path

Button = Callable[[int], int]

MAX_DISPLAY = 9999


def make_button(label: str) -> Button:
    """Turn a label such as `*9`, `1->9` or `oct` into its effect on the display."""
    if label == "oct":
        return lambda value: int(f"{value:o}")
    if label == "bksp":
        return lambda value: value // 10
    if label.startswith("*"):
        return lambda value: value * int(label[1:])
    if label.startswith("/"):
        return lambda value: value // int(label[1:])
    if "->" in label:
        old, new = label.split("->")
        return lambda value: int(str(value).replace(old, new))
    return lambda value: int(f"{value}{label}")


def parse(text: str) -> list[Button]:
    return [make_button(label) for label in re.findall(r"\[([^\]]+)\]", text)]


def press_once(values: Iterable[int], buttons: list[Button]) -> set[int]:
    """Every value obtained by pressing one button on one of `values`."""
    return {button(value) for value in values for button in buttons}


def part_one(buttons: list[Button]) -> int:
    seen, frontier = {0}, {0}
    for _ in range(3):
        frontier = press_once(frontier, buttons)
        seen |= frontier
    return sum(seen)


def part_two(buttons: list[Button]) -> int:
    seen, frontier = {0}, {0}
    while frontier:
        reached = press_once(frontier, buttons)
        frontier = {value for value in reached if value <= MAX_DISPLAY} - seen
        seen |= frontier
    return sum(seen)


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "inputs/day_05.txt"
    data = parse(Path(path).read_text())
    print(part_one(data))
    print(part_two(data))
