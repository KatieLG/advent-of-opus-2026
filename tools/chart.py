"""Draw the README's chart of how long each part took, as an SVG."""

import math

from aoclib import LAST_DAY

WIDTH, HEIGHT = 800, 320
LEFT, RIGHT, TOP, BOTTOM = 52, 20, 64, 44
BAR, GAP = 18, 2
TICK_STEPS = (10, 30, 60, 120, 300, 600, 1800, 3600, 7200, 14400)
MAX_TICKS = 6
# An opaque background keeps it readable when GitHub's theme differs from the system's.
STYLE = """
  .surface { fill: #ffffff } .grid { stroke: #e7e7e7 } .axis { stroke: #c2c2c2 }
  text { font: 12px system-ui, -apple-system, "Segoe UI", sans-serif; fill: #666666 }
  .title { font-size: 14px; font-weight: 600 } .title, .value { fill: #191919 }
  .p1 { fill: #257de0 } .p2 { fill: #f47230 }
  @media (prefers-color-scheme: dark) {
    .surface { fill: #191919 } .grid { stroke: #303030 } .axis { stroke: #474747 }
    text { fill: #9c9c9c } .title, .value { fill: #efefef }
    .p1 { fill: #338ced } .p2 { fill: #e76624 }
  }
"""


def axis_ticks(longest: float) -> list[int]:
    """Evenly spaced ticks from 0 to just past the longest duration."""
    step = next((s for s in TICK_STEPS if longest <= s * MAX_TICKS), TICK_STEPS[-1])
    return [step * i for i in range(math.ceil(longest / step) + 1)]


def tick_label(seconds: int) -> str:
    if seconds == 0:
        return "0"
    minutes, secs = divmod(seconds, 60)
    return f"{minutes}:{secs:02d}" if secs else f"{minutes}m"


def durations_svg(durations: dict[tuple[int, str], float], longest: str) -> str:
    """A pair of bars per day, one for each part, with the longest one labelled."""
    ticks = axis_ticks(max(durations.values()))
    column = (WIDTH - LEFT - RIGHT) / LAST_DAY
    base = HEIGHT - BOTTOM

    def middle(day: int) -> float:
        return LEFT + column * (day - 0.5)

    def y(seconds: float) -> float:
        return base - seconds / ticks[-1] * (base - TOP)

    body = [
        f'<rect class="surface" width="{WIDTH}" height="{HEIGHT}" rx="8"/>',
        f'<text class="title" x="{LEFT}" y="28">Time to solve each part</text>',
    ]
    for part, left in (("1", WIDTH - RIGHT - 130), ("2", WIDTH - RIGHT - 60)):
        body.append(f'<rect class="p{part}" x="{left - 6}" y="18" width="12" height="12" rx="3"/>')
        body.append(f'<text x="{left + 11}" y="28">Part {part}</text>')
    for tick in ticks:
        body.append(
            f'<line class="{"grid" if tick else "axis"}" x1="{LEFT}" x2="{WIDTH - RIGHT}" '
            f'y1="{y(tick):.1f}" y2="{y(tick):.1f}"/>'
            f'<text x="{LEFT - 8}" y="{y(tick) + 4:.1f}" text-anchor="end">{tick_label(tick)}</text>'
        )
    for day in range(1, LAST_DAY + 1):
        body.append(f'<text x="{middle(day):.1f}" y="{base + 18}" text-anchor="middle">{day}</text>')
    body.append(f'<text x="{(LEFT + WIDTH - RIGHT) / 2}" y="{HEIGHT - 8}" text-anchor="middle">Day</text>')

    slowest = max(durations, key=durations.__getitem__)
    for (day, part), seconds in durations.items():
        left = middle(day) + (-BAR - GAP / 2 if part == "1" else GAP / 2)
        top = y(seconds)
        r = min(4, base - top)
        # Rounded at the top, square on the axis
        body.append(
            f'<path class="p{part}" d="M{left:.1f} {base}V{top + r:.1f}q0 {-r:.1f} {r:.1f} {-r:.1f}'
            f'h{BAR - 2 * r:.1f}q{r:.1f} 0 {r:.1f} {r:.1f}V{base}z"/>'
        )
        if (day, part) == slowest:
            body.append(
                f'<text class="value" x="{left + BAR / 2:.1f}" y="{top - 6:.1f}" text-anchor="middle">{longest}</text>'
            )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" '
        f'width="{WIDTH}" height="{HEIGHT}" role="img" aria-label="Time to solve each part, by day">\n'
        f"<style>{STYLE}</style>\n" + "\n".join(body) + "\n</svg>\n"
    )
