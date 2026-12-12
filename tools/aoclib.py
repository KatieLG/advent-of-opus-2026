"""Shared helpers for talking to adventofcode.com and finding this repo's files."""

import argparse
import json
import os
import re
import shutil
import subprocess
import urllib.error
import urllib.parse
import urllib.request
from datetime import UTC, datetime
from functools import cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE_URL = "https://adventofcode.com"
LAST_DAY = 12
USER_AGENT = os.environ.get("AOC_USER_AGENT", "advent-of-opus-2026 automated solver (urllib)")
# The bot's own AoC account. Deliberately never ~/.config/aocd/token, which holds the
# personal (non-AI) account: AI answers must never be submitted there.
KEYCHAIN_ITEM = "advent-of-opus-aoc-session"


def parse_args(description: str, parser: argparse.ArgumentParser | None = None) -> argparse.Namespace:
    """Parse --year/--day, defaulting to the AOC_YEAR/AOC_DAY environment variables."""
    parser = parser or argparse.ArgumentParser(description=description)
    parser.add_argument("--year", type=int, default=int(os.environ.get("AOC_YEAR", "2026")))
    day = os.environ.get("AOC_DAY")
    parser.add_argument("--day", type=int, default=int(day) if day else None, required=day is None)
    return parser.parse_args()


@cache
def session() -> str:
    """The bot account's AoC session cookie: AOC_SESSION in CI, the macOS keychain locally."""
    token = os.environ.get("AOC_SESSION", "").strip()
    if not token and shutil.which("security"):
        found = subprocess.run(
            ["security", "find-generic-password", "-a", os.environ.get("USER", ""),
             "-s", KEYCHAIN_ITEM, "-w"],
            capture_output=True, text=True,
        )
        token = found.stdout.strip() if found.returncode == 0 else ""
    if not token:
        raise SystemExit(
            "No AoC session for the bot account. Set AOC_SESSION, or store it in the keychain:\n"
            f'  security add-generic-password -a "$USER" -s {KEYCHAIN_ITEM} -w'
        )
    return token


def request(path: str, data: dict[str, str] | None = None) -> str:
    """GET (or POST, when data is given) a page on adventofcode.com and return its text."""
    body = urllib.parse.urlencode(data).encode() if data else None
    headers = {"Cookie": f"session={session()}", "User-Agent": USER_AGENT}
    req = urllib.request.Request(BASE_URL + path, data=body, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            return response.read().decode()
    except urllib.error.HTTPError as error:
        if error.code == 400:
            raise SystemExit(f"AoC rejected the session for {path}: it has probably expired") from error
        raise


def check_login(year: int) -> str:
    """Exit early if the session no longer logs in; otherwise return the AoC user name.

    The name is printed before every solve, so a mix-up with the personal account shows.
    """
    page = request(f"/{year}")
    if "/auth/logout" not in page:
        raise SystemExit("The AoC session is not logged in: it has probably expired")
    user = re.search(r'<div class="user">([^<]*)', page)
    return user.group(1).strip() if user else "(unknown user)"


def day_id(day: int) -> str:
    return f"day_{day:02d}"


def unlock_time(year: int, day: int) -> datetime:
    """Puzzles unlock at midnight EST, which is 05:00 UTC."""
    return datetime(year, 12, day, 5, tzinfo=UTC)


def now() -> datetime:
    return datetime.now(UTC)


def runner() -> str:
    """Where this solve runs: "github" in CI, "local" on the Mac."""
    return os.environ.get("AOC_RUNNER", "local")


def state_path(day: int) -> Path:
    """This run's progress. Gitignored: publish.py copies it into results/."""
    return ROOT / "state" / f"{day_id(day)}.json"


def new_state(year: int, day: int) -> dict:
    return {"year": year, "day": day, "parts": {"1": {"attempts": []}, "2": {"attempts": []}}}


def load_state(year: int, day: int) -> dict:
    """This run's progress, or else the committed results, so a restarted run keeps
    the parts already accepted."""
    path = state_path(day)
    if path.exists():
        return json.loads(path.read_text())
    return load_results(year, day) or new_state(year, day)


def save_state(state: dict) -> None:
    path = state_path(state["day"])
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(state, indent=2) + "\n")


def results_path(day: int) -> Path:
    """The committed results for a day."""
    return ROOT / "results" / f"{day_id(day)}.json"


def load_results(year: int, day: int) -> dict | None:
    """The committed results for this day, ignoring any left over from another year's test run."""
    path = results_path(day)
    if not path.exists():
        return None
    results = json.loads(path.read_text())
    return results if results.get("year") == year else None


def needed_parts(day: int, results: dict) -> list[str]:
    """Parts that must be accepted before the clean solution and animation are made.

    The last day usually has only one part, so there part 2 counts only once it's accepted.
    """
    part_two = results.get("parts", {}).get("2", {})
    return ["1"] if day == LAST_DAY and not part_two.get("accepted_at") else ["1", "2"]


def answers_on_page(html: str) -> list[str]:
    """Answers already accepted, as shown on the puzzle page."""
    return re.findall(r"Your puzzle answer was <code>(.*?)</code>", html)
