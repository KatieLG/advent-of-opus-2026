import sys,re
s=open(sys.argv[1] if len(sys.argv)>1 else 'inputs/day_05.txt').read()
btns=re.findall(r'\[([^\]]*)\]',s)
def press(v,b):
    if b=='oct': return int(oct(v)[2:])
    if b=='bksp': return v//10
    if b.startswith('*'): return v*int(b[1:])
    if b.startswith('/'): return v//int(b[1:])
    if '->' in b:
        a,c=b.split('->'); return int(str(v).replace(a,c))
    return int(b) if v==0 else int(str(v)+b)
seen={0};fr={0}
for _ in range(3):
    fr={press(v,b) for v in fr for b in btns}
    seen|=fr
print(sum(seen))
seen={0};st=[0]
while st:
    v=st.pop()
    for b in btns:
        w=press(v,b)
        if w>9999: continue
        if w not in seen: seen.add(w); st.append(w)
print(sum(seen))
