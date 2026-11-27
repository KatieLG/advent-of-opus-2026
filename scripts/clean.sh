#!/usr/bin/env bash
# Have Claude write a clean model solution for a solved day in work/clean/day_XX.py, then
# check it gets the accepted answers. Run by the GitHub workflow and by `make clean`; both
# then publish it, and only if the check passes.
set -euo pipefail
cd "$(dirname "$0")/.."

export AOC_YEAR="${AOC_YEAR:-2026}"
: "${AOC_DAY:?Set AOC_DAY}"
dd="$(printf '%02d' "$AOC_DAY")"

if [ ! -f "solutions/fast/day_$dd.py" ]; then
  echo "No solutions/fast/day_$dd.py: solve the day first"
  exit 1
fi

uv run tools/fetch.py

mkdir -p logs work/clean
prompt="$(sed -e "s/{{YEAR}}/$AOC_YEAR/g" -e "s/{{DAY}}/$AOC_DAY/g" -e "s/{{DD}}/$dd/g" prompts/clean.md)"
# Same isolation as solve.sh. The transcript quotes the puzzle, so it goes to a gitignored file.
claude -p "$prompt" \
  --model "${CLAUDE_MODEL:-claude-opus-5-5}" \
  --effort high \
  --safe-mode \
  --setting-sources project \
  --append-system-prompt "$(cat CLAUDE.md)" \
  --permission-mode dontAsk \
  --allowedTools "Read,Write,Edit,Glob,Grep,Bash(uv run *)" \
  --max-turns 80 \
  --no-session-persistence \
  --output-format stream-json --verbose \
  > logs/clean.jsonl || echo "claude exited with status $?"

uv run tools/summary.py logs/clean.jsonl "Day $AOC_DAY clean solution" \
  | tee -a "${GITHUB_STEP_SUMMARY:-/dev/null}"

uv run tools/verify.py
