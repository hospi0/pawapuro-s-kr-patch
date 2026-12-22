import sys,struct,os;sys.path[:0]=['tools','work']
import opd_match as M
from PIL import Image,ImageDraw
im=Image.new('RGB',(1800,1240),(30,30,60)); dr=ImageDraw.Draw(im); pos=[0,0,0]
def put(name,w,h,px):
    x,y,mh=pos
    if x+w>1800: x=0;y+=mh+2;mh=0
    dr.text((x,y),name,fill=(255,255,0)); g=Image.new('L',(w,h)); px=list(px)[:w*h]; px+=[0]*(w*h-len(px)); g.putdata(px); im.paste(g.convert('RGB'),(x,y+11)); pos[:]=[x+max(w,8*len(name)//1-10 if 0 else w)+4,y,max(mh,h+11)]
n4=lambda b:[v for c in b for v in((c>>4)*17,(c&15)*17)]
rd=lambda f,p='work/jp/':open(p+f,'rb').read()
for f in ('SS_GSET0.CBG','SS_GSET1.CBG','SS_GSET2.CBG','SS_AUTO.CBG'): put(f,256,224,n4(rd(f)[32:]))
d=rd('SS_AUTO0.PIX'); put('AUTO0.PIX',128,132,d[32:]); 
d=rd('SEL_PANE.TFR'); put('SEL_PANE',256,384,d[28:])
d=rd('ARG_PANE.TFR'); put('ARG_PANE',256,128,d[28:])
d=rd('DAT_PSWD.TFR'); put('PSWD.TFR(16)',16*8,64,[0]*0+sum([list(b''.join(d[28+(r*8+c)*256+y*16:28+(r*8+c)*256+y*16+16] for c in range(8))) for r in range(4) for y in range(16)],[]))
d=rd('SCS_HFNT.TFR'); 
def tiles(b,tw,th,cols):
    s=tw*th; n=len(b)//s; rows=(n+cols-1)//cols; o=[]
    for r in range(rows):
        for y in range(th):
            for c in range(cols):
                q=b[(r*cols+c)*s+y*tw:(r*cols+c)*s+y*tw+tw]; o+=list(q)+[0]*(tw-len(q))
    return tw*cols,th*rows,o
w,h,o=tiles([v for v in n4(d[28:])],8,16,32); put('HFNT 8x16 4b',w,h,o)
d=rd('SCS_CAP.TFR'); w,h,o=tiles(d[28:],32,32,8) if 0 else (64,480,list(d[28:])); put('CAP w64',w,h,o)
d=rd('SS_LHEAD.HED'); w,h,o=tiles(n4(d[16:]),16,16,20); put('LHEAD',w,h,o)
d=rd('SS_SEBAN.NMB'); w,h,o=tiles(n4(d[24:]),16,16,24); put('SEBAN',w,h,o)
d=rd('SS_ARRFG.ARF'); w,h,o=tiles(n4(d[72:]),16,16,16); put('ARRFG',w,h,o)
seen=set(); IX=M.index()
for n in (14,30,25,38,40,41,43,26):
    for W,H,m,c,X,Y,b in M.st(n)[1]:
        if (W,H,hash(b)) in IX: continue
        if W*H<512 or b in seen or W>256 or len(set(b))<3: continue
        seen.add(b); put('%d'%n,W,H,n4(b) if m<2 else [min(255,v) for v in b])
im.save('work/기타그림_0.png')
