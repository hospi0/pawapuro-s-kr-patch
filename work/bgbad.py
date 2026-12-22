# 합침 차이가 큰 묶음: 의도한 그림(왼쪽) ↔ 실제 되읽은 그림(오른쪽), 다른 곳 둘레만
import sys;sys.path[:0]=['tools','work']
import build_bgd as B,gfxbgd as G,struct,numpy as np
from PIL import Image,ImageDraw
F=sys.argv[1:]; T=[]
for f in F:
    b,ims,w=B.one(f)[1:]; d,R=G.load(f)
    if b: open(f'work/build/{f}.BGD','wb').write(b)
    print(f,[x for x in w if '합침' in map(str,x) or '되읽기 다름 화소' in x])
    P=[(v*37%200+40,v*91%200+40,v*53%200+40) for v in range(256)]
    try: P=G.pals(f)[0]
    except Exception: pass
    for nm,I,O in ims:
        s=R[int(nm.split('#')[1])]; s.map=[struct.unpack_from('>H',b,s.m+c*2)[0] for c in range(256)]; r=np.array(G.canvas(b,s)); o=np.array(O); ys,xs=np.where(r!=o)
        if len(ys)>14:
            y0,y1,x0,x1=max(0,ys.min()-10),min(256,ys.max()+10),max(0,xs.min()-20),min(256,xs.max()+20)
            for a in (o,r):
                t=Image.new('RGB',(256,256)); t.putdata([P[v] for l in a for v in l]); T.append((nm,t.crop((x0,y0,x1,y1))))
im=Image.new('RGB',(1540,1700),(128,0,0)); y=0; dr=ImageDraw.Draw(im); X=0; h=0
for i in range(0,len(T),2):
    n,a=T[i]; b=T[i+1][1]; w=2*a.width*2+20
    if X+w>1540: X=0; y+=h+16; h=0
    dr.text((X,y),n,fill=(255,255,0)); im.paste(a.resize((a.width*2,a.height*2),0),(X,y+12)); im.paste(b.resize((b.width*2,b.height*2),0),(X+a.width*2+6,y+12)); X+=w; h=max(h,a.height*2)
im.crop((0,0,1540,min(1700,y+h+20))).save('work/o1.png')
