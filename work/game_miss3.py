import sys,os,time;sys.path[:0]=['tools','work']
import opd_match as M
from collections import Counter
t=time.time(); ix=M.index(); own={}
for n in range(1,44):
    for w,h,m,c,x,y,b in M.st(n)[1]:
        if (w,h,hash(b)) not in ix and len(set(b))>2 and h>=8: own.setdefault(b,(w,h,m,set()))[3].add(n)
B={'L:'+f:open('work/unlz/'+f,'rb').read() for f in os.listdir('work/unlz')}
B.update({f:open('work/jp/'+f,'rb').read() for f in os.listdir('work/jp') if os.path.isfile('work/jp/'+f) and not f.endswith(('.UBG','.LBG')) and not ('L:'+f) in B})
print('검색 바이트',sum(map(len,B.values()))>>20,'MB')
def cut(b,rb,h,x,wb,y,hh): return b''.join(b[r*rb+x:r*rb+x+wb] for r in range(y,y+hh))
res=[]
for b,(w,h,m,ns) in sorted(own.items(),key=lambda q:-q[1][0]*q[1][1]):
    if (w,h) in((16,16),(8,8),(16,8),(8,16),(24,8)) and m==4: continue
    rb=w//2 if m<2 else w; got=None
    for wb in sorted({rb,4,8,16,12,24,32,20}):
        if wb>rb: continue
        for x in range(0,rb-wb+1,wb):
            # 정보량 많은 8행 구간
            ys=[y for y in range(0,h-7)]; y=max(ys,key=lambda y:len(set(cut(b,rb,h,x,wb,y,8)))+sum(v>0 for v in cut(b,rb,h,x,wb,y,8))/99)
            k=cut(b,rb,h,x,wb,y,8)
            if len(set(k))<5: continue
            fs=[f for f,d in B.items() if d.find(k)>=0]
            if fs: got=(wb*(2 if m<2 else 1),x,fs[:4],len(fs)); break
        if got or time.time()-t>50: break
    res.append(((w,h,m),sorted(ns)[:5],got))
for r in res[:75]: print(*r)
print(len(res),round(time.time()-t))
