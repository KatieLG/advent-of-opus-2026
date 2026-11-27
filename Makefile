# Manual runs. Pass day=N (and year=YYYY for old puzzles), e.g. make race year=2025 day=1
year ?= 2026
force ?= false

.PHONY: help sync race race-github animate watch fetch status readme record require-day

help:
	@echo "make race year=2025 day=1         race locally now, in a fresh clone (redoes solved days)"
	@echo "make animate year=2025 day=1      have Claude animate a solved day here, then publish it"
	@echo "make race-github year=2025 day=1  start the GitHub workflow (force=true to redo a solved day)"
	@echo "make watch                        follow the latest GitHub run"
	@echo "make fetch day=1                  fetch puzzle text and input into this copy (gitignored)"
	@echo "make status day=1                 say whether the day is already solved"
	@echo "make record day=1                 record animations/day_XX/index.html as a GIF"
	@echo "make readme                       rebuild the README results and animations"
	@echo "make sync                         install the Python packages and Playwright's Chromium"

require-day:
	@if [ -z "$(day)" ]; then echo "Pass day=N, e.g. make $(MAKECMDGOALS) day=1"; exit 1; fi

sync:
	uv sync
	uv run playwright install chromium

# Runs here, like the GitHub animation job, then commits and pushes the animation and README.
# Needs the day's solution in solutions/ (after make race, git pull to get it) and no
# uncommitted changes to tracked files.
animate: require-day
	AOC_YEAR=$(year) AOC_DAY=$(day) ./animate.sh
	AOC_YEAR=$(year) AOC_DAY=$(day) AOC_PUBLISH=1 uv run tools/publish.py --animation

# Runs in a fresh clone, never here: publishing resets its checkout to origin/main.
race: require-day
	AOC_YEAR=$(year) AOC_DAY=$(day) FORCE=1 local/race-local.sh

race-github: require-day
	gh workflow run solve.yml -f year=$(year) -f day=$(day) -f force=$(force)

watch:
	gh run watch "$$(gh run list --workflow solve.yml --limit 1 --json databaseId --jq '.[0].databaseId')"

fetch: require-day
	uv run tools/fetch.py --year $(year) --day $(day)

status: require-day
	-uv run tools/status.py --year $(year) --day $(day)

record: require-day
	uv run tools/record_gif.py --year $(year) --day $(day)

readme:
	uv run tools/readme.py
