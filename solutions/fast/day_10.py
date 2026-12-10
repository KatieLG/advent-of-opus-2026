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

D4 = ((-1, 0), (1, 0), (0, -1), (0, 1))
prod2 = 1
for reg in regions:
    g = reg.split("\n")
    robots = [(r, c) for r, row in enumerate(g) for c, ch in enumerate(row) if ch == "@"]
    comps = [frozenset(bfs(g, rb)) for rb in robots]
    shared = len(set(comps)) != len(comps)
    tabs = []
    starts = []
    goals = []
    for rb, comp in zip(robots, comps):
        cells = sorted(comp)
        idx = {p: i for i, p in enumerate(cells)}
        t = [[idx.get((p[0] + dr, p[1] + dc), i) for (dr, dc) in D4] for i, p in enumerate(cells)]
        tabs.append(t)
        starts.append(idx[rb])
        goals.append(frozenset(idx[p] for p in cells if g[p[0]][p[1]] == "S"))
    n = len(robots)
    s0 = tuple(starts)
    if n >= 6:
        import heapq
        INF = 10**9
        def pairdist(i, j):
            ti, tj = tabs[i], tabs[j]
            ni, nj = len(ti), len(tj)
            revi = [[[] for _ in range(ni)] for _ in range(4)]
            revj = [[[] for _ in range(nj)] for _ in range(4)]
            for c in range(ni):
                for d in range(4):
                    revi[d][ti[c][d]].append(c)
            for c in range(nj):
                for d in range(4):
                    revj[d][tj[c][d]].append(c)
            dist = [INF] * (ni * nj)
            q = deque()
            for a in goals[i]:
                for b in goals[j]:
                    dist[a * nj + b] = 0
                    q.append((a, b))
            while q:
                a, b = q.popleft()
                nd = dist[a * nj + b] + 1
                for d in range(4):
                    for pa in revi[d][a]:
                        for pb in revj[d][b]:
                            k = pa * nj + pb
                            if dist[k] == INF:
                                dist[k] = nd
                                q.append((pa, pb))
            return dist, nj
        pairs = []
        for i in range(n):
            for j in range(i + 1, n):
                dd, nj = pairdist(i, j)
                pairs.append((i, j, dd, nj))
        def h(st):
            return max(dd[st[i] * nj + st[j]] for i, j, dd, nj in pairs)
        g0 = {s0: 0}
        pq = [(h(s0), 0, s0)]
        steps = None
        while pq:
            f, gc, st = heapq.heappop(pq)
            if gc > g0[st]:
                continue
            if all(st[i] in goals[i] for i in range(n)):
                steps = gc
                break
            for d in range(4):
                ns = tuple(tabs[i][st[i]][d] for i in range(n))
                if ns not in g0 or g0[ns] > gc + 1:
                    g0[ns] = gc + 1
                    heapq.heappush(pq, (gc + 1 + h(ns), gc + 1, ns))
        print(n, shared, steps, len(g0), file=sys.stderr)
        prod2 *= steps
        continue
    seen = {s0}
    frontier = [s0]
    steps = 0
    done = all(s0[i] in goals[i] for i in range(n))
    while not done:
        steps += 1
        nf = []
        for st in frontier:
            for d in range(4):
                ns = tuple(tabs[i][st[i]][d] for i in range(n))
                if ns not in seen:
                    seen.add(ns)
                    nf.append(ns)
                    if all(ns[i] in goals[i] for i in range(n)):
                        done = True
        frontier = nf
        if not nf:
            print("unreachable", file=sys.stderr)
            break
    print(n, shared, steps, len(seen), file=sys.stderr)
    prod2 *= steps
print(prod2)
