# Manual runs. Pass day=N (and year=YYYY for old puzzles), e.g. make solve year=2025 day=1
year ?= 2026
force ?= false
clean ?= true
animate ?= true
FORCE := $(if $(filter true,$(force)),1,0)

.PHONY: help sync solve clean animate solve-github watch fetch status readme record require-day

help:
	@echo "make solve day=1          solve here, in a fresh clone, and publish (force=true redoes a solved day)"
	@echo "make clean day=1          write a clean solution for a solved day here, in a fresh clone, and publish"
	@echo "make animate day=1        animate a solved day here, in a fresh clone, and publish"
	@echo "make solve-github day=1   start the GitHub workflow (force=true redoes a solved day,"
	@echo "                          clean=false / animate=false skip the clean solution / animation)"
	@echo "make watch                follow the latest GitHub run"
	@echo "make fetch day=1          fetch puzzle text and input into this copy (gitignored)"
	@echo "make status day=1         say whether the day is already solved"
	@echo "make record day=1         record animations/day_XX/index.html as a WebP"
	@echo "make readme               rebuild the README results and animations"
	@echo "make sync                 install the Python packages and Playwright's Chromium"

require-day:
	@if [ -z "$(day)" ]; then echo "Pass day=N, e.g. make $(MAKECMDGOALS) day=1"; exit 1; fi

sync:
	uv sync
	uv run playwright install chromium

# These run in a fresh clone, never here: publishing resets its checkout to origin/main.
solve: require-day
	AOC_YEAR=$(year) AOC_DAY=$(day) FORCE=$(FORCE) scripts/in-clone.sh scripts/solve.sh

clean: require-day
	AOC_YEAR=$(year) AOC_DAY=$(day) scripts/in-clone.sh sh -c 'scripts/clean.sh && uv run tools/publish.py --clean'

animate: require-day
	AOC_YEAR=$(year) AOC_DAY=$(day) scripts/in-clone.sh sh -c 'scripts/animate.sh && uv run tools/publish.py --animation'

solve-github: require-day
	gh workflow run solve.yml -f year=$(year) -f day=$(day) -f force=$(force) -f clean=$(clean) -f animate=$(animate)

watch:
	gh run watch "$$(gh run list --workflow solve.yml --limit 1 --json databaseId --jq '.[0].databaseId')"

fetch: require-day
	uv run tools/fetch.py --year $(year) --day $(day)

status: require-day
	-uv run tools/status.py --year $(year) --day $(day)

record: require-day
	uv run tools/record.py --year $(year) --day $(day)

readme:
	uv run tools/readme.py
