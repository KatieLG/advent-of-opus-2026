import sys, networkx as nx
G=nx.Graph()
for l in open(sys.argv[1] if len(sys.argv)>1 else 'inputs/day_06.txt').read().split('\n'):
    if not l.strip(): continue
    a,b=l.split('-')
    for x in b.split(','): G.add_edge(int(a),int(x))
corners=[n for n in G if G.degree(n)==2]
ds=[nx.single_source_shortest_path_length(G,c) for c in corners]
print([n for n in G if len({d[n] for d in ds})==1])
N=int(round(len(G)**.5))
d0=ds[0]; j=[i for i in range(1,4) if d0[corners[i]]==N-1][0]; d1=ds[j]
pos={}
for n in G:
    r=(d0[n]+d1[n]-(N-1))//2; pos[n]=(r,d0[n]-r)
if len(sys.argv)>1: T={1:(11,20),2:(10,22),3:(12,20)}; Q=7
else: T={1:(47,30),2:(29,59),3:(56,35)}; Q=2026
for a,b,c,d in [(1,0,0,1),(0,1,1,0),(-1,0,0,1),(1,0,0,-1),(-1,0,0,-1),(0,-1,1,0),(0,1,-1,0),(0,-1,-1,0)]:
    f=lambda p:(a*p[0]+b*p[1],c*p[0]+d*p[1])
    x1,y1=f(pos[1]); tx,ty=T[1][0]-x1,T[1][1]-y1
    if all((f(pos[k])[0]+tx,f(pos[k])[1]+ty)==T[k] for k in (2,3)):
        x,y=f(pos[Q]); print(f"{x+tx},{y+ty}")
