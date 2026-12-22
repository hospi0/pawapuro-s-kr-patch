"""BPD 159 원본·화면 글자의 8x8 창 모양을 칸(cell) 자료에서 검색"""
import sys,os;sys.path[:0]=['tools','work']
import numpy as np,lz,bpd,build_bpd as Q
T=bpd.load('work/jp/SS_BPD00.BPD'); w,h,p=Q.dec(T,159)[:3]; G=np.array(p,np.uint8).reshape(h,w)
B=(np.uint64(1)<<np.arange(64,dtype=np.uint64))
key=lambda C:((C==C[:,:1]).astype(np.uint64)*B).sum(1)
W={}
for y in range(h-7):
    for x in range(0,w-7):
        c=G[y:y+8,x:x+8].reshape(1,-1); s=(c==c[0,0]).sum()
        q=c[0].reshape(8,8)
        if 14<=s<=50 and len({r.tobytes() for r in q})>=6 and len({r.tobytes() for r in q.T})>=6: W[int(key(c)[0])]=(x,y)
K=np.array(sorted(W),np.uint64)
def nib(b): a=np.frombuffer(b,np.uint8); return np.stack([a>>4,a&15],1).reshape(-1)
def scan(nm,b):
    for bits,N,st in((4,nib(b),8),(8,np.frombuffer(b,np.uint8),8)):
        R=[]
        for o in range(0,64,st):
            M=N[o:]; M=M[:len(M)//64*64].reshape(-1,64)
            if len(M)==0: continue
            k=key(M); q=np.nonzero(np.isin(k,K))[0]; R+=[(int(i*64+o)//(2 if bits==4 else 1),W[int(k[i])]) for i in q]
        if len({r[1] for r in R})>=3: print('찾음',nm,bits,'비트',len(R),[(hex(a),v) for a,v in sorted(R)[:8]],flush=True)
for f in sorted(os.listdir('work/jp')):
    q='work/jp/'+f
    if os.path.isdir(q): continue
    b=open(q,'rb').read(); scan(f,b)
    if f.startswith('CP_'):
        try: scan(f+'(풀림)',lz.unpack(b)[0])
        except Exception as e: print(f,e)
print('끝',len(K))
