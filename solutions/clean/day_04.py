import sys
from pathlib import Path


def parse(text: str) -> list[str]:
    return text.split()


def repeats_with_period(barcode: str, period: int) -> bool:
    """Check that legible colours sharing an offset modulo period all agree."""
    colours: dict[int, str] = {}
    for i, colour in enumerate(barcode):
        if colour != "?" and colours.setdefault(i % period, colour) != colour:
            return False
    return True


def fewest_instructions(barcode: str) -> int:
    """Return the length of the shortest instruction loop that prints the barcode."""
    return next(p for p in range(1, len(barcode) + 1) if repeats_with_period(barcode, p))


def part_one(barcodes: list[str]) -> int:
    return sum(map(fewest_instructions, barcodes))


def part_two(barcodes: list[str]) -> int:
    return fewest_instructions("".join(barcodes))


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "inputs/day_04.txt"
    data = parse(Path(path).read_text())
    print(part_one(data))
    print(part_two(data))
