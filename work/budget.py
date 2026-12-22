import sys,os,struct;sys.path[:0]=['tools','work']
import gfxbgd as G,fix11 as Z
from fxlist import *
import gfxbgd as G
from collections import defaultdict
def merged(n):
    # (원본, 의도한 그림, 실제로 찍힐 그림)
    f,k=n.split('#'); k=int(k); G.JP='work/jp/'; d,R=G.load(f); D=bytearray(d); s=R[k]; I=cv('work/jp/',f,k); O=cv('work/build_base/',f,k)
    for g in Z.FIX.get(n,[]): O=g(I,O)
    G.put(D,s,I,O,[]); q=G.Set(); q.__dict__.update(s.__dict__); q.map=[struct.unpack_from('>H',D,s.m+c*2)[0] for c in range(256)]; return I,O,G.canvas(D,q)
def run():
    by=defaultdict(list); bad=[]
    for n in Z.FIX: f,k=n.split('#'); by[f].append(int(k))
    allf=sorted({n.split('#')[0] for n in E})
    for f in allf:
        if not os.path.exists('work/build_base/'+f+'.BGD'): continue
        G.JP='work/jp/'; d,R=G.load(f); D=bytearray(d); warn=[]
        for s in R:
            n=f'{f}#{s.k}'
            try: I=cv('work/jp/',f,s.k); N=cv('work/build_base/',f,s.k)
            except Exception: continue
            O=[r[:] for r in N]
            if n in Z.FIX:
                for g in Z.FIX[n]: O=g(I,O)
            if O==I: continue
            w=[]; G.JP='work/jp/'; G.put(D,s,I,O,w); q=G.Set(); q.__dict__.update(s.__dict__); q.map=[struct.unpack_from('>H',D,s.m+c*2)[0] for c in range(256)]
            M=G.canvas(D,q); m=sum(a!=b for x,y in zip(M,O) for a,b in zip(x,y)); u=len({v&0xfff for v in s.map})
            # 원본 번역본 단계에서 이미 바꿔치기된 칸은 여기서 안 보임
            if m or w: bad.append((n,m,u,len({G.cell(O,c) for c in range(256)}),[(c%16*16,c//16*16,sum(p!=q for p,q in zip(G.cell(M,c),G.cell(O,c)))) for c in range(256) if G.cell(M,c)!=G.cell(O,c)]))
    return bad
if __name__=='__main__':
    for b in run(): print(b)
