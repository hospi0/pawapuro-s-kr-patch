# 판 색 검사 2: 칠한 색이 그 줄 원본(좌우 24점)에 없던 색이고, 원본에서는 «다른 줄의 바탕색»이던 색 → 바탕 줄이 어긋났거나 판을 잘못 칠한 자리
import sys; sys.path[:0]=['work']
from plate import *
def check2(n):
    try: I,O=fixed(n)
    except Exception as e: return n,repr(e)[:80]
    from collections import Counter
    ink=Counter()
    G=set()                                  # 원본에서 가로로 8점 넘게 이어지는 색 = 바탕색
    for r in I:
        for a,b,c in runs(r):
            if b-a>=8: G.add(c)
    H={}
    for y in range(len(I)):
        for a,b,c in runs(O[y]):
            if c in G and c!=0 and b-a>=2 and O[y][a:b]!=I[y][a:b] and c not in I[y][max(0,a-24):b+24]: H.setdefault((a//32,y//16),[]).append((a,y,b-a,c))
    return n,[(min(v[0] for v in V),min(v[1] for v in V),sum(v[2] for v in V),sorted({'%02x'%v[3] for v in V})) for V in H.values() if sum(v[2] for v in V)>=12]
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
        for n,r in P.imap(check2,L):
            if r: print(n,r)
