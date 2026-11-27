"""Shared helpers for talking to adventofcode.com and finding this repo's files."""

import argparse
import json
import os
import re
import urllib.error
import urllib.parse
import urllib.request
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE_URL = "https://adventofcode.com"
USER_AGENT = os.environ.get("AOC_USER_AGENT", "advent-of-opus-2026 automated solver (urllib)")
TOKEN_FILE = Path.home() / ".config" / "aocd" / "token"


def parse_args(description: str, parser: argparse.ArgumentParser | None = None) -> argparse.Namespace:
    """Parse --year/--day, defaulting to the AOC_YEAR/AOC_DAY environment variables."""
    parser = parser or argparse.ArgumentParser(description=description)
    parser.add_argument("--year", type=int, default=int(os.environ.get("AOC_YEAR", "2026")))
    day = os.environ.get("AOC_DAY")
    parser.add_argument("--day", type=int, default=int(day) if day else None, required=day is None)
    return parser.parse_args()


def session() -> str:
    """The AoC session cookie, from AOC_SESSION or the aocd token file."""
    token = os.environ.get("AOC_SESSION") or (TOKEN_FILE.read_text().strip() if TOKEN_FILE.exists() else "")
    if not token:
        raise SystemExit("Set AOC_SESSION or put the session token in ~/.config/aocd/token")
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


def check_login(year: int) -> None:
    """Exit early if the session cookie no longer logs in."""
    if "/auth/logout" not in request(f"/{year}"):
        raise SystemExit("The AoC session is not logged in: it has probably expired")


def day_id(day: int) -> str:
    return f"day_{day:02d}"


def unlock_time(year: int, day: int) -> datetime:
    """Puzzles unlock at midnight EST, which is 05:00 UTC."""
    return datetime(year, 12, day, 5, tzinfo=UTC)


def now() -> datetime:
    return datetime.now(UTC)


def results_path(day: int) -> Path:
    return ROOT / "results" / f"{day_id(day)}.json"


def load_results(year: int, day: int) -> dict:
    path = results_path(day)
    if path.exists():
        return json.loads(path.read_text())
    return {"year": year, "day": day, "parts": {"1": {"attempts": []}, "2": {"attempts": []}}}


def save_results(results: dict) -> None:
    path = results_path(results["day"])
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(results, indent=2) + "\n")


def answers_on_page(html: str) -> list[str]:
    """Answers already accepted, as shown on the puzzle page."""
    return re.findall(r"Your puzzle answer was <code>(.*?)</code>", html)
