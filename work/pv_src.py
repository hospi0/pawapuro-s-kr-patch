import sys,struct;sys.path[:0]=['tools','work']
import bgd_sheet as G,bgd_sheet2 as S,bpd,lz,opd_match as M
from PIL import Image
d,L,r,b,sz=G.sets('SS_MENU0.BGD'); n,m,bb=r[0]; P=S.pal(1)
bank=0
g=G.render(d,m,bb,sz,P,bank); g.save('work/pv_menu_src.png'); g.crop((16,30,256,220)).resize((960,760),0).save('work/pv_menu_src4.png')
D,n,T,B=bpd.load(); 
base=16+12*n; print(D[base:base+4].hex(),(B-base))
pals=[struct.unpack_from('>256H',D,base+4+k*512) for k in range((B-base-4)//512)]; print(len(pals))
def dec(k):
    a,w,h,o,z=T[k]; p=B+(o&0x7fffffff); return a,w,h,lz.unpack(D,p+4,p+struct.unpack_from('<I',D,p)[0])[0]
for k in (0,1,7,270,273,274): a,w,h,x=dec(k); print(k,hex(a),w,h,len(x),sorted(set(x)))
rgb=lambda c:tuple(((c>>s)&31)*255//31 for s in(0,5,10))
im=Image.new('RGB',(1200,900),(90,140,90)); y=0;x0=0
for k in (0,1,2,3,4,5,6,7,8,9,10,11,12,268,269,270,271,272,273,274):
    a,w,h,x=dec(k)
    v=list(x) if len(x)==w*h else [q for c in x for q in(c>>4,c&15)]
    g=Image.new('RGB',(w,h),(90,140,90)); q=g.load()
    for i,c in enumerate(v):
        if c: q[i%w,i//w]=rgb(pals[0][c]) 
    g=g.resize((w*2,h*2),0)
    if x0+g.width>1200: x0=0;y+=130 if h>30 else 54
    im.paste(g,(x0,y)); x0+=g.width+8
im.save('work/pv_bpd_src.png')
