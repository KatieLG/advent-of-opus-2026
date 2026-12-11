import sys,re
L=open(sys.argv[1] if len(sys.argv)>1 else 'inputs/day_11.txt').read().strip().split('\n')
P=[]
for l in L:
    m=re.match(r'acc = (acc \+ (-?\d+)|(-?\d+) - acc)( if acc ([<>]) (-?\d+))?$',l)
    P.append((m.group(2) is not None, int(m.group(2) or m.group(3)), m.group(5), int(m.group(6) or 0)))
def run(a):
    for add,x,c,y in P:
        if c=='<' and not a<y: continue
        if c=='>' and not a>y: continue
        a = a+x if add else x-a
    return a
print(run(2026))
B=10**40
def merge(I):
    I.sort();R=[]
    for a,b in I:
        if R and a<=R[-1][1]+1: R[-1][1]=max(R[-1][1],b)
        else: R.append([a,b])
    return R
T=[[2026,2026]]
for add,x,c,y in reversed(P):
    if c is None: clo,chi=-B,B
    elif c=='<': clo,chi=-B,y-1
    else: clo,chi=y+1,B
    N=[]
    for a,b in T:
        # not cond and in T
        if c=='<': N.append((max(a,y),b))
        elif c=='>': N.append((a,min(b,y)))
        # cond and g(acc) in [a,b]
        if add: p,q=a-x,b-x
        else: p,q=x-b,x-a
        N.append((max(p,clo),min(q,chi)))
    T=merge([(p,q) for p,q in N if p<=q])
print(sum(b-a+1 for a,b in T))
sys.exit()
S=[(-B,B,1,0)]  # x in [lo,hi], acc=s*x+b
for add,x,c,y in P:
    N=[]
    for lo,hi,s,b in S:
        if c is None: parts=[(lo,hi,True)]
        else:
            if c=='<': t=y-b-1  # s*x <= t
            else: t=y-b+1  # s*x >= t
            if s==1:
                cut=('le',t) if c=='<' else ('ge',t)
            else:
                cut=('ge',-t) if c=='<' else ('le',-t)
            k,v=cut
            if k=='le':
                parts=[(lo,min(hi,v),True),(max(lo,v+1),hi,False)]
            else:
                parts=[(max(lo,v),hi,True),(lo,min(hi,v-1),False)]
        for a,bb,ok in parts:
            if a>bb: continue
            if not ok: N.append((a,bb,s,b))
            elif add: N.append((a,bb,s,b+x))
            else: N.append((a,bb,-s,x-b))
    S=N
cnt=0
for lo,hi,s,b in S:
    v=(2026-b)*s
    if lo<=v<=hi: cnt+=1
print(cnt)
print(len(S),file=sys.stderr)
