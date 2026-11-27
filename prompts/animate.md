Advent of Code {{YEAR}} day {{DAY}} is solved: the solution is in `solutions/day_{{DD}}.py`, the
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
- **The look:** use a dark background, a small harmonious palette, soft lighting, a gentle camera
  move, and an ease-in at the start and a hold at the end so the GIF loops cleanly.
- **No title text:** don't put the day number or puzzle title in the animation. The README shows
  them in a heading above each GIF. Small labels that explain what's on screen are fine.
- **Data:** if you need data from the solution, write a small derived file,
  `animations/day_{{DD}}/data.js`, holding computed and downsampled visual state. Never embed the
  raw input text or the puzzle text, since AoC asks that they aren't shared.

## Record it

1. Run `uv run tools/record_gif.py`.
2. Look at the preview PNGs it saves in `logs/` and fix anything that looks wrong: blank frames,
   things off-screen, labels you can't read. Record again after each fix.
3. The GIF must be under 8 MB. If it's too big, use fewer frames, `--width 640` or `--colors 64`.

Stop once the GIF is recorded and looks good.
