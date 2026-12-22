# 판 색 검사: 고친 안에서 한 색이 가로로 길게(≥6) 이어지는데, 원본 같은 줄 근처에는 그 색이 그렇게 이어진 적이 없는 자리(=판을 엉뚱한 색으로 칠함)
import sys,glob,os,json; sys.path[:0]=['work','tools']
from zz import *
import gfxbgd as GB
def runs(r):
    a=0
    for x in range(1,len(r)+1):
        if x==len(r) or r[x]!=r[a]: yield a,x,r[a]; a=x
def check(n):
    try: I,O=fixed(n)
    except Exception as e: return n,'실패 '+repr(e)[:80]
    H={}
    for y in range(len(I)):
        if I[y]==O[y]: continue
        J=[(a,b,c) for q in (y-1,y,y+1) if 0<=q<len(I) for a,b,c in runs(I[q]) if b-a>=4]
        for a,b,c in runs(O[y]):
            if b-a>=6 and O[y][a:b]!=I[y][a:b] and not any(c==k and p<b+16 and q>a-16 for p,q,k in J):
                k=(a//24,y//16,c); H.setdefault(k,[]).append((a,y,b-a))
    return n,[(min(v[0] for v in V),min(v[1] for v in V),max(v[2] for v in V),len(V),'%02x'%k[2]) for k,V in H.items() if len(V)>=3]
if __name__=='__main__':
    from multiprocessing import Pool
    L=[]
    for p in sorted(glob.glob('work/build/*.BGD')):
        f=os.path.basename(p)[:-4]
        if not os.path.exists('work/jp/'+f+'.BGD'): continue
        for i in range(12):
            try: a=cv('work/jp/',f,i); b=cv('work/build/',f,i)
            except Exception: break
            if a!=b: L.append(f'{f}#{i}')
    with Pool(8) as P:
        for n,r in P.imap(check,L):
            if r: print(n,r)
    print(len(L),'화면 검사')
