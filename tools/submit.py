"""Submit an answer: uv run tools/submit.py <1|2> <answer>

Prints one of CORRECT, WRONG (with too high/too low when AoC says so) or
UNKNOWN, and records the attempt in results/day_XX.json. If AoC says to wait
before answering again, this waits and retries by itself. It refuses to send
an answer that was already rejected.
"""

import argparse
import html
import re
import time
from datetime import datetime

from aoclib import answers_on_page, load_results, now, parse_args, request, save_results


def article_text(page: str) -> str:
    match = re.search(r"<article>(.*?)</article>", page, re.DOTALL)
    text = re.sub(r"<[^>]+>", "", match.group(1) if match else page)
    return " ".join(html.unescape(text).split())


def wait_seconds(message: str) -> int | None:
    match = re.search(r"You have (?:(\d+)m )?(\d+)s left to wait", message)
    if not match:
        return None
    return int(match.group(1) or 0) * 60 + int(match.group(2))


def send(year: int, day: int, level: str, answer: str) -> tuple[str, str]:
    """Submit once (waiting out any rate limit) and return (outcome, AoC's message)."""
    while True:
        message = article_text(
            request(f"/{year}/day/{day}/answer", {"level": level, "answer": answer})
        )
        if "That's the right answer" in message:
            return "CORRECT", message
        if "That's not the right answer" in message:
            hint = re.search(r"your answer is too (high|low)", message)
            return (f"WRONG (too {hint.group(1)})" if hint else "WRONG"), message
        if "answer too recently" in message and (seconds := wait_seconds(message)) is not None:
            print(f"Rate limited: waiting {seconds}s, then retrying", flush=True)
            time.sleep(seconds + 1)
            continue
        if "solving the right level" in message:
            # Already solved (for example a dry run on an old puzzle): compare with the
            # accepted answer on the puzzle page, without revealing it.
            known = answers_on_page(request(f"/{year}/day/{day}"))
            index = int(level) - 1
            if index < len(known):
                outcome = "CORRECT" if known[index] == answer else "WRONG"
                return outcome, "Already solved; compared with the accepted answer."
        return "UNKNOWN", message


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=["1", "2"])
    parser.add_argument("answer")
    args = parse_args(__doc__, parser)
    answer = args.answer.strip()

    results = load_results(args.year, args.day)
    part = results["parts"].setdefault(args.part, {"attempts": []})
    if part.get("accepted_at"):
        print(f"CORRECT: part {args.part} was already accepted")
        return
    if any(a["answer"] == answer and a["outcome"].startswith("WRONG") for a in part["attempts"]):
        print(f"REFUSED: {answer} was already rejected for part {args.part}")
        return

    outcome, message = send(args.year, args.day, args.part, answer)
    submitted = now()
    part["attempts"].append(
        {"answer": answer, "outcome": outcome, "at": submitted.isoformat()}
    )
    if outcome == "CORRECT":
        part["accepted_at"] = submitted.isoformat()
        if started := results.get("started"):
            elapsed = submitted - datetime.fromisoformat(started)
            part["seconds"] = round(elapsed.total_seconds(), 1)
    save_results(results)

    print(outcome)
    if outcome == "UNKNOWN":
        print(message)


if __name__ == "__main__":
    main()
