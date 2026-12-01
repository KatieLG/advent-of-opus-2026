import sys
from collections import Counter
f=sys.argv[1] if len(sys.argv)>1 else 'inputs/day_01.txt'
c=Counter(int(x) for x in open(f).read().split())
m=c.most_common()
print(m[:5])
p=1
for k,_ in m[:3]: p*=k
print(p)
print(m[-6:])
p=1
for k,_ in m[-3:]: p*=k
print(p)
