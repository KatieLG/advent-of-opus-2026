import sys,re
from fractions import Fraction as F
L=open(sys.argv[1] if len(sys.argv)>1 else 'inputs/day_07.txt').read().strip().split('\n')
pos={};rules=[]
for l in L:
    m=re.match(r'(\w+) is at (-?\d+),(-?\d+)$',l)
    if m: pos[m[1]]=(F(int(m[2])),F(int(m[3])));continue
    m=re.match(r'(\w+) is ([+-]\d+),([+-]\d+) from (\w+)$',l)
    if m: rules.append(('d',m[1],m[4],int(m[2]),int(m[3])));continue
    m=re.match(r'(\w+) is between (\w+) and (\w+)$',l)
    rules.append(('b',m[1],m[2],m[3]))
ch=True
while ch and 'SHOVEL' not in pos:
    ch=False
    for r in rules:
        if r[0]=='d':
            _,y,x,dx,dy=r
            if x in pos and y not in pos: pos[y]=(pos[x][0]+dx,pos[x][1]+dy);ch=True
            elif y in pos and x not in pos: pos[x]=(pos[y][0]-dx,pos[y][1]-dy);ch=True
        else:
            _,z,x,y=r
            k=[n in pos for n in (z,x,y)]
            if sum(k)==2:
                ch=True
                if not k[0]: pos[z]=((pos[x][0]+pos[y][0])/2,(pos[x][1]+pos[y][1])/2)
                elif not k[1]: pos[x]=(2*pos[z][0]-pos[y][0],2*pos[z][1]-pos[y][1])
                else: pos[y]=(2*pos[z][0]-pos[x][0],2*pos[z][1]-pos[x][1])
s=pos['SHOVEL'];print(f"{s[0]},{s[1]}")
