#!/usr/bin/env bash
# Race to solve one day: wait for unlock, let Claude solve it, publish the result.
# Run by both the GitHub workflow (AOC_RACER=github) and local/race-local.sh (AOC_RACER=local).
# Publishing resets this checkout to origin/main, so run it only in a dedicated clone.
set -euo pipefail
cd "$(dirname "$0")"

export AOC_YEAR="${AOC_YEAR:-2026}"
export AOC_DAY="${AOC_DAY:-$(date -u +%-d)}"
export AOC_RACER="${AOC_RACER:-local}"
export CLAUDE_MODEL="${CLAUDE_MODEL:-claude-opus-5-5}"
export CLAUDE_EFFORT="${CLAUDE_EFFORT:-medium}"
export AOC_PUBLISH=1
dd="$(printf '%02d' "$AOC_DAY")"

echo "Racer $AOC_RACER: $AOC_YEAR day $AOC_DAY"
uv sync --quiet

if [ "${FORCE:-0}" != "1" ] && ! uv run tools/status.py; then
  exit 0
fi

uv run tools/wait_for_unlock.py
uv run tools/fetch.py

mkdir -p logs work
prompt="$(sed -e "s/{{YEAR}}/$AOC_YEAR/g" -e "s/{{DAY}}/$AOC_DAY/g" -e "s/{{DD}}/$dd/g" prompts/solve.md)"

# --safe-mode and --setting-sources project keep the local run from picking up personal
# settings, plugins, hooks and the global CLAUDE.md, so both racers run identically.
# Safe mode also skips the project CLAUDE.md, so it is passed in explicitly.
# The transcript quotes the puzzle, so it goes to a gitignored file, never stdout.
claude -p "$prompt" \
  --model "$CLAUDE_MODEL" \
  --effort "$CLAUDE_EFFORT" \
  --safe-mode \
  --setting-sources project \
  --append-system-prompt "$(cat CLAUDE.md)" \
  --permission-mode dontAsk \
  --allowedTools "Read,Write,Edit,Glob,Grep,Bash(uv run *)" \
  --max-turns 150 \
  --no-session-persistence \
  --output-format stream-json --verbose \
  > logs/solve.jsonl || echo "claude exited with status $?"

uv run tools/summary.py logs/solve.jsonl "Day $AOC_DAY solve ($AOC_RACER)" \
  | tee -a "${GITHUB_STEP_SUMMARY:-/dev/null}"
uv run tools/publish.py
