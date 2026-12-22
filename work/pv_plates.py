import sys;sys.path[:0]=['tools','work'];sys.stdout.reconfigure(encoding='utf-8')
import icoview as V,plates as P,opdlib as L
from PIL import Image,ImageDraw
from edge import ren
def go(ks,fn,z,col):
    I=[]
    for k in ks:
        a=V.get('work/jp/',k)[0]; b=V.get('work/build/',k)[0]
        try: n=P.new(k,a)
        except Exception as e: print(k,type(e).__name__,e); n=None
        I.append((k,[a,b,n]))
    cw=max(len(t[1][0][0]) for t in I)*z+8; ch=3*(16*z+3)+14; im=Image.new('RGB',(cw*col,ch*((len(I)+col-1)//col)),(60,60,60)); D=ImageDraw.Draw(im)
    for i,(k,T) in enumerate(I):
        x,y=i%col*cw,i//col*ch; D.text((x,y),str(k),fill=(255,255,0)); v=sorted({q for r in T[0] for q in r})
        for j,t in enumerate(T):
            if t: im.paste(ren(t,v,z),(x,y+12+j*(16*z+3)))
    im.save(fn); print(fn,im.size)
S=sys.argv[1]
go(P.POS,S+'/p1.png',4,12); go([k for k in P.TAG if k not in(419,420,421,422)],S+'/p2.png',3,10); go(list(P.SHD)+list(P.TEAM)+[2453,2466,2510],S+'/p3.png',3,8); go([419,420],S+'/p4.png',3,2)
