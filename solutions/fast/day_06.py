import sys, networkx as nx
G=nx.Graph()
for l in open(sys.argv[1] if len(sys.argv)>1 else 'inputs/day_06.txt').read().split('\n'):
    if not l.strip(): continue
    a,b=l.split('-')
    for x in b.split(','): G.add_edge(int(a),int(x))
corners=[n for n in G if G.degree(n)==2]
print(len(G),len(corners))
ds=[nx.single_source_shortest_path_length(G,c) for c in corners]
print([n for n in G if len({d[n] for d in ds})==1])
