# 외톨이 점 검사: 원본과 달라진 점 덩어리(≤4점)인데 둘레가 전부 바탕(원본 그대로이거나 바탕색)인 것
import sys; sys.path[:0]=['work']
from plate import *
def spk(n):
    try: I,O=fixed(n)
    except Exception as e: return n,repr(e)[:80]
    H,W=len(I),len(I[0]); seen=set(); R=[]
    G=set()
    for r in I:
        for a,b,c in runs(r):
            if b-a>=8: G.add(c)
    for y in range(H):
        for x in range(W):
            if (x,y) in seen or O[y][x]==I[y][x]: continue
            c=O[y][x]; st=[(x,y)]; K={(x,y)}
            while st and len(K)<=5:
                p,q=st.pop()
                for i in(-1,0,1):
                    for j in(-1,0,1):
                        t=(p+i,q+j)
                        if 0<=t[0]<W and 0<=t[1]<H and t not in K and O[t[1]][t[0]]==c: K.add(t); st.append(t)
            seen|=K
            if len(K)>4: continue
            N={(p+i,q+j) for p,q in K for i in(-1,0,1) for j in(-1,0,1)}-K
            v=[O[q][p] for p,q in N if 0<=p<W and 0<=q<H]
            if len(set(v))<=2 and all(u in G for u in v) and not any(u in(1,2,0x11,0x12,0x51,0x52) for u in v): R.append((x,y,len(K),'%02x'%c))
    return n,R
if __name__=='__main__':
    from multiprocessing import Pool
    L=[]
    for p in sorted(glob.glob('work/jp/*.BGD')):
        f=os.path.basename(p)[:-4]
        if f=='SCS_GEND': continue
        for i in range(12):
            try: a=cv('work/jp/',f,i); b=cv('work/build/',f,i)
            except Exception: break
            if a!=b: L.append(f'{f}#{i}')
    with Pool(8) as P:
        for n,r in P.imap(spk,L):
            if r: print(n,len(r),r[:14])
