import sys,os;sys.path[:0]=['tools','work']
import opd_match as M,opd
from collections import defaultdict,Counter
ix=M.index(); own={}
for n in range(1,44):
    for w,h,m,c,x,y,b in M.st(n)[1]:
        if (w,h,hash(b)) not in ix and len(set(b))>2 and h>1: own.setdefault(b,(w,h,m,set()))[3].add(n)
blobs={'L:'+f:open('work/unlz/'+f,'rb').read() for f in os.listdir('work/unlz')}
hit={}
import time;t=time.time()
for b,(w,h,m,ns) in own.items():
    hit[b]=[]
    for f,d in blobs.items():
        if d.find(b)>=0: hit[b].append(f)
        if len(hit[b])>=3 or time.time()-t>45: break
print('못 찾던 조각',len(own),'압축 푼 파일에 있음',sum(bool(v) for v in hit.values()),round(time.time()-t))
print(Counter(tuple(v) for v in hit.values() if v).most_common(12))
print('남음 크기별',Counter((own[b][0],own[b][1],own[b][2]) for b in own if not hit[b]).most_common(20))
