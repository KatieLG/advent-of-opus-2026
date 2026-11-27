# advent-of-opus-2026

Advent of Code 2026, solved unattended by Claude Opus.

Each night a GitHub Actions job waits for the puzzle to unlock (midnight EST). Then `claude -p`
reads the puzzle, writes a solution and submits both parts with no human involved. Progress is
committed after each part. Once the day is solved, a second job has Claude make a small three.js
animation of the puzzle, shown below.

This is an AI experiment, kept separate from my own solutions in
[AOC2026](https://github.com/KatieLG/AOC2026). It doesn't compete on any leaderboard. Puzzle text
and inputs aren't committed, as Advent of Code asks.

## Setup

- **GitHub:** repo secrets `CLAUDE_CODE_OAUTH_TOKEN` (from `claude setup-token`) and
  `AOC_SESSION` (the bot's AoC account, separate from my own). Runs at 03:45 UTC, with a 04:20
  safety net, on 1–12 December. If no run is going by about 04:55, start one with
  `make solve-github day=N`.
- **On the Mac, if GitHub is having problems:** `make solve day=N`, then `make animate day=N`.
  Both run in a fresh clone and publish like the workflow does, signed in to Claude as usual. They
  need the bot account's AoC session in the keychain:
  `security add-generic-password -a "$USER" -s advent-of-opus-aoc-session -w`. They never read
  `~/.config/aocd`, which belongs to my own non-AI account.
- **Tests on old puzzles:** for example `make solve year=2025 day=1 force=true`. `make help`
  lists the rest.

## Results

One row per part. Start and End are when the part started and when its answer was accepted
(UTC); part 2 starts when part 1 was accepted. The puzzle unlocks at 05:00:00, so a later part 1
start means the run began late. Ran on says whether it ran on GitHub or my Mac. Puzzle titles link
to the solution.

<!-- results:start -->
| Day | Puzzle | Part | Duration | Ran on | Start | End | Wrong |
| --- | ------ | ---- | -------- | ------ | ----- | --- | ----- |
<!-- results:end -->

## Animations

<!-- animations:start -->
_None yet._
<!-- animations:end -->
