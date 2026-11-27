Advent of Code {{YEAR}} day {{DAY}} is solved: the solution is in `solutions/fast/day_{{DD}}.py`, the
puzzle text in `puzzle/day_{{DD}}.md` and the input in `inputs/day_{{DD}}.txt`. Now make a short,
simple but pretty animation of the puzzle for the README. There is no time pressure now: aim for
something that looks good.

## The page

Write `animations/day_{{DD}}/index.html`:

- **Self-contained:** one file, using three.js from jsDelivr through an import map, pinned to an
  exact version. Use other libraries only if they really help.
- **Fixed size:** an 800×450 canvas. Create the renderer with
  `{ antialias: true, preserveDrawingBuffer: true }`.
- **Frame contract:** the recorder needs all three of these.
  - Set `window.FRAME_COUNT` to between 120 and 200 frames. It records at 20 fps.
  - `window.renderFrame(i)` draws frame `i` synchronously.
  - Set `window.READY = true` once everything has loaded.
- **Deterministic:** don't use `requestAnimationFrame`, clocks or unseeded `Math.random`. Every
  frame must depend only on `i`.

## What to show

- **The idea:** show what makes the puzzle interesting, such as how the state changes or the path
  the solution takes. Simple and clear beats clever.
- **Calm, not busy:** it should be pleasant to glance at, not intense. Move slowly, and only a few
  things at a time. Show a handful of representative steps rather than racing through every one.
  No particles, bursts, flashes, glows, motion blur, shake or rapidly ticking counters.
- **The look:** a dark background, a small harmonious palette, soft lighting, and a still or very
  slowly drifting camera. Ease in at the start and hold at the end so it loops cleanly.
- **Small file:** it goes in the README, so keep it light. Large still areas and few moving pixels
  compress best; busy textures, noise and gradients that shift every frame don't.
- **No title text:** don't put the day number or puzzle title in the animation. The README shows
  them in a heading above each animation. Small labels that explain what's on screen are fine.
- **Data:** if you need data from the solution, write a small derived file,
  `animations/day_{{DD}}/data.js`, holding computed and downsampled visual state. Never embed the
  raw input text or the puzzle text, since AoC asks that they aren't shared.

## Record it

1. Run `uv run tools/record.py`. It saves `animations/day_{{DD}}/day_{{DD}}.webp` and takes a
   minute or two.
2. Look at the preview PNGs it saves in `logs/` and fix anything that looks wrong: blank frames,
   things off-screen, labels you can't read. Record again after each fix.
3. Aim for under 1 MB; it must be under 1.5 MB. If it's too big, first make the motion simpler,
   then use fewer frames, `--width 640` or `--quality 60`.

Stop once the WebP is recorded and looks good.
