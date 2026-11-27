#!/usr/bin/env bash
# Have Claude make the day's animation and record it as animations/day_XX/day_XX.gif.
# Run by the GitHub workflow (which then publishes it) and by `make animate` (which doesn't).
# Needs the day's solution in solutions/, Chromium for Playwright, and ffmpeg.
set -euo pipefail
cd "$(dirname "$0")"

export AOC_YEAR="${AOC_YEAR:-2026}"
: "${AOC_DAY:?Set AOC_DAY}"
dd="$(printf '%02d' "$AOC_DAY")"

if [ ! -f "solutions/day_$dd.py" ]; then
  echo "No solutions/day_$dd.py to animate: pull the race results first, or run make race"
  exit 1
fi

# On the Mac, prefer the long-lived token in the keychain over the normal sign-in
if [ -z "${CLAUDE_CODE_OAUTH_TOKEN:-}" ] && command -v security > /dev/null; then
  if token="$(security find-generic-password -a "$USER" -s advent-of-opus-claude-token -w 2> /dev/null)"; then
    export CLAUDE_CODE_OAUTH_TOKEN="$token"
  fi
fi

uv run tools/fetch.py

mkdir -p logs
prompt="$(sed -e "s/{{YEAR}}/$AOC_YEAR/g" -e "s/{{DAY}}/$AOC_DAY/g" -e "s/{{DD}}/$dd/g" prompts/animate.md)"
# Same isolation as race.sh. The transcript quotes the puzzle, so it goes to a gitignored file.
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

gif="animations/day_$dd/day_$dd.gif"
if [ ! -f "$gif" ]; then
  echo "No GIF was recorded"
  exit 1
fi
echo "Recorded $gif"
