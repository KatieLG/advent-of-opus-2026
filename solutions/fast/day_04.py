import sys
L=open(sys.argv[1] if len(sys.argv)>1 else 'inputs/day_04.txt').read().split()
def f(s):
    for p in range(1,len(s)+1):
        ok=True
        for r in range(p):
            c=set(s[r::p])-{'?'}
            if len(c)>1: ok=False;break
        if ok: return p
print(sum(f(s) for s in L))
