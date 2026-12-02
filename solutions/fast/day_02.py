import sys
s=open(sys.argv[1] if len(sys.argv)>1 else 'inputs/day_02.txt').read().strip()
C='roygbv';p=0;t=0
for c in s:
    d=(C.index(c)-p)%6 or 6;t+=d;p=C.index(c)
print(t)
