# 번호표에 빠진 OPD 글자 조각 → BPD 에서 같은 원본 그림을 찾아 한글 그림을 옮긴다
import sys,json;sys.path[:0]=['tools','work']
import opdlib as L,bpd
from bpsheet import dec
U=json.load(open('work/opd_unnumbered.json')); A=bpd.load(); B=bpd.load('work/build_base/SS_BPD00.BPD')
def gr(S,k):
    r=dec(S,k)
    if r is None: return None
    w,h,v=r; return [list(v[y*w:y*w+w]) for y in range(h)]
BP={k:gr(A,k) for k in range(A[1])}
def iso(p,q):
    if len(p)!=len(q) or len(p[0])!=len(q[0]): return None
    m={};r={}
    for a,b in zip(p,q):
        for x,y in zip(a,b):
            if m.setdefault(x,y)!=y or r.setdefault(y,x)!=x: return None
    return m if len(m)>1 else None
IDX=[*range(334,340),*range(391,397),*range(454,474),530,*range(531,564)]
def piece(i):
    f,g0=U[i][0][:2]; d,G=L.file(f); C,Ad=L.canvas(d,G[g0]); return d,C,Ad
def kr(i):
    d,C,Ad=piece(i)
    for k,b in BP.items():
        if b is None: continue
        m=iso(b,C)
        if m: 
            N=gr(B,k); 
            miss={v for r in N for v in r}-set(m)
            return k,[[m.get(v,v) for v in r] for r in N],miss
    return None,None,None
import gfxlib as X
from prop8 import bm,N8
AN=['.#..#.','#.#.#.','#.#.##','#.#.#.','.#..#.','....#.','.#....','.#....','.#####']
MI={'중':['#####','..#..','.#.#.','#####','.###.','.#.#.','.###.'],'우':['.###.','.#.#.','.###.','#####','..#..','..#..'],'좌':['###..#.','.#...#.','#.#..##','.#...#.','###..#.','.....#.']}
def lay(O,Q,ol=2,fc=1):
    H,W=len(O),len(O[0])
    for a,b in N8(Q):
        if 0<=a<W and 0<=b<H: O[b][a]=ol
    for a,b in Q: O[b][a]=fc
    return O
def hand(i):
    d,C,Ad=piece(i); H,W=len(C),len(C[0])
    if 334<=i<=339:
        w,h,m=X.small('123유외포'[i-334],7); return lay([[0]*W for _ in range(H)],{(x+(14-w)//2+(i<337),y+(8-h+1)//2) for x,y in m})
    if i==392: return lay([[0]*W for _ in range(H)],{(x+1,y+3) for y,r in enumerate(AN) for x,c in enumerate(r) if c=='#'})
    if i in(393,396):
        Q=set(bm('홈' if i==393 else '점',0,3)); a=min(x for x,_ in Q); w=max(x for x,_ in Q)-a+1; return lay([[0]*W for _ in range(H)],{(x-a+(8-w)//2,y) for x,y in Q})
    if i==530: w,h,m=X.small('점',11); return lay([[0]*W for _ in range(H)],{(x+3,y+3) for x,y in m})
    if i==563:
        O=[r[:] for r in kr(561)[1]]
        for y in range(1,15):
            for x in range(1,14): 
                if y>=2 and y<14: O[y][x]=3
        w,h,m=X.small('원',9); return lay(O,{(x+(15-w)//2,y+(16-h)//2) for x,y in m})
    if 346<=i<=351 or 407<=i<=412 or 483<=i<=494:
        O=[r[:] for r in C]
        for by in range(0,H,8):
            for bx in range(0,W,8):
                B=[C[by+y][bx:bx+8] for y in range(8)]; n={(x,y) for y in range(8) for x in range(8) if B[y][x]==0x41}
                if len(n)<8: continue
                c='중' if (4,1) in n else '우' if (6,5) in n else '좌'; R=MI[c]
                for y in range(8):
                    for x in range(8):
                        if B[y][x]==0x41: O[by+y][bx+x]=0x40
                ox=(8-len(R[0])+1)//2
                for y,r in enumerate(R):
                    for x,q in enumerate(r):
                        if q=='#': O[by+1+y][bx+ox+x]=0x41
        return O
HAND=[*range(334,340),392,393,396,530,563,*range(346,352),*range(407,413),*range(483,495)]
def new(i): return hand(i) if i in HAND else kr(i)[1]
ALL=sorted(set(HAND)|set(IDX)-{391,394,395})
if __name__=='__main__':
    from PIL import Image
    im=Image.new('RGB',(12*110,(len(ALL)+11)//12*56),(50,50,50))
    for n,i in enumerate(ALL):
        d,C,Ad=piece(i); O=new(i); x,y=n%12*110,n//12*56; assert (len(O),len(O[0]))==(len(C),len(C[0]))
        P=None if i<340 or i>390 else None
        im.paste(L.image(d,C,Ad,3),(x,y)); im.paste(L.image(d,O,Ad,3),(x+52,y))
    im.save('work/so.png')
