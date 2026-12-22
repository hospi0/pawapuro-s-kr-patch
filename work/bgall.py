import sys,os,glob,hashlib;sys.path[:0]=['tools']
from PIL import Image,ImageDraw
import gfxbgd as G,numpy as np
from concurrent.futures import ProcessPoolExecutor
def one(q):
    f=os.path.basename(q)[:-4]; G.JP='work/jp/'; d0,R0=G.load(f); 
    try: P=G.pals(f)
    except Exception: P=None
    G.JP='work/build/'; d,R=G.load(f); out=[]
    for a,b in zip(R0,R):
        I=np.array(G.canvas(d0,a)); O=np.array(G.canvas(d,b))
        if (I!=O).any():
            g=[(v*37%200+40,v*91%200+40,v*53%200+40) for v in range(256)]; p=P[min(b.k,len(P)-1)] if P else g
            out.append((f'{f}#{b.k}',O.astype('uint8').tobytes(),p))
    return out
if __name__=='__main__':
    with ProcessPoolExecutor(10) as ex: A=[x for r in ex.map(one,sorted(glob.glob('work/build/*.BGD'))) for x in r]
    s=set(); B=[]
    for n,o,p in A:
        h=hashlib.md5(o).digest()
        if h not in s: s.add(h); B.append((n,o,p))
    print(len(A),len(B)); K=35
    for k in range(0,len(B),K):
        im=Image.new('RGB',(7*262,5*254)); dr=ImageDraw.Draw(im)
        for i,(n,o,p) in enumerate(B[k:k+K]):
            t=Image.frombytes('P',(256,256),o); t.putpalette([c for q in p for c in q]); im.paste(t.convert('RGB').crop((0,0,256,240)),(i%7*262,i//7*254+12)); dr.text((i%7*262,i//7*254),n,fill=(255,255,0))
        im.save('work/bg_%d.png'%(k//K))
