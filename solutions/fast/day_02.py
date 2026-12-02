import sys
s=open(sys.argv[1] if len(sys.argv)>1 else 'inputs/day_02.txt').read().strip()
C='roygbv';p=0;t=0
for c in s:
    d=(C.index(c)-p)%6 or 6;t+=d;p=C.index(c)
print(t)
from collections import Counter
cnt=Counter(C.index(c) for c in s);p=0;t=0
for _ in range(len(s)):
    for d in range(6,0,-1):
        q=(p+d)%6
        if cnt[q]>0:
            cnt[q]-=1;t+=d;p=q;break
print(t)
