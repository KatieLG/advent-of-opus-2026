import sys,re
from math import isqrt
t=open(sys.argv[1] if len(sys.argv)>1 else 'inputs/day_08.txt').read()
seed=re.search(r'Seed: (\w+)',t).group(1)
st=int(re.search(r'start: (\d+)',t).group(1)); ln=int(re.search(r'length: (\d+)',t).group(1))
L0=len(seed)
def ch(p):
    while p>=L0:
        q=p-L0  # find N with N(N-1)/2 <= q < N(N+1)/2
        N=(isqrt(8*q+1)-1)//2+1
        while N*(N-1)//2>q: N-=1
        while N*(N+1)//2<=q: N+=1
        k=q-N*(N-1)//2
        p=N-1+(N-1-k)
    return seed[p]
print(''.join(ch(st-1+i) for i in range(ln)))
st+=100000000000000
print(''.join(ch(st-1+i) for i in range(ln)))
