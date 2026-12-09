import sys
g=[l for l in open(sys.argv[1] if len(sys.argv)>1 else 'inputs/day_09.txt').read().split('\n') if l]
H=len(g);W=len(g[0])
S={'|':'UD','-':'LR','F':'DR','7':'DL','L':'UR','J':'UL'}
cost={'|':2,'-':3,'F':5,'7':7,'L':11,'J':13}
D={'U':(-1,0),'D':(1,0),'L':(0,-1),'R':(0,1)}
O={'U':'D','D':'U','L':'R','R':'L'}
dom={}
for r in range(H):
  for c in range(W):
    ch=g[r][c]
    if ch=='#':continue
    dom[(r,c)]=set(S) if ch=='.' else {ch}
ch=True
while ch:
  ch=False
  for p,ds in dom.items():
    r,c=p;new=set()
    for s in ds:
      ok=True
      for d,(dr,dc) in D.items():
        q=(r+dr,c+dc);want=d in S[s]
        if q not in dom:
          if want:ok=False;break
        else:
          if not any((O[d] in S[t])==want for t in dom[q]):ok=False;break
      if ok:new.add(s)
    if new!=ds:dom[p]=new;ch=True
print(sum(cost[next(iter(v))]*(1+r+1000*c) for (r,c),v in dom.items() if len(v)==1))
