import sys,struct;sys.path[:0]=['tools','work']
from PIL import Image,ImageDraw
import opdlib as L,opd
k=open('work/build/T_KAN.BIN','rb').read(); d=open('work/build/0.BIN','rb').read()
def half(n): return [[((k[n*32+y*2]|k[n*32+y*2+1]<<8)>>(14-2*x))&3 for x in range(8)] for y in range(16)]
im=Image.new('RGB',(12*56,26*18),(60,90,170))
def cell(X,Y,n):
    for y,r in enumerate(half(n)):
        for x,v in enumerate(r):
            if v: im.putpixel((X+x,Y+y),(255,255,255) if v==1 else (0,0,0))
for i in range(312):
    t,r=(i//10,i%10) if i<120 else ((i-120)//16,10+(i-120)%16)
    for j,n in enumerate(struct.unpack_from('>6H',d,0x45350+36*i)): 
        if n!=0x4ff: cell(t*56+4+8*j,r*18+1,n)
im.resize((im.width*2,im.height*2),0).save('work/o1.png')
f='SCS_MAIN.OPD'; D,rr=opd.load('work/build/'+f); G={g[0][0]:g for g in opd.groups(rr)}
def g(j): return next(i for ff,i,_ in L.K[j] if ff==f)
im=Image.new('RGB',(780,620),(90,120,90)); x=y=0; h=0
for j in range(470,524):
    C,A=L.canvas(D,G[g(j)]); t=L.image(D,C,A)
    if x+t.width>780: x=0;y+=h+3;h=0
    im.paste(t,(x,y)); x+=t.width+6; h=max(h,t.height)
im.resize((1560,1240),0).save('work/o2.png')
D,rr=opd.load('work/build/SS_LEG5.OPD'); R={r[0]:r for r in rr}; im=Image.new('RGB',(330,70),(60,60,120))
for n in range(0xa6):
    r=R[0xd00+n]
    for p in range(64):
        v=(D[r[6]+p//2]>>(0 if p&1 else 4))&15
        if v: im.putpixel((n%32*10+p%8+4,n//32*10+p//8+4),(255,255,255) if v==1 else (0,0,0))
im.resize((1320,280),0).save('work/o3.png')
