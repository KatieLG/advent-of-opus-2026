#!/usr/bin/env bash
# Run a command in a fresh clone of this repo, for `make solve` and `make animate`.
# Publishing resets its checkout to origin/main, so it must never run in your working copy.
#
# Needs the bot account's AoC session in the keychain (never ~/.config/aocd, which is personal):
#   security add-generic-password -a "$USER" -s advent-of-opus-aoc-session -w
set -euo pipefail

repo="$(git -C "$(dirname "$0")/.." remote get-url origin)"
cache="$HOME/Library/Caches/advent-of-opus-2026"

# Keep only the last few days' clones
mkdir -p "$cache"
find "$cache" -mindepth 1 -maxdepth 1 -type d -mtime +3 -exec rm -rf {} +

run_dir="$(mktemp -d "$cache/run-XXXXXX")"
git clone --quiet --depth 1 "$repo" "$run_dir"
echo "Running in $run_dir"
cd "$run_dir"
export AOC_RUNNER=local AOC_PUBLISH=1
exec "$@"
