import sys,os;sys.path[:0]=['tools','work']
import opd_match as M
from concurrent.futures import ProcessPoolExecutor
def targets():
    T=[];ix=M.index()
    for n in (25,26,27,28,29,30,31,38,40,41,43):
        for w,h,m,c,x,y,b in M.st(n)[1]:
            if (w,h,hash(b)) in ix or w*h<512 or w>=256 and h!=224: continue
            if any(t[4]==b for t in T): continue
            T.append((n,w,h,m,b))
    return T
T8=bytes([0])+bytes([1])*255
HI=bytes((1 if v>>4 else 0) for v in range(256)); LO=bytes((1 if v&15 else 0) for v in range(256))
def m4(b):
    o=bytearray(len(b)*2); o[0::2]=b.translate(HI); o[1::2]=b.translate(LO); return bytes(o)
def m1(b): 
    return b''.join(TAB[v] for v in b)
TAB=[bytes((v>>(7-i))&1 for i in range(8)) for v in range(256)]
def go(a):
    p,T=a; d=open(p,'rb').read(); R=[]
    for kind,mm in (('8bit',d.translate(T8)),('4bit',m4(d)),('1bit',m1(d) if len(d)<300000 else b'')):
        for t,(n,w,h,m,b) in enumerate(T):
            px=b.translate(T8) if m>=2 else m4(b)
            hit=False
            for cw in (w,16,8):
                if cw>w: continue
                for y in range(0,h-7,4):
                    for x in range(0,w-cw+1,cw):
                        nr=1 if cw>=48 else 8
                        k=b''.join(px[(y+r)*w+x:(y+r)*w+x+cw] for r in range(nr))
                        s=sum(k); tr=sum(k[i]!=k[i+1] for i in range(len(k)-1))
                        if tr<(14 if cw>=48 else 26): continue
                        i=mm.find(k)
                        if i>=0: R.append((t,kind,cw,(x,y),hex(i//(1 if kind=='8bit' else 2 if kind=='4bit' else 8)),os.path.basename(p)));hit=True;break
                    if hit: break
                if hit: break
    return R
if __name__=='__main__':
    T=targets()
    fs=['work/jp/'+f for f in os.listdir('work/jp') if os.path.isfile('work/jp/'+f) and not f.endswith(('.UBG','.LBG')) and not f.startswith('CP_') and not f.startswith('SS_OP2')]+['work/unlz/'+f for f in os.listdir('work/unlz') if f.startswith('SS_')]
    fs=[f for f in fs if os.path.getsize(f)<3_000_000]; fs.sort(key=os.path.getsize,reverse=True)
    A={}
    with ProcessPoolExecutor(8) as ex:
        for R in ex.map(go,[(f,T) for f in fs]):
            for t,*r in R: A.setdefault(t,[]).append(r)
    for t,(n,w,h,m,b) in enumerate(T): 
        v=sorted(A.get(t,[]),key=lambda r:-r[1]); print(n,(w,h,m),len(v),v[:4])
