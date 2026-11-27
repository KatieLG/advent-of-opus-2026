#!/usr/bin/env bash
# The local racer. Cronbook runs it every day at 04:59 (UK time, which is UTC in December);
# it does nothing outside 1-12 December 2026.
#
# It clones the repo fresh into a cache folder (race.sh resets its checkout, so it must
# never run in your working copy) and runs race.sh there as AOC_RACER=local.
#
# Needs, once:
#   - the Claude token in the keychain:
#       security add-generic-password -a "$USER" -s advent-of-opus-claude-token -w
#     (paste the token from `claude setup-token` when asked)
#   - the bot account's AoC session in the keychain (never ~/.config/aocd, which is personal):
#       security add-generic-password -a "$USER" -s advent-of-opus-aoc-session -w
#   - the Mac awake at 04:59 (see the README)
set -euo pipefail

# launchd starts jobs with a bare PATH
export PATH="$HOME/.local/bin:$HOME/.local/share/mise/shims:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin"

# A manual run (make race) sets AOC_DAY and skips the season check
if [ -z "${AOC_DAY:-}" ]; then
  if [ "$(date -u +%Y-%m)" != "2026-12" ] || [ "$(date -u +%-d)" -gt 12 ]; then
    echo "Not race season ($(date -u +%F)): nothing to do"
    exit 0
  fi
fi
export AOC_YEAR="${AOC_YEAR:-2026}"

for tool in git uv claude; do
  command -v "$tool" > /dev/null || { echo "Missing $tool on PATH"; exit 1; }
done

if token="$(security find-generic-password -a "$USER" -s advent-of-opus-claude-token -w 2> /dev/null)"; then
  export CLAUDE_CODE_OAUTH_TOKEN="$token"
else
  echo "No Claude token in the keychain: falling back to your normal Claude sign-in"
fi

repo="https://github.com/KatieLG/advent-of-opus-2026.git"
cache="$HOME/Library/Caches/advent-of-opus-2026"
run_dir="$cache/$(date -u +%Y-%m-%d)-$(date +%s)"

# Keep only the last few nights' clones
mkdir -p "$cache"
find "$cache" -mindepth 1 -maxdepth 1 -type d -mtime +3 -exec rm -rf {} +

git clone --quiet --depth 1 "$repo" "$run_dir"
echo "Racing in $run_dir"
AOC_RACER=local exec "$run_dir/race.sh"
