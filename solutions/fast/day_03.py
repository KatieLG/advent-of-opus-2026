import sys
g=open(sys.argv[1] if len(sys.argv)>1 else 'inputs/day_03.txt').read().split()
H=len(g);W=len(g[0])
c=0
for r in range(H):
    for x in range(W):
        if g[r][x]!='#':continue
        for k in range(1,min(H-r,W-x)):
            if g[r+k][x]=='#' and g[r][x+k]=='#' and g[r+k][x+k]=='#':c+=1
print(c)
