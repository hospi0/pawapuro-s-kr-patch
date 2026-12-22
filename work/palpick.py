import sys,json,struct,os;sys.path[:0]=['tools']
import opd,bgset as B
from PIL import Image,ImageDraw
from concurrent.futures import ProcessPoolExecutor
R=json.load(open('work/bgset.json')); rgb=lambda c:tuple(((c>>s)&31)*255//31 for s in(0,5,10))
PP={}
for f in sorted(os.listdir('work/jp')):
    if f.endswith('.OPD') and f!='CP_GAME1.OPD':
        d=open('work/jp/'+f,'rb').read(); n,e,p,b=opd.head(d)
        for k in range(p): PP.setdefault(d[e+4+k*512:e+4+k*512+512],(f,k))
import bgd_sheet2 as G
ALL=[(v,[rgb(c) for c in struct.unpack('>256H',b)]) for b,v in PP.items()]
for s in range(1,44):
    try: q=G.pal(s)
    except Exception: continue
    for bk in range(8):
        P=[tuple(c) for c in q[bk*256:bk*256+256]]
        if len(P)==256 and len(set(P))>20: ALL.append((('화면%d'%s,bk),P))
def canv(r):
    import bgd_sheet as S
    d=open('work/jp/'+r['file'],'rb').read(); f,k,n,m,b,sz=None,0,0,0,0,0
    for h,i in G.info.items():
        if i[0]==r['file'] and i[1]==r['k']: m,b,sz=i[3],i[4],i[5]
    return B.canvas(d,m,b,sz)
def job(i):
    r=R[i]; I=canv(r); from collections import Counter
    C=Counter(); 
    for y in range(256):
        for x in range(255):
            a,b=I[y][x],I[y][x+1]
            if a and b and a!=b: C[min(a,b),max(a,b)]+=1
            if y<255:
                b=I[y+1][x]
                if a and b and a!=b: C[min(a,b),max(a,b)]+=1
    U={v for p in C for v in p}; o=[];seen=set()
    for nm,P in ALL:
        t=tuple(P[v] for v in sorted(U))
        if t in seen: continue
        seen.add(t); div=len(set(t))/max(1,len(U))
        s=sum(n*sum(abs(p-q) for p,q in zip(P[a],P[b])) for (a,b),n in C.items())/max(1,sum(C.values()))
        o.append((s/div/div,nm,P))
    o.sort(key=lambda t:t[0]); own=[z for z in o if z[1][0]==r['file'].replace('.BGD','.OPD')][:2]
    ims=[]
    for s,nm,P in (own+[z for z in o if z not in own])[:6]:
        g=Image.new('RGB',(256,256)); g.putdata([P[v] if v else (120,120,120) for q in I for v in q]); ims.append((nm,g))
    return i,ims
if __name__=='__main__':
    L=[int(a) for a in sys.argv[2:]]
    with ProcessPoolExecutor(8) as ex: O=list(ex.map(job,L))
    im=Image.new('RGB',(6*258,len(L)*270)); d=ImageDraw.Draw(im)
    for j,(i,q) in enumerate(O):
        for a,(nm,g) in enumerate(q): im.paste(g,(a*258,j*270+12)); d.text((a*258,j*270),'[%d]%d %s %s'%(i,a,nm[0].replace('화면','S'),nm[1]),fill=(255,255,0))
    im.save('work/pp_%s.png'%sys.argv[1])
