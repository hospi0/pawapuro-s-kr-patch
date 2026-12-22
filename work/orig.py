import sys; sys.path[:0]=['tools','work']
import gfxbgd as G
from PIL import Image
# python work/orig.py out sc 이름@x0,y0,x1,y1 ...  위=원본 아래=우리
import build_bgd as B
out,sc=sys.argv[1],int(sys.argv[2]); ims=[]
for a in sys.argv[3:]:
    n,b=a.split('@'); b=tuple(map(int,b.split(','))); f,k=n.split('#'); d,R=G.load(f); s=R[int(k)]; I=G.canvas(d,s)
    fb,D,I2,w=B.one(f); O=next(o for nm,i,o in I2 if nm==n)
    P=B.PAL.get(n) or G.pals('SCS_SEL0')[0]
    if len(set(P))<20 : P=G.pals('SS_PNT1')[1]
    x=G.image(I,P,b,sc); y=G.image(O,P,b,sc); im=Image.new('RGB',(x.width,x.height*2+4)); im.paste(x,(0,0)); im.paste(y,(0,x.height+4)); ims.append(im)
W=0;H=0;X=0;Y=0;pos=[];rh=0
for im in ims:
    if X+im.width>1500: X=0;Y+=rh+8;rh=0
    pos.append((X,Y)); X+=im.width+8; rh=max(rh,im.height); W=max(W,X)
o=Image.new('RGB',(W,Y+rh),(255,0,255))
for im,p in zip(ims,pos): o.paste(im,p)
o.save(out)
