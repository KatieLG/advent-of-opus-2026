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
