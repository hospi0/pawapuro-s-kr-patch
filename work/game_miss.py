import sys,os;sys.path[:0]=['tools','work']
import opd_match as M,opd_miss as X
from collections import defaultdict,Counter
from concurrent.futures import ProcessPoolExecutor
from PIL import Image,ImageDraw
SEL=[25,26,27,28,29,30,31,32,43,38,41]
if __name__=='__main__':
    ix=M.index(); W={}; own={}
    for n in SEL:
        for w,h,m,c,x,y,b in M.st(n)[1]:
            if (w,h,hash(b)) not in ix and len(set(b))>2 and h>1: W[hash(b)]=b; own.setdefault(hash(b),(w,h,m,[]))[3].append(n)
    fs=[f for f in os.listdir('work/jp') if os.path.isfile('work/jp/'+f)]; F=defaultdict(dict)
    with ProcessPoolExecutor(6,initializer=X.init,initargs=(W,)) as ex:
        for f,r in ex.map(X.scan,fs,chunksize=8):
            for h,a in r.items(): F[h][f]=a
    im=Image.new('RGB',(1500,900),(0,0,60)); d=ImageDraw.Draw(im); x=y=mh=0
    for h,(w,hh,m,ns) in sorted(own.items(),key=lambda t:t[1][1]):
        b=W[h]
        if w>256: continue
        q=Image.new('L',(w,hh)); q.putdata([((b[i//2]>>(0 if i&1 else 4))&15)*17 if m<2 else b[i] for i in range(w*hh)])
        if x+w+30>1500: x=0;y+=mh+4;mh=0
        im.paste(q,(x,y+10)); d.text((x,y),'%d%s'%(ns[0],'' if h in F else '?'),fill=(255,255,0) if h in F else (255,90,90)); x+=max(w,26)+3; mh=max(mh,hh+10)
    im.save('work/경기조각.png')
    print('전체',len(own),'파일에 있음',len(F)); print(Counter(tuple(sorted(v))[:3] for v in F.values()).most_common(14))
    print('없음 화면별',Counter(n for h,o in own.items() if h not in F for n in set(o[3])))
