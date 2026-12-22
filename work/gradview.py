import sys; sys.path[:0]=['work']
from gradrun import *
from PIL import Image,ImageDraw
def crop(n):
    I,O=fixed(n); N,d=GF.fix(I,O)
    x0=max(0,min(p[0] for p in d)-10); x1=min(256,max(p[0] for p in d)+12); y0=max(0,min(p[1] for p in d)-6); y1=min(len(I),max(p[1] for p in d)+8)
    b=(x0,y0,x1,min(y1,y0+110)); return n,[pic(v,tp(n),b,3) for v in(I,O,N)]
if __name__=='__main__':
    L=sys.argv[2:]; R=[crop(n) for n in L]; W=1900; x=y=h=0; P=[]
    for n,v in R:
        w=sum(a.width+4 for a in v)+14
        if x and x+w>W: x=0; y+=h; h=0
        P.append((x,y,n,v)); x+=w; h=max(h,v[0].height+20)
    g=Image.new('RGB',(max(W,max(sum(a.width+4 for a in v) for _,v in R)),y+h),(40,40,40)); d=ImageDraw.Draw(g)
    for x,y,n,v in P:
        d.text((x,y+2),n,fill=(255,255,0))
        for a in v: g.paste(a,(x,y+16)); x+=a.width+4
    g.save(sys.argv[1]); print(g.size)
