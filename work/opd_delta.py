import sys,struct,os;sys.path[:0]=['tools','work']
import opd_match as M
from collections import Counter,defaultdict
from concurrent.futures import ProcessPoolExecutor
def go(a):
    f,sp=a; d=open('work/jp/'+f,'rb').read()
    if d[:4]!=b'\x10\0\0\0': return f,None
    n=struct.unpack_from('>I',d,16)[0]; b0=0x14+12*n+8; off=defaultdict(set)
    for k in range(n):
        fl,w,h,y,x,o=struct.unpack_from('>HBBhhI',d,20+k*12)
        if fl&0x2000: off[w,h].add(o)
    c=Counter(); tot=0; ex=defaultdict(list)
    for w,h,b in sp:
        i=d.find(b)
        if i<0: continue
        tot+=1
        for o in off[w,h]:
            dl=i-b0-o
            if abs(dl)<0x8000: c[dl]+=1; ex[dl].append(o)
    return f,n,tot,[(hex(k) if k>=0 else '-'+hex(-k),v,hex(min(ex[k])),hex(max(ex[k]))) for k,v in c.most_common(4)]
if __name__=='__main__':
    sp=set()
    for n in range(1,44):
        for w,h,m,c,x,y,b in M.st(n)[1]:
            if len(set(b))>6 and w*h>=256: sp.add((w,h,b))
    print('조각',len(sp)); fs=[f for f in sorted(os.listdir('work/jp')) if f.endswith('.OPD')]
    with ProcessPoolExecutor(6) as ex:
        for r in ex.map(go,[(f,sp) for f in fs]): print(*r)
