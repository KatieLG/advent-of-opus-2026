import math
import sys
from pathlib import Path
from typing import NamedTuple

import networkx as nx

NORTH, SOUTH, WEST, EAST = (-1, 0), (1, 0), (0, -1), (0, 1)
SIDES = (NORTH, SOUTH, WEST, EAST)
EXPANSIONS = 8

type Side = tuple[int, int]
type Doors = dict[Side, dict[Side, float]]


class Room(NamedTuple):
    template: list[str]
    layout: list[str]


def parse(text: str) -> dict[str, Room]:
    rooms = {}
    for block in text.split('Room "')[1:]:
        header, template, layout = block.strip().split("\n\n")
        rooms[header[0]] = Room(template.splitlines(), layout.splitlines())
    return rooms


def door_cell(side: Side, size: int) -> tuple[int, int]:
    """The cell in the middle of the given side of a size-by-size square."""
    half = size // 2
    return half + side[0] * half, half + side[1] * half


def door_distances(graph: nx.Graph, doors: dict[Side, object]) -> Doors:
    """Shortest distances between every pair of door nodes, keyed by their sides."""
    graph.add_nodes_from(doors.values())
    distances = {}
    for side, source in doors.items():
        lengths = nx.single_source_dijkstra_path_length(graph, source)
        distances[side] = {other: lengths.get(target, math.inf) for other, target in doors.items()}
    return distances


def mundane_doors(layout: list[str]) -> Doors:
    """Door-to-door distances of a room deployed in mundane mode."""
    size = len(layout)
    graph = nx.Graph()
    for r, row in enumerate(layout):
        for c, cell in enumerate(row):
            if cell == ".":
                if r and layout[r - 1][c] == ".":
                    graph.add_edge((r, c), (r - 1, c), weight=1)
                if c and row[c - 1] == ".":
                    graph.add_edge((r, c), (r, c - 1), weight=1)
    return door_distances(graph, {side: door_cell(side, size) for side in SIDES})


def recursive_doors(template: list[str], children: dict[str, Doors]) -> Doors:
    """Door-to-door distances of a room filled with children of known door distances.

    Off-centre doors on a template's border lead nowhere, so only the middle ones count.
    """
    size = len(template)
    graph = nx.Graph()
    for r, row in enumerate(template):
        for c, name in enumerate(row):
            for a in SIDES:
                for b in SIDES:
                    if a < b and children[name][a][b] < math.inf:
                        graph.add_edge((r, c, a), (r, c, b), weight=children[name][a][b])
                for side in (SOUTH, EAST):
                    nr, nc = r + side[0], c + side[1]
                    if nr < size and nc < size:
                        opposite = (-side[0], -side[1])
                        graph.add_edge((r, c, side), (nr, nc, opposite), weight=1)
    return door_distances(graph, {side: (*door_cell(side, size), side) for side in SIDES})


def room_doors(rooms: dict[str, Room], depth: int) -> dict[str, Doors]:
    """Door distances of every room after nesting templates `depth` levels deep."""
    doors = {name: mundane_doors(room.layout) for name, room in rooms.items()}
    for _ in range(depth):
        doors = {name: recursive_doors(room.template, doors) for name, room in rooms.items()}
    return doors


def crossing_distance(rooms: dict[str, Room], expansions: int) -> int:
    """Fewest steps from the west edge to the east edge of the expanded workshop T."""
    return room_doors(rooms, expansions + 1)["T"][WEST][EAST]


def part_one(rooms: dict[str, Room]) -> int:
    return crossing_distance(rooms, EXPANSIONS)


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "inputs/day_12.txt"
    data = parse(Path(path).read_text())
    print(part_one(data))
