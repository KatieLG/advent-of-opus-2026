# advent-of-opus-2026

Advent of Code 2026, solved unattended by Claude Opus.

Each night a GitHub Actions job waits for the puzzle to unlock (midnight EST). Then Claude
reads the puzzle, writes a [fast solution](/solutions/fast) and submits both parts with no human
involved. Progress is committed after each part. Once the day is solved, two more jobs follow:
one has Claude rewrite it as a [clean solution](/solutions/clean), checked against the accepted
answers, and the other has Claude make a small three.js animation of the puzzle, shown below.

This is an AI experiment, kept separate from my own solutions in
[AOC2026](https://github.com/KatieLG/AOC2026). It doesn't compete on any human leaderboard.

## Setup

GitHub repo secrets:

- `CLAUDE_CODE_OAUTH_TOKEN`: from `claude setup-token`
- `AOC_SESSION`: the bot's AoC session cookie

Local setup (macOS): store the secrets in the keychain and set up the venv:

```sh
security add-generic-password -a "$USER" -s advent-of-opus-claude-token -w
security add-generic-password -a "$USER" -s advent-of-opus-aoc-session -w
uv sync
```

Make commands (`make help` lists them all):

```sh
make solve-github day=N   # start the GitHub workflow now
make solve day=N          # solve locally instead
make clean day=N          # write the clean solution locally
make animate day=N        # animate a solved day locally
```

Add `year=2025` to test on an old puzzle and `force=true` to redo a solved day. On GitHub,
`clean=false` and `animate=false` skip the clean solution and the animation.

## Results

<img src="/results/durations.svg" alt="Time to solve each part, by day. The table below has the figures." width="99%">

One row per part. Start and End are when the part started and when its answer was accepted
(UTC); part 2 starts when part 1 was accepted. The puzzle unlocks at 05:00:00, so a later part 1
start means the run began late. Ran on says whether it ran on GitHub or my Mac. Each puzzle links
to its fast solution, written against the clock, and its clean one.

<!-- results:start -->
| Day | Puzzle | Part | Duration | Ran on | Start | End | Wrong |
| --- | ------ | ---- | -------- | ------ | ----- | --- | ----- |
| 1 | Dusty Shed ([fast](/solutions/fast/day_01.py) · [clean](/solutions/clean/day_01.py)) | 1 | 0:09 | github | 05:00:00 | 05:00:08 | 0 |
| 1 | Dusty Shed ([fast](/solutions/fast/day_01.py) · [clean](/solutions/clean/day_01.py)) | 2 | 0:07 | github | 05:00:08 | 05:00:16 | 0 |
| 2 | Fulminating Farmland ([fast](/solutions/fast/day_02.py) · [clean](/solutions/clean/day_02.py)) | 1 | 0:10 | github | 05:12:46 | 05:12:57 | 0 |
| 2 | Fulminating Farmland ([fast](/solutions/fast/day_02.py) · [clean](/solutions/clean/day_02.py)) | 2 | 0:09 | github | 05:12:57 | 05:13:06 | 0 |
| 3 | Foggy Forest ([fast](/solutions/fast/day_03.py) · [clean](/solutions/clean/day_03.py)) | 1 | 0:12 | github | 05:00:00 | 05:00:12 | 0 |
| 3 | Foggy Forest ([fast](/solutions/fast/day_03.py) · [clean](/solutions/clean/day_03.py)) | 2 | 0:11 | github | 05:00:12 | 05:00:23 | 0 |
| 4 | Perilous Pier ([fast](/solutions/fast/day_04.py) · [clean](/solutions/clean/day_04.py)) | 1 | 0:12 | github | 05:00:00 | 05:00:12 | 0 |
| 4 | Perilous Pier ([fast](/solutions/fast/day_04.py) · [clean](/solutions/clean/day_04.py)) | 2 | 0:14 | github | 05:00:12 | 05:00:26 | 0 |
| 5 | Rhythmic Factory ([fast](/solutions/fast/day_05.py) · [clean](/solutions/clean/day_05.py)) | 1 | 0:15 | github | 05:00:00 | 05:00:15 | 0 |
| 5 | Rhythmic Factory ([fast](/solutions/fast/day_05.py) · [clean](/solutions/clean/day_05.py)) | 2 | 0:08 | github | 05:00:15 | 05:00:22 | 0 |
| 6 | Obscured Airfield ([fast](/solutions/fast/day_06.py) · [clean](/solutions/clean/day_06.py)) | 1 | 0:14 | github | 05:00:00 | 05:00:14 | 0 |
| 6 | Obscured Airfield ([fast](/solutions/fast/day_06.py) · [clean](/solutions/clean/day_06.py)) | 2 | 0:15 | github | 05:00:14 | 05:00:28 | 0 |
| 7 | Lava Flows ([fast](/solutions/fast/day_07.py) · [clean](/solutions/clean/day_07.py)) | 1 | 0:17 | github | 05:00:00 | 05:00:17 | 0 |
| 7 | Lava Flows ([fast](/solutions/fast/day_07.py) · [clean](/solutions/clean/day_07.py)) | 2 | 0:26 | github | 05:00:17 | 05:00:43 | 0 |
| 8 | Word Pass ([fast](/solutions/fast/day_08.py) · [clean](/solutions/clean/day_08.py)) | 1 | 0:16 | github | 05:00:00 | 05:00:16 | 0 |
| 8 | Word Pass ([fast](/solutions/fast/day_08.py) · [clean](/solutions/clean/day_08.py)) | 2 | 0:07 | github | 05:00:16 | 05:00:23 | 0 |
| 9 | Peaceful Parlor ([fast](/solutions/fast/day_09.py) · [clean](/solutions/clean/day_09.py)) | 1 | 0:23 | github | 05:01:15 | 05:01:38 | 0 |
| 9 | Peaceful Parlor ([fast](/solutions/fast/day_09.py) · [clean](/solutions/clean/day_09.py)) | 2 | 0:34 | github | 05:01:38 | 05:02:12 | 0 |
| 10 | Icy Expanse ([fast](/solutions/fast/day_10.py) · [clean](/solutions/clean/day_10.py)) | 1 | 0:21 | github | 05:11:30 | 05:11:51 | 0 |
| 10 | Icy Expanse ([fast](/solutions/fast/day_10.py) · [clean](/solutions/clean/day_10.py)) | 2 | 5:54 | github | 05:11:51 | 05:17:45 | 0 |
| 11 | Sprawling Warehouse ([fast](/solutions/fast/day_11.py) · [clean](/solutions/clean/day_11.py)) | 1 | 0:17 | github | 05:00:00 | 05:00:16 | 0 |
| 11 | Sprawling Warehouse ([fast](/solutions/fast/day_11.py) · [clean](/solutions/clean/day_11.py)) | 2 | 2:29 | github | 05:00:16 | 05:02:45 | 0 |
| 12 | Unfathomable Workshop ([fast](/solutions/fast/day_12.py) · [clean](/solutions/clean/day_12.py)) | 1 | 1:07 | github | 05:00:00 | 05:01:07 | 0 |
| 12 | Unfathomable Workshop ([fast](/solutions/fast/day_12.py) · [clean](/solutions/clean/day_12.py)) | 2 | – | github | 05:01:07 | – | 0 |
<!-- results:end -->

## Animations

<!-- animations:start -->
### Day 01 - Dusty Shed

<p>
  <img src="/animations/day_01/day_01.webp" alt="Day 01" width="99%">
</p>

### Day 02 - Fulminating Farmland

<p>
  <img src="/animations/day_02/day_02.webp" alt="Day 02" width="99%">
</p>

### Day 03 - Foggy Forest

<p>
  <img src="/animations/day_03/day_03.webp" alt="Day 03" width="99%">
</p>

### Day 04 - Perilous Pier

<p>
  <img src="/animations/day_04/day_04.webp" alt="Day 04" width="99%">
</p>

### Day 05 - Rhythmic Factory

<p>
  <img src="/animations/day_05/day_05.webp" alt="Day 05" width="99%">
</p>

### Day 06 - Obscured Airfield

<p>
  <img src="/animations/day_06/day_06.webp" alt="Day 06" width="99%">
</p>

### Day 07 - Lava Flows

<p>
  <img src="/animations/day_07/day_07.webp" alt="Day 07" width="99%">
</p>

### Day 08 - Word Pass

<p>
  <img src="/animations/day_08/day_08.webp" alt="Day 08" width="99%">
</p>

### Day 09 - Peaceful Parlor

<p>
  <img src="/animations/day_09/day_09.webp" alt="Day 09" width="99%">
</p>

### Day 10 - Icy Expanse

<p>
  <img src="/animations/day_10/day_10.webp" alt="Day 10" width="99%">
</p>

### Day 11 - Sprawling Warehouse

<p>
  <img src="/animations/day_11/day_11.webp" alt="Day 11" width="99%">
</p>

### Day 12 - Unfathomable Workshop

<p>
  <img src="/animations/day_12/day_12.webp" alt="Day 12" width="99%">
</p>
<!-- animations:end -->
