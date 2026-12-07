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
while ch:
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
import numpy as np
names=sorted(set(pos)|{r[1] for r in rules}|{r[2] for r in rules}|{r[3] for r in rules if r[0]=='b'})
ix={n:i for i,n in enumerate(names)}
for c in range(2):
    A=[];b=[]
    for l in L:
        m=re.match(r'(\w+) is at (-?\d+),(-?\d+)$',l)
        row=np.zeros(len(names))
        if m: row[ix[m[1]]]=1;A.append(row);b.append(int(m[2+c]));continue
        m=re.match(r'(\w+) is ([+-]\d+),([+-]\d+) from (\w+)$',l)
        if m: row[ix[m[1]]]+=1;row[ix[m[4]]]-=1;A.append(row);b.append(int(m[2+c]));continue
        m=re.match(r'(\w+) is between (\w+) and (\w+)$',l)
        row[ix[m[1]]]+=2;row[ix[m[2]]]-=1;row[ix[m[3]]]-=1;A.append(row);b.append(0)
    A=np.array(A);b=np.array(b,float)
    sol,res,rk,sv=np.linalg.lstsq(A,b,rcond=None)
    U,S,Vt=np.linalg.svd(A)
    null=Vt[(S>1e-9).sum():]
    print('coord',c,'rank',rk,len(names),'res',res,'X',sol[ix['X']],'nullX',np.abs(null[:,ix['X']]).max() if len(null) else 0)
xs=[p[0] for p in pos.values()];ys=[p[1] for p in pos.values()]
x0,x1,y0,y1=min(xs),max(xs),min(ys),max(ys);print(x0,x1,y0,y1)
W,H=100,50
g=[[' ']*(W+1) for _ in range(H+1)]
for p in pos.values(): g[int((p[1]-y0)*H/(y1-y0))][int((p[0]-x0)*W/(x1-x0))]='#'
print('\n'.join(''.join(r) for r in g))
s=pos.get('X');print(s and f"{s[0]},{s[1]}", len(pos), len(set(r[1] for r in rules)|set(pos)))
