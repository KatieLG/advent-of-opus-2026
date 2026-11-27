"""Submit an answer: uv run tools/submit.py <1|2> <answer>

Prints one of CORRECT, WRONG (with too high/too low when AoC says so),
REFUSED (that answer was already rejected) or UNKNOWN, and records the
attempt in state/day_XX.json. If AoC says to wait before answering again,
this waits and retries by itself.

After a CORRECT it publishes in the background (see publish.py), so each part
is committed as soon as it's accepted without slowing the solve.
"""

import argparse
import html
import re
import subprocess
import sys
import time

from aoclib import ROOT, answers_on_page, load_state, now, parse_args, request, save_state


def article_text(page: str) -> str:
    match = re.search(r"<article>(.*?)</article>", page, re.DOTALL)
    text = re.sub(r"<[^>]+>", "", match.group(1) if match else page)
    return " ".join(html.unescape(text).split())


def wait_seconds(message: str) -> int | None:
    match = re.search(r"You have (?:(\d+)m )?(\d+)s left to wait", message)
    if not match:
        return None
    return int(match.group(1) or 0) * 60 + int(match.group(2))


def send(year: int, day: int, level: str, answer: str) -> str:
    """Submit once, waiting out any rate limit, and return the outcome."""
    while True:
        message = article_text(
            request(f"/{year}/day/{day}/answer", {"level": level, "answer": answer})
        )
        if "That's the right answer" in message:
            return "CORRECT"
        if "That's not the right answer" in message:
            hint = re.search(r"your answer is too (high|low)", message)
            return f"WRONG (too {hint.group(1)})" if hint else "WRONG"
        if "answer too recently" in message and (seconds := wait_seconds(message)) is not None:
            print(f"Rate limited: waiting {seconds}s, then retrying", flush=True)
            time.sleep(seconds + 1)
            continue
        if "solving the right level" in message:
            # Already accepted (in an earlier run, or a test on an old puzzle): compare with
            # the answer on the puzzle page, without revealing it.
            known = answers_on_page(request(f"/{year}/day/{day}"))
            index = int(level) - 1
            if index < len(known):
                return "CORRECT" if known[index] == answer else "WRONG"
        print(message)
        return "UNKNOWN"


def publish_in_background() -> None:
    log = ROOT / "logs" / "publish.log"
    log.parent.mkdir(exist_ok=True)
    with log.open("a") as out:
        subprocess.Popen(
            [sys.executable, str(ROOT / "tools" / "publish.py")],
            stdout=out,
            stderr=subprocess.STDOUT,
            stdin=subprocess.DEVNULL,
            start_new_session=True,
        )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=["1", "2"])
    parser.add_argument("answer")
    args = parse_args(__doc__, parser)
    answer = args.answer.strip()

    state = load_state(args.year, args.day)
    part = state["parts"].setdefault(args.part, {"attempts": []})
    if part.get("accepted_at"):
        print(f"CORRECT: part {args.part} was already accepted")
        return
    if any(a["answer"] == answer and a["outcome"].startswith("WRONG") for a in part["attempts"]):
        print(f"REFUSED: {answer} was already rejected for part {args.part}")
        return

    outcome = send(args.year, args.day, args.part, answer)
    submitted = now()
    part["attempts"].append({"answer": answer, "outcome": outcome, "at": submitted.isoformat()})
    if outcome == "CORRECT":
        part["accepted_at"] = submitted.isoformat()
    save_state(state)

    print(outcome)
    if outcome == "CORRECT":
        publish_in_background()
        if args.part == "1":
            print("Now run `uv run tools/fetch.py` for part 2.")


if __name__ == "__main__":
    main()
