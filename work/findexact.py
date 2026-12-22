"""BPD 159 원본(実況担当) 8x8 조각 모양(색 무관, 같은 칸끼리 같은 값)으로 전 파일 검색 — 행 간격 8~512 전부"""
import sys,os;sys.path[:0]=['tools','work']
import numpy as np,lz,bpd,build_bpd as Q
T=bpd.load('work/jp/SS_BPD00.BPD'); w,h,p=Q.dec(T,159)[:3]; G=[p[y*w:y*w+w] for y in range(h)]
def nib(b): a=np.frombuffer(b,np.uint8); return np.stack([a>>4,a&15],1).reshape(-1)
def rows(x0,y0,bw,bh): return [G[y0+j][x0:x0+bw] for j in range(bh)]
def find(N,R,Ws):
    bw=len(R[0]); r0=R[0]; first={}; n=len(N)
    for i,v in enumerate(r0): first.setdefault(v,i)
    if len(first)<2: raise SystemExit('무늬 한 색')
    L=n-bw
    if L<=0: return []
    m=np.ones(L,bool)
    for i,v in enumerate(r0):
        if first[v]!=i: m&=N[i:i+L]==N[first[v]:first[v]+L]
    f=list(first.values())
    for a in range(1,len(f)): m&=N[f[a]:f[a]+L]!=N[f[0]:f[0]+L]
    c=np.nonzero(m)[0]; out=[]
    for W in Ws:
        q=c[c+W*(len(R)-1)+bw<n]
        for j in range(1,len(R)):
            for i,v in enumerate(R[j]):
                if v in first: q=q[N[q+W*j+i]==N[q+first[v]]]
                if not len(q): break
            if not len(q): break
        out+=[(int(x),W) for x in q[:3]]
    return out
R=rows(1,4,14,8)
for r in R: print(' '.join('%x'%v for v in r))
def scan(nm,b):
    for bits,N in((4,nib(b)),(8,np.frombuffer(b,np.uint8))):
        for x,W in find(N,R,range(16,513,8))[:3]: print('찾음',nm,bits,'비트',hex(x//(2 if bits==4 else 1)),'폭',W,flush=True)
a=np.array(p,np.uint8); print('자기 검사',find(a,R,[232]))
if __name__=='__main__':
    root=sys.argv[1]; lo,hi=(sys.argv[2:4]+['',''])[:2]
    for f in sorted(os.listdir(root)):
        q=root+'/'+f
        if os.path.isdir(q) or f.endswith('.json') or not(lo<=f<(hi or '~')): continue
        b=open(q,'rb').read(); scan(f,b)
        if f.startswith('CP_'):
            try: scan(f+'(풀림)',lz.unpack(b)[0])
            except Exception as e: print(f,'못 풂',e)
    print('끝')
