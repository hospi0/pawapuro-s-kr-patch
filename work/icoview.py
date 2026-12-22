# 석세스 아이콘(524~558) 진짜 색 보기: python work/icoview.py 폴더... 출력
import sys,struct;sys.path[:0]=['tools','work'];sys.stdout.reconfigure(encoding='utf-8')
import opdlib as L
from PIL import Image,ImageDraw
def get(src,k):
    L.SRC=src; L.file.cache_clear(); f,i,n=L.K[k][0]; d,g=L.file(f); c,A=L.canvas(d,g[i]); return c,A,d,g[i]
def pals(d):
    n=struct.unpack_from('>I',d,0x10)[0]; q=0x14+12*n; m=struct.unpack_from('>I',d,q)[0]; out=[]
    for p in range(m):
        v=struct.unpack_from('<256H',d,q+4+512*p); out.append([((x&31)*255//31,(x>>5&31)*255//31,(x>>10&31)*255//31) for x in v])
    return out
def render(c,p,z=3):
    im=Image.new('RGB',(len(c[0]),len(c))); im.putdata([p[v] if v else (70,70,70) for r in c for v in r]); return im.resize((im.width*z,im.height*z),0)
if __name__=='__main__':
    c,A,d,g=get('work/jp/',534); P=pals(d); print(len(P),g[0],L.K[534],sorted({v for r in c for v in r}))
    im=Image.new('RGB',(110*min(len(P),16),150*((len(P)+15)//16)))
    for i,p in enumerate(P): im.paste(render(c,p),(i%16*110,i//16*150))
    im.save(sys.argv[1])
