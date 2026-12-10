import sys
from dataclasses import dataclass
from functools import reduce
from heapq import heappop, heappush
from itertools import combinations, count
from math import prod
from pathlib import Path

import numpy as np

DIRECTIONS = ((-1, 0), (1, 0), (0, -1), (0, 1))
UNREACHABLE = 10**9

Cell = tuple[int, int]


@dataclass(frozen=True)
class Room:
    """One robot's walled-off compartment, with cells numbered 0..n-1."""

    start: int
    shelters: np.ndarray
    moves: np.ndarray


def flood(grid: list[str], start: Cell) -> list[Cell]:
    """All open cells reachable from `start`."""
    seen = {start}
    stack = [start]
    while stack:
        r, c = stack.pop()
        for dr, dc in DIRECTIONS:
            nxt = (r + dr, c + dc)
            if nxt not in seen and grid[nxt[0]][nxt[1]] != "#":
                seen.add(nxt)
                stack.append(nxt)
    return sorted(seen)


def make_room(grid: list[str], robot: Cell) -> Room:
    """Number the robot's compartment and tabulate where each instruction takes it."""
    cells = flood(grid, robot)
    index = {cell: i for i, cell in enumerate(cells)}
    moves = [
        [index.get((r + dr, c + dc), i) for dr, dc in DIRECTIONS]
        for i, (r, c) in enumerate(cells)
    ]
    shelters = [grid[r][c] == "S" for r, c in cells]
    return Room(index[robot], np.array(shelters), np.array(moves))


def parse(text: str) -> list[list[Room]]:
    regions = []
    for block in text.strip().split("\n\n"):
        grid = block.splitlines()
        robots = [(r, c) for r, row in enumerate(grid) for c, ch in enumerate(row) if ch == "@"]
        regions.append([make_room(grid, robot) for robot in robots])
    return regions


def goal_distances(*rooms: Room) -> np.ndarray:
    """Fewest broadcasts from every joint position of `rooms` until all sit on shelters."""
    reached = reduce(np.logical_and.outer, (room.shelters for room in rooms))
    distances = np.where(reached, 0, UNREACHABLE)
    for steps in count(1):
        grown = reached.copy()
        for d in range(len(DIRECTIONS)):
            grown |= reached[np.ix_(*(room.moves[:, d] for room in rooms))]
        if np.array_equal(grown, reached):
            return distances
        distances[grown & ~reached] = steps
        reached = grown


def fewest_broadcasts(rooms: list[Room]) -> int:
    """A* over joint positions, bounded below by the exact cost of every pair of robots."""
    moves = [room.moves.tolist() for room in rooms]
    shelters = [room.shelters.tolist() for room in rooms]
    pairs = [
        (i, j, goal_distances(rooms[i], rooms[j]).tolist())
        for i, j in combinations(range(len(rooms)), 2)
    ]

    def estimate(state: tuple[int, ...]) -> int:
        return max((dist[state[i]][state[j]] for i, j, dist in pairs), default=0)

    start = tuple(room.start for room in rooms)
    queue = [(estimate(start), 0, start)]
    done = set()
    while queue:
        _, steps, state = heappop(queue)
        if state in done:
            continue
        done.add(state)
        if all(shelter[p] for shelter, p in zip(shelters, state)):
            return steps
        for d in range(len(DIRECTIONS)):
            nxt = tuple(move[p][d] for move, p in zip(moves, state))
            if nxt not in done:
                heappush(queue, (steps + 1 + estimate(nxt), steps + 1, nxt))
    raise ValueError("robots can never all be sheltered")


def part_one(regions: list[list[Room]]) -> int:
    """Each robot is alone in its room, so it simply walks to its nearest shelter."""
    return prod(sum(int(goal_distances(room)[room.start]) for room in rooms) for rooms in regions)


def part_two(regions: list[list[Room]]) -> int:
    return prod(fewest_broadcasts(rooms) for rooms in regions)


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "inputs/day_10.txt"
    data = parse(Path(path).read_text())
    print(part_one(data))
    print(part_two(data))
