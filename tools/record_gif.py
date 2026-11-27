"""Record animations/day_XX/index.html as animations/day_XX/day_XX.gif.

The page must set window.FRAME_COUNT and window.renderFrame(i), which draws
frame i synchronously, and set window.READY = true once it has loaded. The
page is recorded at 800x450; --width scales the GIF down. Start, middle and
end frames are saved to logs/ as PNGs so they can be checked by eye.
"""

import argparse
import shutil
import subprocess
import tempfile
from pathlib import Path

from playwright.sync_api import sync_playwright

from aoclib import ROOT, day_id, parse_args

VIEWPORT = {"width": 800, "height": 450}
MAX_MB = 8


def capture_frames(page_path: Path, frames_dir: Path) -> int:
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"]
        )
        page = browser.new_page(viewport=VIEWPORT)
        page.on("console", lambda msg: print(f"[page] {msg.text}") if msg.type == "error" else None)
        page.on("pageerror", lambda error: print(f"[page error] {error}"))
        page.goto(page_path.as_uri())
        page.wait_for_function("window.READY === true", timeout=60_000)
        count = int(page.evaluate("window.FRAME_COUNT"))
        for i in range(count):
            page.evaluate("i => window.renderFrame(i)", i)
            page.screenshot(path=frames_dir / f"{i:04d}.png")
        browser.close()
    return count


def make_gif(frames_dir: Path, gif_path: Path, fps: int, width: int, colors: int) -> None:
    palette = (
        f"fps={fps},scale={width}:-1:flags=lanczos,split[a][b];"
        f"[a]palettegen=max_colors={colors}:stats_mode=diff[p];"
        "[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle"
    )
    subprocess.run(
        ["ffmpeg", "-loglevel", "error", "-y", "-framerate", str(fps),
         "-i", str(frames_dir / "%04d.png"), "-vf", palette, "-loop", "0", str(gif_path)],
        check=True,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fps", type=int, default=20)
    parser.add_argument("--width", type=int, default=800)
    parser.add_argument("--colors", type=int, default=128)
    args = parse_args(__doc__, parser)

    name = day_id(args.day)
    folder = ROOT / "animations" / name
    page_path = folder / "index.html"
    gif_path = folder / f"{name}.gif"
    previews = ROOT / "logs"
    previews.mkdir(exist_ok=True)

    with tempfile.TemporaryDirectory() as tmp:
        frames_dir = Path(tmp)
        count = capture_frames(page_path, frames_dir)
        if count == 0:
            raise SystemExit("window.FRAME_COUNT is 0: nothing to record")
        for label, index in [("start", 0), ("middle", count // 2), ("end", count - 1)]:
            shutil.copy(frames_dir / f"{index:04d}.png", previews / f"{name}_{label}.png")
        make_gif(frames_dir, gif_path, args.fps, args.width, args.colors)

    size_mb = gif_path.stat().st_size / 1_000_000
    print(f"{gif_path}: {count} frames, {size_mb:.1f} MB")
    print(f"Preview frames: {previews}/{name}_{{start,middle,end}}.png")
    if size_mb > MAX_MB:
        print(f"TOO BIG: over {MAX_MB} MB. Use fewer frames, a smaller --width or fewer --colors.")


if __name__ == "__main__":
    main()
