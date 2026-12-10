import sys
from collections import deque
import networkx as nx

path = sys.argv[1] if len(sys.argv) > 1 else "inputs/day_10.txt"
regions = open(path).read().strip("\n").split("\n\n")


def bfs(g, s):
    d = {s: 0}
    q = deque([s])
    while q:
        r, c = q.popleft()
        for dr, dc in ((0, 1), (1, 0), (0, -1), (-1, 0)):
            n = (r + dr, c + dc)
            if n not in d and 0 <= n[0] < len(g) and 0 <= n[1] < len(g[n[0]]) and g[n[0]][n[1]] != "#":
                d[n] = d[(r, c)] + 1
                q.append(n)
    return d


prod = 1
for reg in regions:
    g = reg.split("\n")
    robots = [(r, c) for r, row in enumerate(g) for c, ch in enumerate(row) if ch == "@"]
    shel = [(r, c) for r, row in enumerate(g) for c, ch in enumerate(row) if ch == "S"]
    G = nx.DiGraph()
    G.add_node("src", demand=-len(robots))
    G.add_node("snk", demand=len(robots))
    for i, rb in enumerate(robots):
        d = bfs(g, rb)
        G.add_edge("src", ("r", i), capacity=1, weight=0)
        for j, s in enumerate(shel):
            if s in d:
                G.add_edge(("r", i), ("s", j), capacity=1, weight=d[s])
    for j in range(len(shel)):
        G.add_edge(("s", j), "snk", capacity=1, weight=0)
    cost = nx.min_cost_flow_cost(G)
    print(len(robots), len(shel), len(g), len(g[0]), cost, file=sys.stderr)
    prod *= cost
print(prod)
