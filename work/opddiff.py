import sys,os,struct;sys.path[:0]=['tools','work']
import opdlib as L,opd,lz
from collections import defaultdict
per=defaultdict(list)
for j in range(len(L.K)):
    for f,i,n in L.K[j]: per[f].append((j,i))
def cv(d,g): 
    b=opd.head(d)[3]; u=lambda c,o:struct.unpack_from(c,d,o)[0]
    return L.canvas(d,[r[:4]+(u('>h',24+r[0]*12),u('>h',26+r[0]*12),b+u('>I',28+r[0]*12),r[7]) for r in g])[0]
ch=defaultdict(set)
for f,l in per.items():
    a=open('work/prev_all/'+f,'rb').read() if os.path.exists('work/prev_all/'+f) else None; b=open('work/build/'+f,'rb').read() if os.path.exists('work/build/'+f) else None
    if a==b: continue
    G=L.file(f)[1]
    for j,i in l:
        if cv(a,G[i])!=cv(b,G[i]): ch[j].add(f)
print({j:len(v) for j,v in sorted(ch.items())})
for f in sorted(os.listdir('work/build')):
    a,b=(open(p+f,'rb').read() for p in('work/prev_all/','work/build/'))
    if a!=b and not f.endswith('.OPD'): print('바뀜',f)
