"""화면 글자 모양(# 흰, o 테두리, . 무시)을 전 파일(원본·압축 푼 것·조각 캔버스)에서 찾기"""
import sys,os,struct;sys.path[:0]=['tools','work']
import numpy as np,lz
P={'東':["o#######o","o#oo#oo#o","o#######o","o#oo#oo#o","o#######o"],
   '担':["#oo######o"[0:10],"#oo#oooo#o","#oo######o","#oo#oooo#o"],
   }
def hit(N,pat,strides):
    out=[]; w=len(pat[0]); n=len(N)
    f=pat[0]; h=[i for i,c in enumerate(f) if c=='#']; o=[i for i,c in enumerate(f) if c=='o']
    if n<w*4: return out
    A=N[:n-w]; m=np.ones(len(A),bool); H=N[h[0]:h[0]+len(A)]; O=N[o[0]:o[0]+len(A)]; m&=H!=O
    for i in h[1:]: m&=N[i:i+len(A)]==H
    for i in o[1:]: m&=N[i:i+len(A)]==O
    c=np.nonzero(m)[0]
    if len(c)==0: return out
    for W in strides:
        q=c[c+W*(len(pat)-1)+w<n]; 
        for r in range(1,len(pat)):
            for i,ch in enumerate(pat[r]):
                if len(q)==0: break
                q=q[N[q+W*r+i]==N[q+(h[0] if ch=='#' else o[0])]]
        out+=[(int(x),W) for x in q[:4]]
    return out
def nib(b): a=np.frombuffer(b,np.uint8); return np.stack([a>>4,a&15],1).reshape(-1)
S=[8,16,24,32,40,48,56,64,72,80,88,96,112,120,128,144,160,176,192,208,224,232,240,256,320,352,512]
def scan(name,b):
    for t,p in P.items():
        for bits,N in((4,nib(b)),(8,np.frombuffer(b,np.uint8))):
            for r in hit(N,p,S)[:6]: print(name,t,f'{bits}비트 자리',hex(r[0]//(2 if bits==4 else 1)),'폭',r[1],flush=True)
if __name__=='__main__':
    root=sys.argv[1]
    for f in sorted(os.listdir(root)):
        if f.endswith('.json') or os.path.isdir(root+'/'+f) or f[:3]<'SS_'[:3] and not f.startswith('P_') and f!='0.BIN': continue
        b=open(root+'/'+f,'rb').read(); scan(f,b)
        if f.startswith('CP_'):
            try: scan(f+'(풀림)',lz.unpack(b)[0])
            except Exception as e: print(f,'못 풂',e)
    import bpd
    if os.path.exists(root+'/SS_BPD00.BPD'):
        import build_bpd as Q
        T=bpd.load(root+'/SS_BPD00.BPD')
        for k in range(324):
            try: r=Q.dec(T,k)
            except Exception: continue
            if r is None: continue
            a=np.array(r[2],np.uint8)
            for t,p in P.items():
                h=hit(a,p,[r[0]])
                if h: print('BPD 항목',k,t,r[0],r[1])
