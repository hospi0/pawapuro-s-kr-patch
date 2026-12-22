import sys,glob,os;sys.path[:0]=['tools','work']
import opd
from collections import defaultdict
for f in ['DAT_SEL0.OPD','SCS_MAIN.OPD','SCS_SEL0.OPD','SCS_TSU0.OPD','SS_ARG0.OPD','SS_ARG1.OPD','SS_MENU2.OPD','SS_LEG1.OPD','SS_CMP1.OPD','SS_OPEN2.OPD','SS_GAME1.OPD']:
    r=opd.load('work/jp/'+f)
    if not r: print(f,'없음'); continue
    d,R=r; b=opd.head(d)[3]; size=len(d)-b
    U=set((q[6],q[7]) for q in R); cov=bytearray(len(d))
    for o,s in U:
        for k in range(o,o+s): cov[k]=1
    un=sum(1 for k in range(b,len(d)) if not cov[k])
    H=defaultdict(set)
    for o,s in U: H[d[o:o+s]].add(o)
    dup=sum(len(k)*(len(v)-1) for k,v in H.items())
    print(f,'그림',hex(size),'기록',len(R),'안쓰는 바이트',un,'같은 조각 겹침',dup,'고유 조각',len(U))
