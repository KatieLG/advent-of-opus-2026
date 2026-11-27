# advent-of-opus-2026

Advent of Code 2026, solved unattended by Claude Opus.

Each night two copies of Claude race each other: one in GitHub Actions and one on my Mac. Each
waits for the puzzle to unlock (midnight EST). Then `claude -p` reads the puzzle, writes a solution
and submits both parts with no human involved. Progress is committed after each part, and the
earliest accepted time and solution win. Once the day is solved, a second job has Claude make a
small three.js animation of the puzzle, shown below.

This is an AI experiment, kept separate from my own solutions in
[AOC2026](https://github.com/KatieLG/AOC2026). It doesn't compete on any leaderboard. Puzzle text
and inputs aren't committed, as Advent of Code asks.

## Setup

- **GitHub racer:** repo secrets `CLAUDE_CODE_OAUTH_TOKEN` (from `claude setup-token`) and
  `AOC_SESSION` (the bot's AoC account, separate from my own). Runs at 04:20 UTC, with a 04:40 safety net, on 1–12 December.
- **Local racer:** a daily Cronbook job at 04:59 that runs `local/race-local.sh`, which does
  nothing outside 1–12 December. It needs:
  - the same Claude token in the keychain:
    `security add-generic-password -a "$USER" -s advent-of-opus-claude-token -w`
  - the bot account's AoC session in the keychain:
    `security add-generic-password -a "$USER" -s advent-of-opus-aoc-session -w`. It never reads
    `~/.config/aocd`, which belongs to my own non-AI account.
  - the Mac awake and online: `sudo pmset repeat wakeorpoweron MTWRFSU 04:55:00`
- **Manual runs:** `make help` lists them, for example `make race year=2025 day=1` for a test race
  on the Mac, `make animate year=2025 day=1` to test the animation there, or
  `make race-github year=2025 day=1` to start the workflow.

## Results

One row per part, for the racer that won it. Start and End are when that racer started and when
its answer was accepted (UTC). The puzzle unlocks at 05:00:00, so a later start means the racer
began late. Wrong counts both racers' wrong answers. Puzzle titles link to the solution.

<!-- results:start -->
| Day | Puzzle | Part | Duration | Winner | Start | End | Wrong |
| --- | ------ | ---- | -------- | ------ | ----- | --- | ----- |
<!-- results:end -->

## Animations

<!-- animations:start -->
_None yet._
<!-- animations:end -->
