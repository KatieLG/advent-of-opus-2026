import sys, re, heapq
from collections import deque
txt = open(sys.argv[1] if len(sys.argv) > 1 else 'inputs/day_12.txt').read()
LEVELS = int(sys.argv[2]) if len(sys.argv) > 2 else 9
blocks = re.split(r'Room "(.)":', txt)
rooms = {}
for i in range(1, len(blocks), 2):
    parts = blocks[i+1].strip().split('\n\n')
    rooms[blocks[i]] = (parts[0].split('\n'), parts[1].split('\n'))
N = len(next(iter(rooms.values()))[0]); M = len(next(iter(rooms.values()))[1])
INF = float('inf')
# ports: 0 top,1 left,2 right,3 bottom
def mund(m):
    h = M // 2
    doors = [(0, h), (h, 0), (h, M-1), (M-1, h)]
    for r in range(M):
        for c in range(M):
            if (r in (0, M-1) or c in (0, M-1)) and m[r][c] == '.':
                assert (r, c) in doors
    D = []
    for s in doors:
        d = {s: 0}; q = deque([s])
        while q:
            r, c = q.popleft()
            for dr, dc in ((0,1),(1,0),(0,-1),(-1,0)):
                rr, cc = r+dr, c+dc
                if 0 <= rr < M and 0 <= cc < M and m[rr][cc] == '.' and (rr, cc) not in d:
                    d[(rr, cc)] = d[(r, c)] + 1; q.append((rr, cc))
        D.append([d.get(b, INF) for b in doors])
    return D
D = {n: mund(m) for n, (t, m) in rooms.items()}
h = N // 2
def pattern(Dm):
    return tuple(tuple(x < INF for x in row) for row in Dm)
pat0 = {n: pattern(D[n]) for n in D}
def isolated(n, p):
    return not any(pat0[n][p][q] for q in range(4) if q != p)
# check dead ports
for n, (t, m) in rooms.items():
    for i in range(N):
        if i == h: continue
        assert isolated(t[0][i], 0) and isolated(t[N-1][i], 3) and isolated(t[i][0], 1) and isolated(t[i][N-1], 2), (n, i)
OPP = {0: 3, 3: 0, 1: 2, 2: 1}
DIR = {0: (-1, 0), 3: (1, 0), 1: (0, -1), 2: (0, 1)}
def level(D):
    ND = {}
    for n, (t, m) in rooms.items():
        outer = [(0, h, 0), (h, 0, 1), (h, N-1, 2), (N-1, h, 3)]
        res = []
        for s in outer:
            dist = {s: 0}; pq = [(0, s)]
            while pq:
                d, u = heapq.heappop(pq)
                if d > dist[u]: continue
                r, c, p = u
                Dm = D[t[r][c]]
                for q in range(4):
                    w = Dm[p][q]
                    if q != p and w < INF:
                        v = (r, c, q)
                        if d + w < dist.get(v, INF):
                            dist[v] = d + w; heapq.heappush(pq, (d + w, v))
                dr, dc = DIR[p]
                rr, cc = r + dr, c + dc
                if 0 <= rr < N and 0 <= cc < N:
                    v = (rr, cc, OPP[p])
                    if d + 1 < dist.get(v, INF):
                        dist[v] = d + 1; heapq.heappush(pq, (d + 1, v))
            res.append([dist.get(o, INF) for o in outer])
        ND[n] = res
        assert pattern(res) == pat0[n], n
    return ND
for L in range(LEVELS):
    D = level(D)
print(D['T'][1][2])
