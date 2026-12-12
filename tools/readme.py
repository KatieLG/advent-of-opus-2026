"""Rebuild the results chart and table and the animation section of README.md."""

import json
import re
from datetime import UTC, datetime

from aoclib import ROOT, day_id
from chart import durations_svg

README = ROOT / "README.md"
CHART = ROOT / "results" / "durations.svg"  # in results/, which every publish commits


def duration(seconds: float | None) -> str:
    if seconds is None:
        return "–"
    minutes, secs = divmod(round(seconds), 60)
    hours, minutes = divmod(minutes, 60)
    return f"{hours}:{minutes:02d}:{secs:02d}" if hours else f"{minutes}:{secs:02d}"


def clock(timestamp: str | None) -> str:
    """HH:MM:SS UTC, from an ISO timestamp."""
    return datetime.fromisoformat(timestamp).astimezone(UTC).strftime("%H:%M:%S") if timestamp else "–"


def part_times(number: str, result: dict) -> tuple[str | None, str | None, float | None]:
    """When a part started and was accepted, and the seconds between.

    Part 1 starts when the clock started: 05:00:00 if the run was waiting at unlock, so
    a later start shows it began late. Part 2 starts when part 1 was accepted, since that
    is when part 2 appears, so its duration covers part 2 alone.
    """
    parts = result.get("parts", {})
    started = result.get("started") if number == "1" else parts.get("1", {}).get("accepted_at")
    ended = parts.get(number, {}).get("accepted_at")
    seconds = (
        (datetime.fromisoformat(ended) - datetime.fromisoformat(started)).total_seconds()
        if started and ended
        else None
    )
    return started, ended, seconds


def part_row(day: int, title: str, number: str, result: dict) -> str:
    """One table row for one part."""
    part = result.get("parts", {}).get(number, {})
    wrong = sum(attempt["outcome"].startswith("WRONG") for attempt in part.get("attempts", []))
    started, ended, seconds = part_times(number, result)
    return (
        f"| {day} | {title} | {number} | {duration(seconds)} | {result.get('runner', '–')} "
        f"| {clock(started)} | {clock(ended)} | {wrong} |"
    )


def write_chart() -> None:
    """Draw results/durations.svg, which the README shows above the results table."""
    durations = {}
    for path in sorted((ROOT / "results").glob("day_*.json")):
        result = json.loads(path.read_text())
        for number in ("1", "2"):
            seconds = part_times(number, result)[2]
            if seconds and seconds >= 1:
                durations[result["day"], number] = seconds
    if durations:
        CHART.write_text(durations_svg(durations, duration(max(durations.values()))))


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
    write_chart()


if __name__ == "__main__":
    update_readme()
