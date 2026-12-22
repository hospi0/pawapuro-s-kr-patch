import sys;sys.path[:0]=['tools','work']
from fxlist import *
import fix11 as Z
from PIL import Image,ImageDraw
def fixed(n):
    f,k=n.split('#'); I,N=cv('work/jp/',f,int(k)),cv('work/build_base/',f,int(k)); O=[r[:] for r in N]
    for g in Z.FIX.get(n,[]): O=g(I,O)
    return I,O
def zoom(L,out,z=4,W=2000):
    R=[]
    for n,b in L:
        I,O=fixed(n); R.append((n,pic(I,tp(n),b,z),pic(O,tp(n),b,z)))
    # 가로로 원본|고친안 묶어 흘려 놓기
    x=y=h=0; P=[]
    for n,a,c in R:
        w=a.width+c.width+12
        if x+w>W: x=0;y+=h;h=0
        P.append((x,y,n,a,c)); x+=w+10; h=max(h,a.height+22)
    g=Image.new('RGB',(W,y+h),(40,40,40)); d=ImageDraw.Draw(g)
    for x,y,n,a,c in P: d.text((x,y+2),n,fill=(255,255,0)); g.paste(a,(x,y+16)); g.paste(c,(x+a.width+6,y+16))
    g.save(out); print(out,g.size)
