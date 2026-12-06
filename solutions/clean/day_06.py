import sys
from math import isqrt
from pathlib import Path

import networkx as nx

ANCHORS = {1: 47 + 30j, 2: 29 + 59j, 3: 56 + 35j}
QUERY = 2026
ORIENTATIONS = [
    lambda z, u=u, flip=flip: u * (z.conjugate() if flip else z)
    for u in (1, 1j, -1, -1j)
    for flip in (False, True)
]


def parse(text: str) -> nx.Graph:
    graph = nx.Graph()
    for line in text.splitlines():
        light, neighbours = line.split("-")
        graph.add_edges_from((int(light), int(other)) for other in neighbours.split(","))
    return graph


def grid_positions(graph: nx.Graph) -> dict[int, complex]:
    """Unfold the grid, placing one corner at 0 and an adjacent corner on the real axis."""
    side = isqrt(len(graph)) - 1
    corners = [light for light, degree in graph.degree if degree == 2]
    origin = nx.single_source_shortest_path_length(graph, corners[0])
    edge = next(c for c in corners if origin[c] == side)
    across = nx.single_source_shortest_path_length(graph, edge)
    positions = {}
    for light in graph:
        y = (origin[light] + across[light] - side) // 2
        positions[light] = complex(origin[light] - y, y)
    return positions


def part_one(graph: nx.Graph) -> int:
    half = (isqrt(len(graph)) - 1) // 2
    positions = grid_positions(graph)
    return next(light for light, z in positions.items() if z == complex(half, half))


def part_two(graph: nx.Graph, anchors: dict[int, complex] = ANCHORS, query: int = QUERY) -> str:
    positions = grid_positions(graph)
    first = min(anchors)
    for orient in ORIENTATIONS:
        shift = anchors[first] - orient(positions[first])
        if all(orient(positions[light]) + shift == z for light, z in anchors.items()):
            target = orient(positions[query]) + shift
            return f"{int(target.real)},{int(target.imag)}"
    raise ValueError("no orientation matches the anchors")


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "inputs/day_06.txt"
    data = parse(Path(path).read_text())
    print(part_one(data))
    print(part_two(data))
