import sys,os,struct,json;sys.path[:0]=['tools','work']
import opd,vdp1_dump as V,dump_state as D,tkan_in_states as T
from concurrent.futures import ProcessPoolExecutor
def index():
    ix={}
    for f in sorted(os.listdir('work/jp')):
        if f.endswith('.OPD'):
            r=opd.load('work/jp/'+f)
            if r:
                d,rec=r
                for i,fl,w,h,x,y,o,s in rec:
                    b=d[o:o+s]
                    if any(b): ix.setdefault((w,h,hash(b)),{}).setdefault(f,i)
    return ix
def vram(d):
    i=d.find(b'\x04VRAM\0\0\x08\0'); return D.swap16(d[i+9:i+9+0x80000]) if i>=0 else None
def st(n):
    v=vram(T.load(n))
    if v is None: return n,None
    o=[]
    for c in V.walk(v):
        if c['comm'] in(0,1,2) and not c['end'] and not c['ctrl']&0x4000:
            w=((c['size']>>8)&63)*8;h=c['size']&255;m=(c['pmod']>>3)&7; s=w*h//2 if m<2 else w*h if m<5 else w*h*2
            b=v[c['srca']*8:c['srca']*8+s]
            if s and any(b): o.append((w,h,m,c['colr'],c['x'],c['y'],b))
    return n,o
if __name__=='__main__':
    ix=index(); print('조각 종류',len(ix)); from collections import Counter
    with ProcessPoolExecutor(5) as ex: R=list(ex.map(st,range(1,44)))
    for n,o in R:
        if o is None: print(n,'그림 메모리 못 찾음'); continue
        hit=[ix.get((w,h,hash(b))) for w,h,m,c,x,y,b in o]; k=Counter(f for z in hit if z for f in z); miss=Counter((o[i][0],o[i][1],o[i][2]) for i,z in enumerate(hit) if not z)
        print(n,'스프라이트',len(o),'찾음',sum(z is not None for z in hit),k.most_common(2),'못찾음',miss.most_common(4))
