"""Submit an answer: uv run tools/submit.py <1|2> <answer>

Prints one of CORRECT, WRONG (with too high/too low when AoC says so),
REFUSED (that answer was already rejected) or UNKNOWN, and records the
attempt in state/day_XX.json. If AoC says to wait before answering again,
this waits and retries by itself.

After a CORRECT it publishes in the background (see publish.py), so the
result is committed between part 1 and part 2 without slowing the race. If
the other racer has already finished both parts, it prints STOP.
"""

import argparse
import html
import json
import re
import subprocess
import sys
import time
from datetime import datetime, timedelta

from aoclib import (
    ROOT,
    answers_on_page,
    day_id,
    load_state,
    now,
    parse_args,
    racer,
    request,
    save_state,
    unlock_time,
)


def article_text(page: str) -> str:
    match = re.search(r"<article>(.*?)</article>", page, re.DOTALL)
    text = re.sub(r"<[^>]+>", "", match.group(1) if match else page)
    return " ".join(html.unescape(text).split())


def wait_seconds(message: str) -> int | None:
    match = re.search(r"You have (?:(\d+)m )?(\d+)s left to wait", message)
    if not match:
        return None
    return int(match.group(1) or 0) * 60 + int(match.group(2))


def send(year: int, day: int, level: str, answer: str) -> tuple[str, bool, list[str]]:
    """Submit once, waiting out any rate limit.

    Returns (outcome, late, known answers). late is True when the part had already
    been accepted before this submission: by the other racer, or long ago in a dry run.
    """
    while True:
        message = article_text(
            request(f"/{year}/day/{day}/answer", {"level": level, "answer": answer})
        )
        if "That's the right answer" in message:
            return "CORRECT", False, []
        if "That's not the right answer" in message:
            hint = re.search(r"your answer is too (high|low)", message)
            return (f"WRONG (too {hint.group(1)})" if hint else "WRONG"), False, []
        if "answer too recently" in message and (seconds := wait_seconds(message)) is not None:
            print(f"Rate limited: waiting {seconds}s, then retrying", flush=True)
            time.sleep(seconds + 1)
            continue
        if "solving the right level" in message:
            # Already accepted: compare with the answer on the puzzle page, without revealing it.
            known = answers_on_page(request(f"/{year}/day/{day}"))
            index = int(level) - 1
            if index < len(known):
                return ("CORRECT" if known[index] == answer else "WRONG"), True, known
        print(message)
        return "UNKNOWN", False, []


def accepted_on_github(year: int, day: int) -> dict[str, str | None]:
    """Answers the other racer already got accepted, by part, from the results on GitHub.

    Checks the committed results, so it costs adventofcode.com nothing. Any git
    failure just means "nothing known", and the submission goes ahead as normal.
    """
    for _ in range(3):
        fetched = subprocess.run(
            ["git", "-C", str(ROOT), "fetch", "--quiet", "origin", "main"], capture_output=True
        )
        if fetched.returncode == 0:
            break
    else:
        return {}
    shown = subprocess.run(
        ["git", "-C", str(ROOT), "show", f"origin/main:results/{day_id(day)}.json"],
        capture_output=True,
        text=True,
    )
    if shown.returncode != 0:
        return {}
    results = json.loads(shown.stdout)
    if results.get("year") != year:
        return {}
    answers = {}
    for number, won in results.get("parts", {}).items():
        if won.get("racer") in (None, racer()):
            continue
        attempts = results["racers"][won["racer"]]["parts"][number]["attempts"]
        answers[number] = next((a["answer"] for a in attempts if a["outcome"] == "CORRECT"), None)
    return answers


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
    rejected = ("WRONG", "MISMATCH")
    if any(a["answer"] == answer and a["outcome"].startswith(rejected) for a in part["attempts"]):
        print(f"REFUSED: {answer} was already rejected for part {args.part}")
        return

    # Check first whether the other racer has already solved this part, so adventofcode.com
    # isn't sent an answer it already has. A different answer is then known to be wrong
    # (recorded as MISMATCH, so it doesn't count as a wrong answer on AoC).
    theirs = accepted_on_github(args.year, args.day)
    if theirs.get(args.part) is not None:
        outcome = "CORRECT" if theirs[args.part] == answer else "MISMATCH"
        late, known = True, ["?"] * len(theirs)
        print("(checked against the other racer's accepted answer; nothing sent to AoC)")
    else:
        outcome, late, known = send(args.year, args.day, args.part, answer)
    submitted = now()
    part["attempts"].append({"answer": answer, "outcome": outcome, "at": submitted.isoformat()})
    if outcome == "CORRECT":
        part["accepted_at"] = submitted.isoformat()
        part["late"] = late
        if started := state.get("started"):
            part["seconds"] = round((submitted - datetime.fromisoformat(started)).total_seconds(), 1)
    save_state(state)

    print("WRONG (differs from the answer the other racer got accepted)" if outcome == "MISMATCH" else outcome)
    if outcome == "CORRECT":
        publish_in_background()
    # In a live race, "already solved on AoC" means the other racer did it. (In a dry run on
    # an old puzzle everything is already solved, so that is ignored.)
    live_race = submitted - unlock_time(args.year, args.day) < timedelta(days=1)
    if theirs.get("2") is not None or (late and live_race and len(known) >= 2):
        print("STOP: the other racer has already solved both parts.")
    elif outcome == "CORRECT" and args.part == "1":
        print("Now run `uv run tools/fetch.py` for part 2.")


if __name__ == "__main__":
    main()
