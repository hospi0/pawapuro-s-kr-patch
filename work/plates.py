# 색 띠(또는 한 색) + 네 변 테두리로 된 작은 판: 빈 판 복원. plate(C) → (빈 판, 글자 아닌 점 맞는 비율) 또는 None
import sys;sys.path[:0]=['tools','work']
from collections import Counter
def plate(C):
    H,W=len(C),len(C[0])
    if H!=16 or W<16: return None
    E=lambda v:Counter(v).most_common(1)[0]
    tv,tn=E(C[0][1:W-1]); bv,bn=E(C[15][1:W-1]); lv,ln=E([C[y][0] for y in range(1,15)]); rv,rn=E([C[y][W-1] for y in range(1,15)])
    if tn<W-3 or bn<W-3 or ln<12 or rn<12 or 0 in(tv,bv,lv,rv): return None
    best=None; I=[(y,x) for y in range(1,15) for x in range(1,W-1)]
    for a in {C[1][1],C[1][W-2],C[2][1]}:
        for nm,f in(('띠',lambda y:a+(y-1)//2),('한 색',lambda y:a)):
            n=sum(C[y][x]==f(y) for y,x in I); side=sum(C[y][x]==f(y) for y in range(1,15) for x in(1,W-2))
            if best is None or n>best[0]: best=(n,nm,a,[f(y) for y in range(1,15)],side)
    n,nm,a,R,side=best
    if side<12 or n<(W-2)*14*.2: return None
    O=[[lv]+[tv if y==0 else bv if y==15 else R[y-1]]*(W-2)+[rv] for y in range(16)]
    O[0]=C[0][:1]+[tv]*(W-2)+C[0][-1:]; O[15]=C[15][:1]+[bv]*(W-2)+C[15][-1:]
    rest=Counter(C[y][x] for y,x in I if C[y][x]!=R[y-1]); return O,nm,a,rest
import gfxlib as X
N4=((1,0),(-1,0),(0,1),(0,-1)); N8=N4+((1,1),(1,-1),(-1,1),(-1,-1))
def fit(t,w,fonts=(11,9,7)):
    """폭 w 안에 드는 가장 큰 글자(띄어쓰기는 좁히기만 하고 안 뺀다)"""
    for f in fonts:
        for kw in([{}]+([{'sp':4},{'sp':3}] if ' ' in t else [{'gap':-1}] if len(t)>2 else [])):
            a,h,m=X.small(t,f,**kw)
            if a<=w: return a,h,m,f
    raise AssertionError((t,w))
def text(O,t,box,T,Oc,nb,S=None,lim=None,fonts=(11,9,7)):
    """box = 글자가 들어갈 안쪽(테두리 포함) x0,y0,x1,y1. lim = 테두리·그림자가 넘지 못할 곳"""
    x0,y0,x1,y1=box; lx0,ly0,lx1,ly1=lim or box; w,h,m,f=fit(t,x1-x0-2-(1 if S is not None else 0),fonts); dx=x0+(x1-x0-w)//2; dy=y0+(y1-y0-h)//2
    I={(x+dx,y+dy) for x,y in m}; L_={(x+a,y+b) for x,y in I for a,b in nb}|I; ok=lambda x,y:lx0<=x<lx1 and ly0<=y<ly1
    assert all(ok(x,y) for x,y in I),(t,box,w,h)
    if S is not None:
        for x,y in L_:
            for a,b in((1,0),(1,1)):
                if ok(x+a,y+b): O[y+b][x+a]=S
    for x,y in L_:
        if ok(x,y): O[y][x]=Oc
    for x,y in I: O[y][x]=T
    return f
def ramp2(C):
    """대각선으로 한 단계 밝아지는 띠(1608 류): 줄마다 바뀌는 자리를 원본에서 찾음"""
    W=len(C[0]); O=[r[:] for r in C]; lv=C[1][0]; rv=C[1][W-1]
    for y in range(16):
        if y==0: O[y]=[C[0][0]]+[C[0][1]]*(W-2)+[C[0][W-1]]
        elif y==15: O[y]=[C[15][0]]+[C[15][1]]*(W-2)+[C[15][W-1]]
        else:
            a=C[1][1]+(y-1)//2; b=min(a+1,C[1][1]+6); s=max(range(1,W),key=lambda s:sum(C[y][x]==(a if x<s else b) for x in range(1,W-1))+s*.001); O[y]=[lv]+[a if x<s else b for x in range(1,W-1)]+[rv]
    return O
WORD=None
def new(k,C):
    import build_opd as B
    global WORD
    if WORD is None: WORD=B.parse()
    t=WORD[k][0][1] if WORD.get(k) else ''; H,W=len(C),len(C[0])
    if k in SHD:
        O=ramp2(C); cs=Counter(v for y in range(1,15) for v in C[y][1:W-1]); T=C[1][0] if k!=1612 else 97; T={1608:17,1609:17,1610:17,1611:17,1612:97,1613:17,1615:97}[k]; S=Counter(C[y][x] for y in range(2,14) for x in range(2,W-1) if C[y][x-1]==33 and C[y][x] not in(33,T,O[y][x])).most_common(1)[0][0]
        text(O,t,(1,1,W-1,15),T,33,N4,S); return O
    if k in TEAM: O=plate(C)[0]; text(O,t,(1,1,W-1,15),17,18,N8,28); return O
    if k in ARR:
        O=[r[:] for r in C]
        for y in range(1,15): O[y][1:27]=[31]*26
        text(O,'어레',(1,1,27,15),17,18,N8,28); return O
    r=plate(C); assert r,k; O,_,_,rest=r; T=next(v for v in(1,241,17) if v==C[1][0]); Oc=next(v for v,_ in rest.most_common() if v!=T)
    if k in range(181,188):
        O[7]=[C[7][0]]+[C[7][1]]*14+[C[7][15]]; text(O,t,(1,7,15,16),T,Oc,N4,lim=(1,7,15,15),fonts=(7,)); return O
    if k in(419,421):
        for t,b in(('복',(24,1,40,15)),('귀',(72,1,88,15))): text(O,t,b,T,Oc,N8)
        return O
    if k==319:      # 오른쪽 ◎ 표시는 원본 그대로
        for y in range(1,15): O[y][35:W-1]=C[y][35:W-1]
        text(O,t,(1,1,35,15),T,Oc,N8); return O
    q=W==32 and len(t)==3; text(O,t,(1-q,1,W-1+q,15),T,Oc,N4 if W in(16,32) else N8,lim=(1,1,W-1,15)); return O
SHD=(1608,1609,1610,1611,1612,1613,1615); TEAM=range(2439,2453); ARR=range(2453,2467)
POS=[*range(5,12),*range(181,188),*range(1282,1291),1302,1303]
TAG=[319,402,403,405,406,409,411,412,415,416,417,419,420,421,422,*range(2047,2054),*range(2075,2087),2509,2510]
KS=POS+TAG+list(SHD)+list(TEAM)+list(ARR)
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    import icoview as V,opdlib as L,build_opd as B; R=B.parse()
    for k in range(len(L.K)):
        if not L.K[k]: continue
        try: a=V.get('work/jp/',k)[0]; b=V.get('work/build/',k)[0]
        except Exception: continue
        if a==b: continue
        p=plate(a)
        if p: print(k,len(a[0]),p[1],p[2],'원본 글자색',p[3].most_common(4),'|',[t for _,t,_ in R.get(k,[])])
