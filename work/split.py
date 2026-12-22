import sys;sys.path[:0]=['work']
from budget import *
for n in sys.argv[1:]:
    f,k=n.split('#'); G.JP='work/jp/'; d,R=G.load(f); s=R[int(k)]; I,O,M=merged(n)
    by=defaultdict(lambda:defaultdict(list)); J=defaultdict(list)
    for c in range(256): by[s.map[c]&0xfff][G.cell(O,c)].append((c%16*16,c//16*16)); J[G.cell(O,c)].append(s.map[c]&0xfff)
    print('==',n,'갈라짐:',[list(v.values()) if sum(map(len,v.values()))<14 else [w for w in v.values() if len(w)<4] for v in by.values() if len(v)>1],'달라진 칸',[(c%16*16,c//16*16,sum(p!=q for p,q in zip(G.cell(M,c),G.cell(O,c)))) for c in range(256) if G.cell(M,c)!=G.cell(O,c)])
