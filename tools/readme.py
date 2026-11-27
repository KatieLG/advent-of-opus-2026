"""Rebuild the results table and the animation section of README.md."""

import json
import re
from datetime import UTC, datetime

from aoclib import ROOT, day_id

README = ROOT / "README.md"


def duration(seconds: float | None) -> str:
    if seconds is None:
        return "–"
    minutes, secs = divmod(round(seconds), 60)
    hours, minutes = divmod(minutes, 60)
    return f"{hours}:{minutes:02d}:{secs:02d}" if hours else f"{minutes}:{secs:02d}"


def clock(timestamp: str | None) -> str:
    """HH:MM:SS UTC, from an ISO timestamp."""
    return datetime.fromisoformat(timestamp).astimezone(UTC).strftime("%H:%M:%S") if timestamp else "–"


def part_row(day: int, title: str, number: str, result: dict) -> str:
    """One table row for one part.

    Part 1 starts when the clock started: 05:00:00 if the run was waiting at unlock, so
    a later start shows it began late. Part 2 starts when part 1 was accepted, since that
    is when part 2 appears, so its duration covers part 2 alone.
    """
    parts = result.get("parts", {})
    part = parts.get(number, {})
    wrong = sum(attempt["outcome"].startswith("WRONG") for attempt in part.get("attempts", []))
    started = result.get("started") if number == "1" else parts.get("1", {}).get("accepted_at")
    ended = part.get("accepted_at")
    seconds = (
        (datetime.fromisoformat(ended) - datetime.fromisoformat(started)).total_seconds()
        if started and ended
        else None
    )
    return (
        f"| {day} | {title} | {number} | {duration(seconds)} | {result.get('runner', '–')} "
        f"| {clock(started)} | {clock(ended)} | {wrong} |"
    )


def results_table() -> str:
    rows = [
        "| Day | Puzzle | Part | Duration | Ran on | Start | End | Wrong |",
        "| --- | ------ | ---- | -------- | ------ | ----- | --- | ----- |",
    ]
    for path in sorted((ROOT / "results").glob("day_*.json")):
        result = json.loads(path.read_text())
        name = day_id(result["day"])
        title = result.get("title", "") or name
        links = [
            f"[{kind}](/solutions/{kind}/{name}.py)"
            for kind in ("fast", "clean")
            if (ROOT / "solutions" / kind / f"{name}.py").exists()
        ]
        if links:
            title += f" ({' · '.join(links)})"
        rows.extend(part_row(result["day"], title, number, result) for number in ("1", "2"))
    return "\n".join(rows)


def animations() -> str:
    sections = []
    for webp in sorted((ROOT / "animations").glob("day_*/day_*.webp")):
        name = webp.stem
        day = int(name.removeprefix("day_"))
        results = ROOT / "results" / f"{name}.json"
        title = json.loads(results.read_text()).get("title", "") if results.exists() else ""
        heading = f"### Day {day:02d}" + (f" - {title}" if title else "")
        sections.append(
            f'{heading}\n\n<p>\n  <img src="/animations/{name}/{webp.name}" '
            f'alt="Day {day:02d}" width="99%">\n</p>'
        )
    return "\n\n".join(sections) or "_None yet._"


def replace_block(text: str, marker: str, content: str) -> str:
    pattern = rf"(<!-- {marker}:start -->\n).*?(\n<!-- {marker}:end -->)"
    return re.sub(pattern, lambda m: m.group(1) + content + m.group(2), text, flags=re.DOTALL)


def update_readme() -> None:
    text = README.read_text()
    text = replace_block(text, "results", results_table())
    text = replace_block(text, "animations", animations())
    README.write_text(text)


if __name__ == "__main__":
    update_readme()
