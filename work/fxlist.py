import sys;sys.path[:0]=['tools','work']
from truepal import *
from prop4 import cv
from PIL import Image,ImageDraw,ImageFont
PX={'SS_JAP_1':0,'SS_SEHAI':0,'SS_PNT4':3}
def tp(n):
    f=n.split('#')[0]
    if OWN.get(n): return E[n]['pal']
    if f[:3]=='SCS': return SC
    Q=opal(f); return Q[PX.get(f,min(1,len(Q)-1))] if Q else E[n]['pal']
F_=ImageFont.truetype('C:/Windows/Fonts/malgun.ttf',15)
def pic(M,p,b,z): m=Image.new('RGB',(len(M[0]),len(M))); m.putdata([tuple(p[v]) if v else (0,0,0) for l in M for v in l]); c=m.crop(b); return c.resize((c.width*z,c.height*z),0)
def sheet(T,out,W=1560,HM=1560):
    """T=[(제목,[그림들])] 나란히"""
    pg=0; im=Image.new('RGB',(W,HM),(40,40,40)); D=ImageDraw.Draw(im); x=y=mh=0
    for t,L in T:
        side=sum(a.width+6 for a in L)<=W; w=sum(a.width+6 for a in L) if side else L[0].width; h=max(a.height for a in L) if side else sum(a.height+4 for a in L)
        if x+w>W: x=0;y+=mh+26;mh=0
        if y+h+22>HM: im.crop((0,0,W,y+mh)).save(f'{out}{pg}.png'); pg+=1; im.paste((40,40,40),(0,0,W,HM)); x=y=mh=0
        D.text((x+2,y),t,font=F_,fill=(255,255,0)); a_,b_=x,y+20
        for a in L:
            im.paste(a,(a_,b_)); 
            if side: a_+=a.width+6
            else: b_+=a.height+4
        x+=w+14; mh=max(mh,h)
    im.crop((0,0,W,y+mh+22)).save(f'{out}{pg}.png'); return pg+1
