"""Rebuild the results table and the animation section of README.md."""

import json
import re

from aoclib import ROOT, day_id

README = ROOT / "README.md"


def duration(seconds: float | None) -> str:
    if seconds is None:
        return "–"
    minutes, secs = divmod(round(seconds), 60)
    hours, minutes = divmod(minutes, 60)
    return f"{hours}:{minutes:02d}:{secs:02d}" if hours else f"{minutes}:{secs:02d}"


def results_table() -> str:
    rows = [
        "| Day | Puzzle | Part 1 | Part 2 | Wrong answers | Solution |",
        "| --- | ------ | ------ | ------ | ------------- | -------- |",
    ]
    for path in sorted((ROOT / "results").glob("day_*.json")):
        result = json.loads(path.read_text())
        name = day_id(result["day"])
        parts = result["parts"]
        wrong = sum(
            a["outcome"].startswith("WRONG") for part in parts.values() for a in part["attempts"]
        )
        rows.append(
            f"| {result['day']} | {result.get('title', '')} "
            f"| {duration(parts['1'].get('seconds'))} | {duration(parts['2'].get('seconds'))} "
            f"| {wrong} | [{name}.py](/solutions/{name}.py) |"
        )
    return "\n".join(rows)


def animations() -> str:
    sections = []
    for gif in sorted((ROOT / "animations").glob("day_*/day_*.gif")):
        name = gif.stem
        day = int(name.removeprefix("day_"))
        results = ROOT / "results" / f"{name}.json"
        title = json.loads(results.read_text()).get("title", "") if results.exists() else ""
        heading = f"### Day {day:02d}" + (f" - {title}" if title else "")
        sections.append(
            f'{heading}\n\n<p>\n  <img src="/animations/{name}/{gif.name}" '
            f'alt="Day {day:02d}" width="99%">\n</p>'
        )
    return "\n\n".join(sections) or "_None yet._"


def replace_block(text: str, marker: str, content: str) -> str:
    pattern = rf"(<!-- {marker}:start -->\n).*?(\n<!-- {marker}:end -->)"
    return re.sub(pattern, lambda m: m.group(1) + content + m.group(2), text, flags=re.DOTALL)


def main() -> None:
    text = README.read_text()
    text = replace_block(text, "results", results_table())
    text = replace_block(text, "animations", animations())
    README.write_text(text)


if __name__ == "__main__":
    main()
