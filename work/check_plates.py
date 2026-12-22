import sys,os;sys.path[:0]=['tools','work'];sys.stdout.reconfigure(encoding='utf-8')
import icoview as V,plates as P,plates2 as Q,opdlib as L,opd
from functools import lru_cache
@lru_cache(None)
def G(s,f):
    r=opd.load(s+f)
    if not r: return None,{}
    d,h=r; return d,{q[0][0]:q for q in opd.groups(h)}
B=sys.argv[1] if len(sys.argv)>1 else 'work/build/'
bad=n=0; T=set()
for k in P.KS+Q.KS:
    a=V.get('work/jp/',k)[0]; w=Q.new(k,a,V.get('work/build_base/',k)[0]) if k in Q.KS else P.new(k,a)
    for f,i,_ in L.K[k]:
        if 1663<=k<=1668: e,h=G('work/build_base/',f); w=Q.new(k,a,L.canvas(e,h[i])[0])
        d,g=G(B,f); n+=1; T.add((f,i)); c=L.canvas(d,g[i])[0]!=w; bad+=c
        if c: print('다름',k,f,i)
print('다시 그린 판',n,'빌드와 다름',bad)
# 나머지 모든 묶음: 직전 설치판과 다른 것
o={}
for f in sorted(os.listdir('work/prev_build')):
    if not f.upper().endswith('.OPD'): continue
    if not os.path.exists(B+f): continue
    d,g=G('work/prev_build/',f); e,h=G(B,f)
    for i in g:
        if (f,i) in T: continue
        if f and L.canvas(d,g[i])[0]!=L.canvas(e,h[i])[0]: o.setdefault(f,[]).append(i)
print('판 말고 달라진 묶음',{f:(len(v),v[:4]) for f,v in o.items()})
