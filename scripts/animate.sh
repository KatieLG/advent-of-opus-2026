#!/usr/bin/env bash
# Have Claude make the day's animation and record it as animations/day_XX/day_XX.webp.
# Run by the GitHub workflow and by `make animate`; both then publish it.
# Needs the day's solution in solutions/fast/ and Chromium for Playwright.
set -euo pipefail
cd "$(dirname "$0")/.."

export AOC_YEAR="${AOC_YEAR:-2026}"
: "${AOC_DAY:?Set AOC_DAY}"
dd="$(printf '%02d' "$AOC_DAY")"

if [ ! -f "solutions/fast/day_$dd.py" ]; then
  echo "No solutions/fast/day_$dd.py to animate: solve the day first"
  exit 1
fi

uv run tools/fetch.py

mkdir -p logs
prompt="$(sed -e "s/{{YEAR}}/$AOC_YEAR/g" -e "s/{{DAY}}/$AOC_DAY/g" -e "s/{{DD}}/$dd/g" prompts/animate.md)"
# Same isolation as solve.sh. The transcript quotes the puzzle, so it goes to a gitignored file.
claude -p "$prompt" \
  --model "${CLAUDE_MODEL:-claude-opus-5-5}" \
  --effort high \
  --safe-mode \
  --setting-sources project \
  --append-system-prompt "$(cat CLAUDE.md)" \
  --permission-mode dontAsk \
  --allowedTools "Read,Write,Edit,Glob,Grep,Bash(uv run *)" \
  --max-turns 120 \
  --no-session-persistence \
  --output-format stream-json --verbose \
  > logs/animate.jsonl || echo "claude exited with status $?"

uv run tools/summary.py logs/animate.jsonl "Day $AOC_DAY animation" \
  | tee -a "${GITHUB_STEP_SUMMARY:-/dev/null}"

webp="animations/day_$dd/day_$dd.webp"
if [ ! -f "$webp" ]; then
  echo "No animation was recorded"
  exit 1
fi
echo "Recorded $webp"
