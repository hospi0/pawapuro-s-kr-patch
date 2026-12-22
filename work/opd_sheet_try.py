import sys;sys.path[:0]=['tools','work']
import opd,bgd_sheet2 as S
from PIL import Image
def asm(d,g,P,sx,sy):
    b=[(sx*r[4]-(r[2] if sx<0 else 0)*0,sy*r[5],r) for r in g]; x0=min(a for a,_,r in b);y0=min(c for _,c,r in b); W=max(a+r[2] for a,_,r in b)-x0;H=max(c+r[3] for _,c,r in b)-y0
    if W>330 or H>260: return None
    im=Image.new('RGB',(W,H),(120,120,120));px=im.load()
    for x,y,r in reversed(b):
        i,f,w,h,_,_,o,s=r
        for q in range(w*h):
            if f&0x200: v=(d[o+q//2]>>(0 if q&1 else 4))&15; v=v and v+(f&0x1ff)*0
            else: v=d[o+q]
            if v: px[x-x0+q%w,y-y0+q//w]=P[v] if not f&0x200 else (v*16,)*3
    return im
if __name__=='__main__':
    o=Image.new('RGB',(1500,900)); 
    for half,(sx,sy) in enumerate(((1,1),(-1,-1),(-1,1),(1,-1))):
        d,rec=opd.load('work/jp/SCS_SEL0.OPD'); P=S.pal(37); x=y=0; mh=0
        for g in [g for g in opd.groups(rec) if len(g)>1 and any(r[2]>=16 for r in g)][:60]:
            im=asm(d,g,P,sx,sy)
            if im is None: continue
            if x+im.width>740: x=0;y+=mh+2;mh=0
            if y+im.height>440: break
            o.paste(im,(half%2*750+x,half//2*450+y)); x+=im.width+3; mh=max(mh,im.height)
    o.save('work/opd_try.png')
