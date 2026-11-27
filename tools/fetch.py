"""Save the puzzle text to puzzle/day_XX.md and the input to inputs/day_XX.txt.

Run it again after part 1 is accepted to get part 2's text. Both folders are
gitignored: AoC asks that puzzle text and inputs are not shared.
"""

import re
import time
import urllib.error

import html2text

from aoclib import ROOT, day_id, load_results, parse_args, request, save_results

RETRY_SECONDS = 2
RETRY_FOR_SECONDS = 90


def fetch_with_retry(path: str) -> str:
    """Fetch a page, retrying briefly on 404 in case the clock ran a little ahead of unlock."""
    deadline = time.monotonic() + RETRY_FOR_SECONDS
    while True:
        try:
            return request(path)
        except urllib.error.HTTPError as error:
            if error.code != 404 or time.monotonic() > deadline:
                raise
            print(f"Not unlocked yet, retrying in {RETRY_SECONDS}s", flush=True)
            time.sleep(RETRY_SECONDS)


def main() -> None:
    args = parse_args(__doc__)
    name = day_id(args.day)

    html = fetch_with_retry(f"/{args.year}/day/{args.day}")
    main_html = re.search(r"<main>(.*)</main>", html, re.DOTALL)
    converter = html2text.HTML2Text()
    converter.body_width = 0
    prose = converter.handle(main_html.group(1) if main_html else html)

    puzzle_file = ROOT / "puzzle" / f"{name}.md"
    puzzle_file.parent.mkdir(exist_ok=True)
    puzzle_file.write_text(prose)
    parts = len(re.findall(r"<article", html))
    print(f"Puzzle text ({parts} part{'s' if parts != 1 else ''} visible): {puzzle_file}")

    if title := re.search(r"--- Day \d+: (.*?) ---", html):
        results = load_results(args.year, args.day)
        results["title"] = title.group(1)
        save_results(results)

    input_file = ROOT / "inputs" / f"{name}.txt"
    if not input_file.exists():
        input_file.parent.mkdir(exist_ok=True)
        input_file.write_text(fetch_with_retry(f"/{args.year}/day/{args.day}/input"))
    lines = input_file.read_text().splitlines()
    widest = max((len(line) for line in lines), default=0)
    print(f"Input ({len(lines)} lines, widest {widest} chars): {input_file}")


if __name__ == "__main__":
    main()
