import sys
from pathlib import Path

import networkx as nx
import z3

Cell = tuple[int, int]
Edge = frozenset[Cell]

DIRECTIONS = {"U": (-1, 0), "D": (1, 0), "L": (0, -1), "R": (0, 1)}
SHAPES = {"|": "UD", "-": "LR", "F": "DR", "7": "DL", "L": "UR", "J": "UL"}
COSTS = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}


def parse(text: str) -> dict[Cell, str]:
    return {
        (r, c): tile
        for r, line in enumerate(text.splitlines())
        for c, tile in enumerate(line)
        if tile != "#"
    }


def step(cell: Cell, direction: str) -> Cell:
    """Return the neighbour of `cell` in `direction`."""
    dr, dc = DIRECTIONS[direction]
    return cell[0] + dr, cell[1] + dc


def incident_edges(board: dict[Cell, str]) -> dict[Cell, list[Edge]]:
    """Map each cell to the edges joining it to its non-obstruction neighbours."""
    return {
        cell: [frozenset((cell, step(cell, d))) for d in DIRECTIONS if step(cell, d) in board]
        for cell in board
    }


def known_edges(board: dict[Cell, str]) -> dict[Edge, bool]:
    """Return the edges the undamaged traces force to be used or unused."""
    known = {}
    for cell, tile in board.items():
        if tile in SHAPES:
            for d in DIRECTIONS:
                known[frozenset((cell, step(cell, d)))] = d in SHAPES[tile]
    return known


def deduce(board: dict[Cell, str]) -> dict[Edge, bool]:
    """Propagate 'every trace has exactly two connections' until nothing changes."""
    edges = incident_edges(board)
    known = known_edges(board)
    changed = True
    while changed:
        changed = False
        for cell, cell_edges in edges.items():
            used = [e for e in cell_edges if known.get(e) is True]
            possible = [e for e in cell_edges if known.get(e) is not False]
            for e in cell_edges:
                if e not in known and (len(used) == 2 or len(possible) == 2):
                    known[e] = len(possible) == 2
                    changed = True
    return known


def shape(cell: Cell, used: set[Edge]) -> str:
    """Return the trace at `cell` connecting along exactly two used edges."""
    directions = "".join(d for d in DIRECTIONS if frozenset((cell, step(cell, d))) in used)
    return next(tile for tile, dirs in SHAPES.items() if dirs == directions)


def print_time(cells: list[Cell], used: set[Edge]) -> int:
    """Sum the print times of the traces at `cells`."""
    return sum(COSTS[shape((r, c), used)] * (1 + r + 1000 * c) for r, c in cells)


def part_one(board: dict[Cell, str]) -> int:
    used = {e for e, is_used in deduce(board).items() if is_used}
    deduced = [
        cell
        for cell, cell_edges in incident_edges(board).items()
        if len(used.intersection(cell_edges)) == 2
    ]
    return print_time(deduced, used)


def single_loop(board: dict[Cell, str]) -> set[Edge]:
    """Find the closed loop through every cell, cutting off smaller loops as they appear."""
    edges = incident_edges(board)
    variables = {e: z3.Bool(str(sorted(e))) for cell_edges in edges.values() for e in cell_edges}
    solver = z3.Solver()
    for cell_edges in edges.values():
        solver.add(z3.PbEq([(variables[e], 1) for e in cell_edges], 2))
    for edge, is_used in known_edges(board).items():
        if edge in variables:
            solver.add(variables[edge] == is_used)
    while True:
        assert solver.check() == z3.sat
        model = solver.model()
        used = {e for e, v in variables.items() if z3.is_true(model[v])}
        loops = list(nx.connected_components(nx.Graph(tuple(e) for e in used)))
        if len(loops) == 1:
            return used
        for loop in loops:
            leaving = {e for cell in loop for e in edges[cell] if not e <= loop}
            solver.add(z3.Or([variables[e] for e in leaving]))


def part_two(board: dict[Cell, str]) -> int:
    return print_time(list(board), single_loop(board))


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "inputs/day_09.txt"
    data = parse(Path(path).read_text())
    print(part_one(data))
    print(part_two(data))
