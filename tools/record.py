"""Record animations/day_XX/index.html as animations/day_XX/day_XX.webp.

The page must set window.FRAME_COUNT and window.renderFrame(i), which draws
frame i synchronously, and set window.READY = true once it has loaded. The
page is recorded at 800x450; --width scales the WebP down. Start, middle and
end frames are saved to logs/ as PNGs so they can be checked by eye.
"""

import argparse
import io
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

from aoclib import ROOT, day_id, parse_args

VIEWPORT = {"width": 800, "height": 450}
MAX_MB = 1.5


def capture_frames(page_path: Path) -> list[Image.Image]:
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"]
        )
        page = browser.new_page(viewport=VIEWPORT)
        page.on("console", lambda msg: print(f"[page] {msg.text}") if msg.type == "error" else None)
        page.on("pageerror", lambda error: print(f"[page error] {error}"))
        page.goto(page_path.as_uri())
        page.wait_for_function("window.READY === true", timeout=60_000)
        frames = []
        for i in range(int(page.evaluate("window.FRAME_COUNT"))):
            page.evaluate("i => window.renderFrame(i)", i)
            frames.append(Image.open(io.BytesIO(page.screenshot())).convert("RGB"))
        browser.close()
    return frames


def save_webp(frames: list[Image.Image], path: Path, fps: int, width: int, quality: int) -> None:
    if width != VIEWPORT["width"]:
        height = round(width * VIEWPORT["height"] / VIEWPORT["width"])
        frames = [frame.resize((width, height), Image.Resampling.LANCZOS) for frame in frames]
    frames[0].save(
        path,
        save_all=True,
        append_images=frames[1:],
        duration=round(1000 / fps),
        loop=0,
        quality=quality,
        method=6,
        minimize_size=True,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fps", type=int, default=20)
    parser.add_argument("--width", type=int, default=800)
    parser.add_argument("--quality", type=int, default=70)
    args = parse_args(__doc__, parser)

    name = day_id(args.day)
    folder = ROOT / "animations" / name
    webp_path = folder / f"{name}.webp"
    previews = ROOT / "logs"
    previews.mkdir(exist_ok=True)

    frames = capture_frames(folder / "index.html")
    if not frames:
        raise SystemExit("window.FRAME_COUNT is 0: nothing to record")
    for label, index in [("start", 0), ("middle", len(frames) // 2), ("end", len(frames) - 1)]:
        frames[index].save(previews / f"{name}_{label}.png")
    save_webp(frames, webp_path, args.fps, args.width, args.quality)

    size_mb = webp_path.stat().st_size / 1_000_000
    print(f"{webp_path}: {len(frames)} frames, {size_mb:.2f} MB")
    print(f"Preview frames: {previews}/{name}_{{start,middle,end}}.png")
    if size_mb > MAX_MB:
        print(f"TOO BIG: over {MAX_MB} MB. Simplify the motion, use fewer frames, "
              "a smaller --width or a lower --quality.")


if __name__ == "__main__":
    main()
