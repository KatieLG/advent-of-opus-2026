#!/usr/bin/env bash
# Solve one day: wait for unlock, let Claude solve it, publish the result.
# Run by the GitHub workflow (AOC_RUNNER=github) and by `make solve` (AOC_RUNNER=local).
# Publishing resets this checkout to origin/main, so run it only in a dedicated clone.
set -euo pipefail
cd "$(dirname "$0")/.."

export AOC_YEAR="${AOC_YEAR:-2026}"
export AOC_DAY="${AOC_DAY:-$(date -u +%-d)}"
export AOC_RUNNER="${AOC_RUNNER:-local}"
export CLAUDE_MODEL="${CLAUDE_MODEL:-claude-opus-5-5}"
export CLAUDE_EFFORT="${CLAUDE_EFFORT:-medium}"
export AOC_PUBLISH=1
dd="$(printf '%02d' "$AOC_DAY")"

echo "Solving $AOC_YEAR day $AOC_DAY on $AOC_RUNNER"
uv sync --quiet

if ! uv run tools/status.py; then
  exit 0
fi

uv run tools/wait_for_unlock.py
uv run tools/fetch.py

mkdir -p logs work
prompt="$(sed -e "s/{{YEAR}}/$AOC_YEAR/g" -e "s/{{DAY}}/$AOC_DAY/g" -e "s/{{DD}}/$dd/g" prompts/solve.md)"

# --safe-mode and --setting-sources project keep a local run from picking up personal
# settings, plugins, hooks and the global CLAUDE.md, so it runs as it would on GitHub.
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

uv run tools/summary.py logs/solve.jsonl "Day $AOC_DAY solve ($AOC_RUNNER)" \
  | tee -a "${GITHUB_STEP_SUMMARY:-/dev/null}"
uv run tools/publish.py
