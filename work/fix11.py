# 추가로 고칠 곳(하스피 «전부 ㄱ») — 원본에서 빈 판을 되살리고 글자를 새로 얹는다. FIX['파일#묶음']=(I,O)->O
import sys,json;sys.path[:0]=['tools','work']
from collections import Counter
import gfxlib as X
from prop8 import N8,ab
BOX={n:e['boxes'] for e in json.load(open('work/bgset.json')) for n in e['names']}
def rowbg(I,b,ban,sh=3):
    """줄마다 바탕색: 글자색(ban)과 그 오른쪽·아래 그림자 자리를 빼고 가장 많은 색"""
    x0,y0,x1,y1=b; ink={(x,y) for y in range(y0-sh,y1) for x in range(x0-sh,x1) if y>=0 and x>=0 and I[y][x] in ban}; R={}
    for y in range(y0,y1):
        for m in range(sh,-1,-1):
            c=Counter(I[y][x] for x in range(x0,x1) if I[y][x] not in ban and not any((x-i,y-j) in ink for i in range(m+1) for j in range(m+1)))
            if sum(c.values())>=2 or (m==0 and c): R[y]=c.most_common(1)[0][0]; break
    return lambda y:R[min(R,key=lambda q:(abs(q-y),q))]
def fill(O,b,bg):
    for y in range(b[1],b[3]):
        for x in range(b[0],b[2]): O[y][x]=bg(y) if callable(bg) else bg
def back(I,O,b):
    for y in range(b[1],b[3]): O[y][b[0]:b[2]]=I[y][b[0]:b[2]]
def T(t,f,x,y,w=None,al='c'):
    a,h,m=X.small(t,f); x0=x if w is None or al=='l' else x+w-a if al=='r' else x+(w-a)//2; return {(p+x0,q+y) for p,q in m}
def pack(t,f,W):                       # 글자마다 실제 폭으로 붙여 넣기(칸이 1~3점 모자랄 때)
    G=[X.small(c,f) for c in t]; s=sum(g[0] for g in G); n=len(t)-1; g=[1]*n; k=n-1
    H=max(g_[1] for g_ in G)
    while s+sum(g)>W and k>=0: g[k]=0; k-=1
    assert s+sum(g)<=W,(t,s,W); x=0; Q=set()
    for i,(w,h,m) in enumerate(G): Q|={(p+x,q+(H-h)//2) for p,q in m}; x+=w+(g[i] if i<n else 0)
    return x,Q
def big(t,W,H,x,y,gap=2,mr=1.0):
    w,h,Q,k=X.big(t,W,H,mr,gap); return {(p+x+(W-w)//2,q+y) for p,q in Q}
def put(O,Q,ol,fc,sh=(),clip=None):
    ok=lambda p:clip is None or (clip[0]<=p[0]<clip[2] and clip[1]<=p[1]<clip[3])
    R=N8(Q) if ol is not None else set(Q)
    for d,c in sh:
        for x,y in R:
            p=(x+d,y+d)
            if p not in R and ok(p): O[p[1]][p[0]]=c
    if ol is not None:
        for p in filter(ok,R): O[p[1]][p[0]]=ol
    for p in filter(ok,Q): O[p[1]][p[0]]=fc(p,Q) if callable(fc) else fc
def bev(hi,mid,lo):
    def f(p,Q):
        x,y=p
        return hi if (x-1,y) not in Q or (x,y-1) not in Q else lo if (x+1,y) not in Q or (x,y+1) not in Q else mid
    return f
FIX={}
def on(*n):
    def d(f):
        for a in n: FIX.setdefault(a,[]).append(f)
        return f
    return d
def cellp(O,cx,y,w=16,rows=16):
    for r in range(rows):
        for c in range(w):
            e=w-1; O[y+r][cx+c]=(17 if c==0 else 31 if c==e-1 else 28 if c==e else 29) if r==0 else (31 if c==0 else 30 if c==e else 28) if r==14 else (28 if c==0 else 30) if r==15 else (29 if c==0 else 28 if c==e-1 else 30 if c==e else 31)
def lab(O,t,cx,y,w=16,h=14):
    put(O,T(t,7,cx,y+4 if h==14 else y+1,w),19,17,clip=(cx,y,cx+w,y+h))
@on('SS_LEG3#0')
def leg3(I,O):
    b=(10,38,46,77); fill(O,b,lambda y:I[y][10] if y<41 else 0x81 if y<54 else 0x82 if y<58 else 0x83 if y<61 else 0x84 if y<65 else 0x85 if y<70 else 0x86)
    for y in range(38,77): O[y][46]=0x86;O[y][47]=0x87;O[y][48]=0;O[y][8]=0x61;O[y][9]=0x80
    for y in range(12,38): O[y][46:49]=I[y][46:49]; O[y][8:10]=I[y][8:10]
    s=((2,0x86),(1,0x87)); f=bev(0x64,0x65,0x63)
    put(O,big('팀',15,13,21,41),0x62,f,s,b); put(O,big('엔트리',34,13,11,58,2,1.2),0x62,f,s,b); return O
@on('SS_CMP3#0')
def cmp3(I,O):
    fill(O,(30,58,78,72),0x59); put(O,T('볼 배합',11,30,59,48),0x5a,0x51,((1,0x5b),))
    cellp(O,200,64); lab(O,'파워',200,64); cellp(O,216,64,32,8); back(I,O,(216,72,250,76)); lab(O,'커서',216,64,32,8); return O
for n,x,y in (('SS_CMP4#0',120,136),('SS_ARG3#0',120,96),('SS_MENU4#1',120,72),('SS_TIME1#0',120,128),('SS_TIME5#0',120,104),('SS_TM5_1#0',120,104)):
    def pi(I,O,x=x,y=y):
        for i,t in ((2,'스태'),(3,'제구')): cellp(O,x+16*i,y); lab(O,t,x+16*i,y)
        return O
    FIX.setdefault(n,[]).append(pi)
AB=[('DAT_DDEL#1',16,128),('DAT_PDSP#1',16,128),('DAT_TRKU#2',128,32),('DAT_TRKU#2',128,136),('SCS_TRKU#1',128,32),('SCS_TRKU#1',128,136),('SS_ARG4#0',128,16),('SS_ARG4#1',8,16),('SS_ARG4#1',136,16),('SS_CMP5#0',120,56),('SS_MENU4#2',136,8),('SS_MENU4#3',8,8),('SS_MENU4#3',136,8),('SS_TIME1#0',136,8),('SS_TIME2#0',136,8),('SS_TIME2#1',8,8),('SS_TIME2#1',136,8),('SS_TIME6#1',72,8)]
for n,x,y in AB: FIX.setdefault(n,[]).append(lambda I,O,x=x,y=y:(ab(O,x,y,'가'),O)[1])
def board(cells):
    def g(I,O):
        back(I,O,(174,12,240,32))
        for i,(c,x0,x1) in enumerate(zip(cells,(176,193,209,225),(189,206,222,238))):
            for y in range(17,32):
                for x in range(x0,x1): O[y][x]=0x75
            for k in(0,1): put(O,T(c[k],7,x0,17+8*k,x1-x0),None,1)
        return O
    return g
FIX['SCS_MINT#1']=[board(('구속','스태','제구','수비'))]; FIX['SCS_MINY#1']=[board(('파워','주력','어깨','수비'))]
FIX['SCS_MINT#2']=FIX['SCS_MINT#1'][:]; FIX['SCS_MINY#2']=FIX['SCS_MINY#1'][:]
def age(x,y):                         # 년째·세·등번호: x=구분선 칸(74), y=판 첫 줄
    def g(I,O):
        fill(O,(x-43,y,x,y+13),0x75); fill(O,(x+2,y,x+29,y+13),0x75)
        for r in range(y,y+13): O[r][x]=0x74; O[r][x+1]=0x76
        for t,a in (('년째',x-41),('세',x-11),('등번호',x+4)): put(O,T(t,10,a,y+1),0x72,1)
        return O
    return g
for n in('SCS_MINT#1','SCS_MINT#2','SCS_MINY#1','SCS_MINY#2'): FIX[n].append(age(135,33))
@on('SCS_SAVE#0','SCS_SEL0#0')
def save(I,O):
    for k,y in enumerate((96,144)):
        for r in range(y,y+33): 
            for x in range(33,48): O[r][x]=0x70 if r==y and x>33 else 0x71 if x==33 or (r==y+1) else 0x72
        rc={}
        for r in range(y,y+33):
            c=Counter(v for v in I[r][32:48] if v>=0x80 or v==1 or v==0xa); rc[r]=c.most_common(1)[0][0] if c else None
        def f(p,Q): return next(rc[q] for q in sorted(rc,key=lambda q:abs(q-p[1])) if rc[q])
        Q={(p+34,q+y+1) for p,q in X.glyph('자',12,10)}|{(p+34,q+y+12) for p,q in X.glyph('료',12,10)}|{(p+37,q+y+23) for p,q in X.glyph('12'[k],6,9)}
        put(O,Q,2,f,((1,0x71),),(33,y,48,y+33))
    # 처음부터: 벽돌 무늬를 글자 없는 같은 줄 벽돌에서 되살림(이음매 16점 간격)
    for y in range(190,210): O[y][16:240]=I[y][16:240]
    for x in range(72,174):
        for y in(192,200,208): O[y][x]=0xd1
        for y in range(193,200): O[y][x]=I[y][x-48 if x<120 else x+64 if x<168 else x+48]
        for y in range(201,208): O[y][x]=I[y-16][x]
        O[209][x]=I[209][x]
    age(103,113)(I,O); age(103,161)(I,O)
    rc={y:Counter(v for v in I[y] if 0xb8<=v<=0xbe).most_common(1) for y in range(190,210)}; rc={y:c[0][0] for y,c in rc.items() if c}
    put(O,big('처음부터',92,15,98,192,4,1.25),0x12,lambda p,Q:rc[min(rc,key=lambda q:abs(q-p[1]))],((1,0xd4),)); return O
def need(L):
    def g(I,O):
        for y,t in L:
            km=[O[q][203:218] for q in range(y,y+16)]; b=(145,y+1,240,y+15); bg=rowbg(I,b,{0x13,1,2},1); D=[x for x in range(146,240) if any(I[r][x]==2 for r in range(y+2,y+15))]; a,z=min(D),max(D)+1
            back(I,O,(144,y,241,y+16)); keep={(x,r) for r in range(y+1,y+15) for x in range(a,z) if I[r][x]==2 or (I[r][x]==1 and any(2 in I[r+j][x-1:x+2] for j in(-1,0,1)))}
            for r in(y,y+15):
                for x in range(145,240):
                    if I[r][x] in(0x13,1,2): O[r][x]=1 if r==y else 0x8f
            for r in range(y+1,y+15):
                for x in range(145,240):
                    if (x,r) not in keep and I[r][x] in(0x13,1,2): O[r][x]=bg(r)
            put(O,T(t,10,149,y+3),0x13,1); put(O,T('필요',10,220,y+3),0x13,1)
            if t=='구속':
                for q in range(16): O[y+q][203:218]=km[q]
            assert a>149+X.small(t,10)[0]+1,(t,a)
        return O
    return g
for n in('SCS_MINT#6','SCS_MINY#5'): FIX[n]=[need([(144,'주력'),(160,'타격 파워'),(176,'미트 커서'),(208,'주력'),(224,'어깨')])]
for n in('SCS_MINT#7','SCS_MINY#6'): FIX[n]=[need([(192,'구속'),(208,'제구')])]
@on('SCS_MINT#5','SCS_MINY#4')
def tech(I,O):
    b=(112,26,135,38); back(I,O,(110,22,140,40)); g=(0x90,0x90,0x91,0x91,0x92,0x92,0x93,0x93,0x94,0x94,0x95,0x95)
    fill(O,(113,26,134,38),lambda y:g[y-26]); put(O,T('기술',11,112,27,23),0x14,1); return O
@on('SCS_LTSU#1','SCS_RTSU#1')
def kj(I,O):
    back(I,O,(116,118,250,138)); b=(117,121,182,135); fill(O,b,rowbg(I,(182,121,200,135),set()))
    c={}
    for y in range(121,135):
        q=Counter(v for v in I[y][117:180] if 0xa0<=v<=0xaf); c[y]=q.most_common(1)[0][0] if q else None
    c={y:v for y,v in c.items() if v}; put(O,at(sp('구종 포인트',10)[1],121,122),0x14,lambda p,Q:c[min(c,key=lambda q:abs(q-p[1]))],((1,0x8f),)); return O
def title(b,t,ban,H,W,y,ol,f,sh=(),gap=2):
    def g(I,O):
        back(I,O,b); fill(O,b,rowbg(I,b,ban)); put(O,big(t,W,H,b[0]+(b[2]-b[0]-W)//2,y,gap,1.2),ol,f,sh,b); return O
    return g
def res(I,O):
    b=(6,13,65,42); fill(O,b,rowbg(I,b,{0x42,0xfe,0xff,1})); put(O,T('경기 결과',11,6,22,59),0x42,0xff); return O
for n in('SS_BOARD#0','SS_REC0#0'): FIX[n]=[res]
def man(x,P,half):
    def g(I,O):
        for a,b,c,d in (((11,34,22,46),(82,203,94,217)) if half==0 else ((11,2,22,14),(11,123,22,136))):
            a+=x;c+=x; pts=[(p,q) for q in range(b-3,d+3) for p in range(a-3,c+3) if 0<=q<256 and I[q][p]==0x5f]
            x0,x1=min(p for p,q in pts),max(p for p,q in pts)+1; y0,y1=min(q for p,q in pts),max(q for p,q in pts)+1
            ys=[q for q in range(max(0,y0-2),y1+2) if sum(I[q][p]==0x52 for p in range(x0,x1))>=4]; y0=min([y0]+ys); 
            back(I,O,(x0-3,max(0,y0-3),x1+3,y1+3)); fill(O,(x0,y0,x1,y1),0x5f); w,h,_=X.small('루',9); put(O,T('루',9,x0,y0+(y1-y0-h)//2,x1-x0),None,0x52)
        L=[((100,33,126,45),'강타'),((101,67,128,78),'번트'),((92,95,129,104),'스윙'),((17,127,41,148),'외야|시프트'),((45,127,69,148),'내야|시프트'),((38,81,90,95),'주자 전진'),((38,94,90,108),'주자 귀루'),((88,152,118,175),'송구|견제'),((88,138,112,152),'투구')] if half==0 else [((100,0,126,12),'강타'),((101,32,128,43),'번트'),((91,64,123,73),'스윙'),((63,94,89,115),'외야|시프트'),((100,94,126,115),'내야|시프트'),((36,50,90,64),'주자 전진'),((36,63,90,77),'주자 귀루'),((54,161,85,175),'견제'),((54,174,81,189),'송구'),((100,163,126,179),'투구')]
        for (a,b,c,d),t in L: back(I,O,(a+x-3,max(0,b-2),min(256,c+x+3),d+6))
        for (a,b,c,d),t in L:
            a+=x;c=min(256,c+x); C=Counter(I[q][p] for q in range(b,d) for p in range(a,c)); bg=C.most_common(1)[0][0]
            P=[(p,q) for q in range(b,d) for p in range(a,c) if I[q][p]==bg]; bb=(min(p for p,q in P),min(q for p,q in P),max(p for p,q in P)+1,max(q for p,q in P)+1); ink=Counter(I[q][p] for q in range(bb[1],bb[3]) for p in range(bb[0],bb[2]) if I[q][p]!=bg).most_common(1)[0][0]
            x0,x1=min(p for p,q in P),max(p for p,q in P)+1; y0,y1=min(q for p,q in P),max(q for p,q in P)+1
            for q in range(y0,y1): O[q][x0:x1]=[bg]*(x1-x0)
            ls=t.split('|'); f=9 if len(ls)==1 else 7
            for k,u in enumerate(ls):
                h=X.small(u,f)[1]; put(O,T(u,f,x0,(y0+(y1-y0-h)//2) if len(ls)==1 else y0+2+k*10,x1-x0),None,ink)
        return O
    return g
FIX['SS_MENU7#0']=[man(0,0,0)]; FIX['SS_MENU7#1']=[man(0,0,1)]; FIX['SS_MENU7#2']=[man(120,8,0)]; FIX['SS_MENU7#3']=[man(120,8,1)]
@on('SS_PNEND#4')
def bye(I,O):
    back(I,O,(56,24,156,146)); fill(O,(64,39,100,52),0x61); put(O,{(x+65,y+38) for x,y in X.glyph('또',14,14)}|{(x+83,y+38) for x,y in X.glyph('봐',15,14)},None,0); fill(O,(86,124,151,145),0)
    put(O,big('파워프로',62,14,87,129,2,1.3),None,bev(0x33,0x32,0x34)); return O
def draw_(f,n):
    nm=f+'#2'
    @on(nm)
    def g(I,O,L=n):
        for b in BOX[nm][1:L]:
            for y in range(b[1]-2,min(256,b[3]+3)):
                for x in range(b[0]-3,min(256,b[2]+3)):
                    e=next((q for q in range(b[1],b[3]+3) if I[q][max(0,b[0]-8)]!=0x5f),b[3]+3)
                    O[y][x]=I[b[1]-3][x] if y<e else I[y][x] if I[y][x] not in(0x51,0x52) else I[y][max(0,b[0]-8)]
            put(O,T('무',7,b[0],b[1]+1,b[2]-b[0]),0x52,0x51,((1,0x5e),),(0,0,256,b[1]+9))
        return O
@on('SS_PNT9#0')
def jp(I,O):
    fill(O,(20,28,60,47),0x5f)
    for y in range(77,99): O[y][16:66]=I[75][16:66]
    put(O,T('제',10,20,82)|T('차전',10,44,82),0x52,0x51); f=bev(0x55,0x57,0x54); put(O,big('일본',34,14,23,31,3,1.2),0x52,f,((1,0x5c),)); return O
def teams(L):
    def g(I,O):
        for i,t in enumerate(L):
            x=17+32*i; back(I,O,(x-1,58,x+32,71)); fill(O,(x,59,x+30,71),0x5b)
            back(I,O,(x+9,71,x+20,79)); w,Q=pack(t,7,28) if len(t)>3 else (X.small(t,10)[0],T(t,10,0,-2)); put(O,{(p+x+(30-w)//2,q+62) for p,q in Q},0x52,0x51)
        return O
    return g
FIX['SS_PNT3#0']=[teams(('요미우리','주니치','히로시마','야쿠르트','요코하마','한신'))]; FIX['SS_PNT3#1']=[teams(('오릭스','니혼햄','세이부','킨테츠','롯데','다이에'))]
@on('SS_SEHAI#0')
def seh(I,O):
    b=(56,13,228,37); fill(O,b,0x5b); put(O,T('경기 결과',11,58,18,60),0x52,0x57,((2,0x58),(1,0x5a))); put(O,big('볼 배합 기록',80,15,138,17,2,1.2),0x52,0x51,((2,0x58),(1,0x5a)))
    for i,(a,c) in enumerate((('헛스윙','유도'),('삼진','잡음'),('범타','처리'),('안타','맞음'),('홈런','맞음'))):
        x=81+32*i; back(I,O,(x-1,42,x+31,66)); b=(x+1,45,x+30,62); fill(O,b,rowbg(I,b,{0x51,0x52,0x86,0xb6},0))
        bg=rowbg(I,b,{0x51,0x52,0x86,0xb6},0); O[43][x:x+30]=[0x51]*30; O[44][x+1:x+30]=[bg(45)]*29
        for y in range(44,63): O[y][x]=0x51; O[y][x+30]=I[43][x+30] if I[43][x+30]!=0x51 else 0x87 if i<3 else 0xb7
        O[62][x+1:x+30]=[bg(61)]*29
        for k,t in enumerate((a,c)): put(O,T(t,7,x+1,46+9*k,29),0x52,0x51)
    back(I,O,(84,102,122,124)); fill(O,(86,105,112,118),0x4b); put(O,T('실투',11,87,106),0x44,0x4a); return O
def heads(L):
    def g(I,O):
        for a,b,t in L:
            x0=a+(1 if a and I[45][a]==0xd or I[41][a]==0xd else 2); x1=b-1
            while I[41][x0]!=0xf: x0+=1
            while I[41][min(255,x1-1)]!=0xf: x1-=1
            x1=min(256,x1); back(I,O,(a,38,min(256,b),60)); fill(O,(x0,41,x1,55),0xf); f=10
            w,h,m=X.small(t,f); Q={(p+x0+(x1-x0-w)//2,q+42+(11-h)//2) for p,q in m}
            if w+2>x1-x0: w,m=pack(t,10,x1-x0-1); Q={(p+x0+(x1-x0-w)//2,q+42) for p,q in m}
            put(O,Q,2,1,((1,0xc),),(x0,41,x1,55))
        return O
    return g
for n in('SS_TOP2#5','SS_TOP4#5'): FIX[n]=[heads(((80,112,'방어율'),(112,136,'경기'),(136,160,'완투'),(160,200,'투구 회'),(200,224,'자책'),(224,256,'승률')))]
for n in('SS_TOP2#6','SS_TOP4#6'): FIX[n]=[heads(((0,16,'승'),(16,32,'패'),(32,48,'세'),(64,88,'삼진'),(88,112,'4사구')))]
FIX['SS_TOP3#5']=[heads(((80,112,'타율'),(112,136,'타수'),(136,160,'안타'),(160,176,'2'),(176,192,'3'),(192,208,'홈'),(208,232,'루타'),(232,256,'타점')))]
FIX['SS_TOP3#6']=[heads(((0,24,'삼진'),(24,48,'4사구'),(48,72,'희타'),(72,96,'희비'),(96,120,'도루'),(120,136,'실'),(136,168,'출루율')))]
@on('SS_TIME5#0','SS_TM5_1#0')
def today(I,O):
    fill(O,(121,152,150,200),0x57); Q=set()
    for c,x,y in (('오',122,154),('늘',122,169),('성',136,171),('적',136,186)): Q|={(p+x,q+y) for p,q in X.glyph(c,12,12)}
    put(O,Q,0x5a,0x51,((1,0x54),),(121,150,150,201)); return O
@on('SS_PNT10#0')
def pt(I,O):
    fill(O,(76,15,178,39),0); put(O,big('개인 타이틀',90,18,82,17,2,1.3),0x52,bev(0x55,0x57,0x57),((1,0x5b),)); return O
@on('SS_TIME6#3')
def inn(I,O):
    back(I,O,(32,3,214,19)); ink=[(x,y) for y in range(6,15) for x in range(34,212) if I[y][x]==0xc]
    for x,y in ink:
        for i in(-1,0,1):
            for j in(-1,0,1):
                if 5<=y+j<15 and I[y+j][x+i] in(0xc,0xa): O[y+j][x+i]=8
    for y in range(5,15):
        for x in(191,208): O[y][x]=0xa
    ks=[]
    for x in sorted({x for x,y in ink}):
        if ks and x-ks[-1][1]<=4: ks[-1][1]=x
        else: ks.append([x,x])
    for t,(a,b) in zip('1 2 3 4 5 6 7 8 9 10 계'.split(),ks): put(O,T(t,7,a,7,b-a+1),0xa,0xc,clip=(33,5,208,15))
    return O
@on('SCS_TSU0#2')
def form(I,O):
    fill(O,(71,185,202,202),0x74); back(I,O,(60,184,71,202)); put(O,T('버튼으로 투구 폼을 봅니다',10,74,188),0x72,1); return O
@on('SS_PNT7#0')
def pn7(I,O):
    back(I,O,(80,136,97,152)); b=(97,138,215,151); fill(O,b,rowbg(I,b,{1,2},0))
    for t,x,al in (('오늘',98,'l'),('경기 중',131,'l'),('경기 종료',180,'l')): put(O,T(t,10,x,139),2,1)
    return O
for f,n in(('SS_PNT6',26),('SS_PNT61',21),('SS_PNT62',13),('SS_PNT63',7),('SS_PNT64',3)): draw_(f,n)
# ── 12차: 진짜 색으로 다시 훑어 나온 것 ──
def sp(t,f,g=2):                        # 글자 사이를 고르게 g 점 띄운 작은 글자(테두리가 맞닿지 않게)
    x=0; Q=set(); H=max(X.small(c,f)[1] for c in t if c!=' ')
    for c in t:
        if c==' ': x+=3; continue
        w,h,m=X.small(c,f); Q|={(p+x,q+H-h) for p,q in m}; x+=w+g
    return x-g,Q
def at(Q,x,y): return {(p+x,q+y) for p,q in Q}
def recomp(I,O,b,ink,ban=None,sh=0):     # 바탕은 원본 줄 색, 글자 점만 지금 것을 남긴다
    bg=rowbg(I,b,ban or ink,sh)
    for y in range(b[1],b[3]):
        for x in range(b[0],b[2]):
            if O[y][x] not in ink: O[y][x]=bg(y)
def strip(n):                            # 경기 중 세로 단추 띠
    def g(I,O):
        ink={1,2,0x11,0x12}
        for i in range(n):
            a=48+16*i; bg=rowbg(I,(a+1,10,a+14,48),ink,0)
            for y in range(9,48):
                for x in range(a+1,a+15):
                    v=O[y][x]
                    if v not in ink: O[y][x]=bg(y) if y>9 else I[y][x]
                O[y][a]=I[y][a]
                e=I[y][a+15]; O[y][a+15]=e if e not in ink else I[y-1][a+15]
        return O
    return g
for n,k in (('SS_TIME1#0',5),('SS_TIME2#0',5),('SS_TIME3#0',5),('SS_TIME4#0',5),('SS_TIME5#0',4),('SS_TM5_1#0',4)): FIX.setdefault(n,[]).append(strip(k))
from prop8 import bm
def marks(x,y):
    def g(I,O):
        d=I[y+36][x+60]-87                # 색 무리 차이(대부분 0, 타임 화면 하나만 -80)
        back(I,O,(x,y+31,x+112,y+49))
        for c,a,e in (('홈',x+66,x+80),('점',x+98,x+112)):
            for q in range(y+33,y+46):
                for p in range(a,e):
                    v=I[q][p]
                    if v in(81+d,83+d) or (v==84+d and p<e-3): O[q][p]=87+d
                if c=='점': O[q][e-3]=86+d;O[q][e-2]=84+d if y+33<=q<y+46 else O[q][e-2]
            Q=set(bm(c,a+3,y+34)); w=max(p for p,_ in Q)+1; Q={(p+(x+((79 if x%16==0 else 80) if c=='홈' else 111)-w),q) for p,q in Q}; put(O,Q,83+d,81+d)
        return O
    return g
for n,x,y in AB: FIX[n].append(marks(x,y))
@on('SCS_MINT#2','SCS_MINY#2','DAT_PDSP#2','DAT_PDSP#3')
def tk(I,O):
    b=(90,64,228,81); back(I,O,b); e=(118,65,200,80)
    bg={y:I[y][100] for y in range(64,81)}; fill(O,e,lambda y:bg[y])
    for c,x in (('특',122),('징',168)):
        put(O,big(c,16,11,x,66,1,1.3),0x8f,lambda p,Q:0xb8+min(6,max(0,(p[1]-66)//2+0)) if p[1]>=66 else 0xb8,((1,0xc7),),(118,65,200,80))
    return O
@on('SCS_MINT#6','SCS_MINY#5')
def ret(I,O):
    b=(17,1,133,15); back(I,O,(16,0,136,16)); fill(O,b,lambda y:I[y][20]); w,Q=sp('돌아가기',10); put(O,at(Q,16+(120-w)//2,3),0x11,1); return O
def rec(L):
    def g(I,O):
        back(I,O,(48,38,256,57)); D=[x for x in range(48,250) if I[42][x]==0xa]
        for y in range(41,56):
            for x in range(48,248): O[y][x]=I[42][x] if I[42][x] in(0xa,0xb,9) else 0xb
        E=D+[248] if len(D)==len(L) else D
        assert len(E)==len(L)+1,(D,len(L))
        for t,a,b in zip(L,E,E[1:]):
            w,h,m=X.small(t,10); put(O,at(m,a+2+(b-a-2-w)//2,43),2,1,((1,8),),(a+1,41,b,56))
        return O
    return g
RB='타 안 2 3 홈 점 삼 볼 희 도 병 실'.split(); RP='투구회 타 투 안 삼 볼 실 자 폭 홈'.split()
for n,L in (('SS_REC3#0',RB),('SS_SEBTR#0',RB),('SS_REC4#0',RP),('SS_SEPTR#0',RP)): FIX[n]=[rec(L)]
IL=['.##..#','#..#.#','#..#.#','.##..#','......','.#####','.....#','.#####','.#....','.#####']
WOL=['..##..#','.#..#.#','..##..#','#####.#','..#.###','..#...#','.######','......#','.######','.#.....','.######']
mp=lambda R,x,y:{(x+i,y+j) for j,r in enumerate(R) for i,c in enumerate(r) if c=='#'}
@on('SS_PNT5#0')
def pn5(I,O):
    back(I,O,(16,81,66,97)); fill(O,(33,82,43,96),0x5f); fill(O,(54,82,62,96),0x5f)
    put(O,mp(WOL,34,83),0x52,0x51,((1,0x5c),)); put(O,mp(IL,55,84),0x52,0x51,((1,0x5c),),(53,82,63,96))
    fill(O,(68,16,236,31),0x5f)
    for t,c in (('원정 팀',101),('홈 팀',204)): w,h,m=X.small(t,11); put(O,at(m,c-w//2,18),0x5e,0x51)
    return O
@on('SS_TOP1#0','SS_TOP2#0')
def scr(I,O):
    t='상하좌우' if 2 in I[16][188:192] else '좌우'; back(I,O,(186,4,236,35)); fill(O,(186,7,236,34),0xb)
    for x in range(186,236):
        for y in(5,6): O[y][x]=0xb if O[y][x] in(1,2) and y==6 else O[y][x]
    for s,y in ((t,7),('스크롤',20)): w,Q=sp(s,10); put(O,at(Q,211-w//2,y),2,1)
    return O
@on('SS_TOP3#0','SS_TOP4#0')
def tpn(I,O):
    t='타격 편' if FLAG[0]=='3' else '투수 편'; b=(46,8,89,31); back(I,O,(89,4,94,36)); fill(O,b,lambda y:I[y][89]); w,h,m=X.small(t,11); put(O,at(m,48+(41-w)//2,14),0x62,0x61,((1,0x67),),(46,8,90,31)); return O
FLAG=['3']; tpn_=FIX['SS_TOP3#0'][-1]
FIX['SS_TOP4#0'][-1]=lambda I,O:(FLAG.__setitem__(0,'4'),tpn_(I,O),FLAG.__setitem__(0,'3'))[1]
@on('SS_TIME4#0')
def base(I,O):
    for t,a,y,f,o in (('3루',16,66,0,0),('2루',96,58,0x61,0x63),('1루',176,66,0,0)):
        if not f: f=I[y][a]; o=f+2
        b=(a+1,y+1,a+31,y+12); back(I,O,(a,y,a+32,y+13)); fill(O,b,lambda y:I[y][a+15]); n,h,m=X.small(t[0],9); put(O,at(m,a+13-n,y+6-h//2+(h%2==0)),o,f,(),(a+1,y+1,a+16,y+12)); n,h,m=X.small('루',9); put(O,at(m,a+17,y+6-h//2+(h%2==0)),o,f,(),(a+16,y+1,a+31,y+12))
    return O
@on('SS_PNT8#0')
def pn8(I,O):
    b=(164,48,204,66); 
    back(I,O,(160,40,208,72)); bg={y:I[y][162] for y in range(40,72)}; fill(O,(164,48,204,68),lambda y:bg[y]); w,Q=sp('돌아가기',10); put(O,at(Q,160+(48-w)//2,51),2,1,((1,8),)); 
    back(I,O,(160,80,210,114)); fill(O,(168,83,200,112),lambda y:I[y][167])
    w,h,m=X.small('타이틀',10); put(O,at(m,184-w//2,98),0x52,0x51,((1,0x58),))
    for t,a in (('야수',48),('투수',104),('개인',160)):
        c=(a+8,83,a+40,98); fill(O,c,lambda y:I[y][a+7] if I[y][a+7] not in(1,2,8) else I[y][a+41]); put(O,big(t,27,12,a+10,84,2,1.3),0x52,0x51,((1,0x58),),c)
    return O
@on('SS_PNT7#0')
def pn7b(I,O):
    back(I,O,(56,152,112,168)); b=(75,154,110,166); fill(O,b,lambda y:I[y][60]); put(O,at(X.small('명',10)[2],78,154)|at(sp('참가',10,1)[1],92,154),0x52,0x51); return O
def msgs(L):
    def g(I,O):
        fill(O,(39,152,200,208),0xb)
        for t,x,y,al in L: w,m=sp(t,10); put(O,at(m,x if al=='l' else x-w if al=='r' else x-w//2,y),2,1)
        return O
    return g
M=lambda a,b,c,d:[msgs([(a,41,154,'l'),(b,198,170,'r'),(c,122,194,'c'),(d,176,194,'c')])]
FIX['SS_PNT5#2']=M('컴퓨터끼리의 대결입니다','관전할까요?','본다','안 본다'); FIX['SS_PNT9#2']=FIX['SS_PNT5#2']
FIX['SS_PNT5#3']=M('올스타전입니다','직접 플레이할까요?','한다','안 한다'); FIX['SS_PNT5#4']=M('순위 확정 후 경기입니다','직접 플레이할까요?','한다','안 한다')
@on('SS_PNT5#1')
def sch(I,O):
    b=(81,141,175,150); fill(O,b,7); w,Q=sp('내일부터의 일정',7); put(O,at(Q,128-w//2,142),2,1); return O
@on('SS_PNT9#1')
def nst(I,O):
    b=(74,142,184,160); recomp(I,O,b,{1,2}); return O
def hd(L,y=9):
    def g(I,O):
        for t,a,b in L:
            back(I,O,(a,8,b,24)); e=(a+1,y,b-1,24); bg=rowbg(I,e,{0x11,0x12,1,2},0); fill(O,(e[0],9,e[2],23),bg); w,h,m=X.small(t,10); put(O,at(m,a+1+(b-3-a-w)//2+0,11),0x12,0x11,(),(a+1,9,b-1,23))
            for q in range(9,23):
                if t=='희타': O[q][b]=0x11
                for p in (b+1,b+2):
                    if t=='희타' and O[q][p] in (0x11,0x12): O[q][p]=bg(q)
        return O
    return g
for q in ('6','61','62','63','64'): FIX['SS_PNT%s#0'%q]=[hd([('무승부',120,152)])]; FIX['SS_PNT%s#1'%q]=[hd([('희타',144,168)])]
@on('SS_TIME6#2')
def mn(I,O):
    back(I,O,(126,70,148,86)); fill(O,(138,74,147,84),0xf8); w,h,m=X.small('분',10); put(O,at(m,139,74),0xfa,0xfc,(),(137,73,148,86)); return O
@on('SS_JAP_1#0')
def jap(I,O):                             # 56점 높이는 조각이 17개 모자라 점이 튄다 → 42점(넘침 0)
    import inspect,gfx_special as S
    ns=dict(vars(S)); exec(inspect.getsource(S.jap1).replace('212,56,5','212,42,5').replace('y+11','y+19'),ns); return ns['jap1'](I)

def ttl(I,O):                             # 표 제목: 검은 칸과 오른쪽 제목 사이에
    fill(O,(48,13,150,36),0xb); put(O,big('경기 결과',66,14,56,17,2,1.2),2,bev(5,7,7),((2,8),(1,0xa)),(50,13,150,36)); return O
def full(n):
    from prop4 import cv
    f,k=n.split('#'); I,O=cv('work/jp/',f,int(k)),cv('work/build/',f,int(k))
    for g in FIX[n]: O=g(I,O)
    return O
for a,b in (('SS_SEBTR#0','SS_REC3#0'),('SS_SEPTR#0','SS_REC4#0')):
    FIX[a].append(ttl)
    def cp(I,O,a=a):
        S=full(a)
        for y in range(12,36): O[y][48:240]=S[y][48:240]; O[y][240:243]=[0xb]*3
        return O
    FIX[b].append(cp)

def tm6(I,O):                             # 이 화면만 색 무리가 0x00 쪽
    for y in range(8,25):
        for x in range(72,152):
            if 0x11<=O[y][x]<=0x1f: O[y][x]-=0x10
    return O
FIX['SS_TIME6#1'].append(tm6)

@on('SS_BOARD#0','SS_REC0#0')
def bands(I,O):                           # 회 숫자 줄: 위아래 가는 줄을 되살리고 숫자만 다시
    for a,b,e in ((74,248,None),(120,246,None)):
        for y in range(20,120):
            if all(I[y][x]==0xf9 for x in range(a+18,a+62)) and y+8<256 and all(I[y+8][x]==0xf9 for x in range(a+18,a+62)):
                Q={(p,q) for q in range(y+1,y+8) for p in range(a,b) if O[q][p]==0x76}
                x0=a if a==120 else min(p for p,_ in Q)-2
                for q in (y,y+8): O[q][x0:b]=I[q][x0:b]
                fill(O,(x0,y+1,b,y+8),0xf8); back(I,O,(a,y+9,b,y+15)); back(I,O,(a,y-6,b,y)); put(O,Q,0xfa,0x76,(),(x0,y+1,b,y+8))
    return O
@on('SCS_LTSU#1','SCS_RTSU#1')
def kj2(I,O):
    ys=[y for y in range(17,54) if 1 in I[y][158:226]]; fill(O,(156,ys[0]-1,226,ys[-1]+2),0xd6)
    put(O,at(sp('구종을',10)[1],162,ys[0]),None,1); put(O,at(sp('정하세요',10)[1],174,ys[-1]-10),None,1); return O
@on('SS_TIME6#2')
def mn2(I,O):
    for y in (70,71,72): O[y][108:148]=I[y][108:148]
    O[70][108:148]=[0xfa]*40; return O

FIX['SS_PNT8#0'].append(lambda I,O:(back(I,O,(40,112,210,116)),O)[1])
def tajo(I,O):                            # 대타·대주 왼쪽 반은 원본처럼 같은 칸
    for y in range(160,176):
        O[y][128:142]=O[y][127:141]; O[y][112:128]=O[y+16][112:128]
    return O
FIX['SS_TIME6#2'].append(tajo)
def other(x0):                            # «다른 / 연습하기» 단추
    def g(I,O,x0=x0):
        x0=max(x for x in range(16,60) if I[12][x]==0x11 and I[12][x+1]==0x88)+1
        back(I,O,(x0+50,9,x0+55,46)); fill(O,(x0,14,x0+53,42),lambda y:I[y][x0+1])
        for t,x,y in (('다른',x0+5,17),('연습하기',x0+12,29)): put(O,at(sp(t,10)[1],x,y),0x12,0x11,((1,0x8e),))
        return O
    return g
for n,x in (('SS_CMP3#0',17),('SS_CMP4#0',17),('SS_CMP5#0',41)): FIX.setdefault(n,[]).append(other(x))


@on('SS_BOARD#0','SS_REC0#0')
def tim(I,O):
    back(I,O,(18,46,66,88)); fill(O,(21,49,59,67),0xf8); w,Q=sp('경기 시간',10); put(O,at(Q,40-w//2,52),0xfa,0x76); fill(O,(49,68,58,79),0xf8); put(O,at(X.small('분',10)[2],50,68),0xfa,0x76,(),(48,68,59,80)); return O
@on('SCS_MINT#6','SCS_MINY#5')
def abl(I,O):                             # 능력 올리기 표: +·◎ 는 원본 자리 그대로(조각을 나눠 써야 모자라지 않는다), 글자만 왼쪽에
    N='미트 커서,타격 파워,주력,어깨,수비,찬스,좌투수,번트,내야 안타○,파워 히터,애버리지,슬라이딩,도루,송구,캐치'.split(',')
    for i,t in enumerate(N):
        y=16+16*i; c=48 if i<5 else 224; d=c-y      # c = 같은 색에서 글자가 바탕 칸(x17·62)에 안 닿는 줄
        if i in(8,9,10,11):
            for q in range(y,y+16):
                for x in(16,17,62,63): O[q][x]=I[q+d][x]
                for x in(18,61):
                    if O[q][x] not in(1,0x13): O[q][x]=I[q+d][17]
            continue
        e=52 if i<5 else 50; o=0x14 if i<5 else 0x13
        for q in range(y,y+16):
            O[q][16:18]=I[q+d][16:18]; O[q][18:e]=[I[q+d][17]]*(e-18); O[q][e:64]=I[q+d][e:64]
        w,h,m=X.small(t,10); put(O,at(m,18+(e-18-w)//2,y+3),o,1)
    return O
HEART={0xc0,0xc6,0xc7}
@on('SCS_MINY#2','SCS_MINT#3')
def love(I,O):
    H=[(x,y) for y in range(100,256) for x in range(218,232) if I[y][x] in HEART]
    if not H: return O
    y=min(q for _,q in H)//16*16; x0=min(p for p,_ in H)
    back(I,O,(184,y,232,y+16)); w,h,m=X.small('상사병',10)
    fill(O,(186,y+1,x0-1,y+15),lambda q:I[q][185]); put(O,at(m,186+(x0-187-w)//2,y+2),0x14,1); return O
@on('SCS_MINY#2')
def slid(I,O):
    for y in range(80,208):
        for x in(135,136,183,184,231):
            v=I[y][x]; O[y][x]=v if x in(136,184) or v not in(1,0x11,0x14) else I[176+y%16][x]
    return O
NAR={'주':'#####|..#..|.#.#.|#...#|.....|#####|..#..|..#..','수':'..#..|..#..|.#.#.|#...#|.....|#####|..#..|..#..','스':'..#..|..#..|.#.#.|#...#|.....|#####','구':'#####|....#|....#|.....|#####|..#..|..#..',
 '투':'#####|#....|####.|#....|#####|.....|#####|..#..|..#..','트':'#####|#....|####.|#....|#####|.....|#####','워':'.#..#|#.#.#|.#..#|....#|###.#|.#.##|.#..#|.#..#','어':'.#..#|#.#.#|#.#.#|#.###|#.#.#|#.#.#|.#..#','타':'###.#.|#...#.|#...#.|###.##|#...#.|#...#.|###.#.'}
def nar(c):
    if c not in NAR or (c=='타' and nar.w): return X.small(c,7)
    r=NAR[c].split('|'); return len(r[0]),len(r),{(x,y) for y,l in enumerate(r) for x,v in enumerate(l) if v=='#'}
nar.w=0
def side(items):                          # 왼쪽 세로 능력 칸(x24~39): 원본 빈 칸(y64~79)을 빈 판으로, 글자는 칸 안에만
    def f(I,O):
        pal=[I[q][30] for q in range(65,79)]
        for y,h,t in items:
            last=pal[0]
            for q in range(y,min(y+h,len(O))):
                r=(q-y) if h==16 else (0 if q==y else 15 if q==y+h-1 else None)
                if r is not None: O[q][24:40]=I[64+r][24:40]; continue
                c=[v for v in I[q][25:39] if v in pal]
                if c: last=max(set(c),key=c.count)
                O[q][24]=I[70][24]; O[q][25:39]=[last]*14; O[q][39]=I[70][39]
            for q in range(y,min(y+h,len(O))): O[q][23]=I[q][23]
            o=side.o(I); c0=(25,y+1,40,min(y+h-1,len(O)))
            L=t.split('|'); H=(h-2)//len(L); Q=set()
            for k,u in enumerate(L):          # 폭 13(x26~38)에 두 글자 → 양옆 테두리까지 칸 안에 들어간다
                ms=[nar(c) for c in u] if len(u)>1 else [X.small(u,11)]
                w=sum(m[0] for m in ms)+len(ms)-1; assert w<=13,(u,w); x=26+(13-w)//2; hh=max(m[1] for m in ms)
                for m in ms: Q|=at(m[2],x,y+1+k*H+(H-hh+1)//2+(hh-m[1]+1)//2); x+=m[0]+1
            put(O,Q,o,1,(),c0)
        return O
    return f
def _so(I):
    from collections import Counter
    pal={I[q][30] for q in range(64,80)}|{1,I[70][39]}
    return Counter(v for q in range(113,125) for v in I[q][25:39] if v not in pal).most_common(1)[0][0]
side.o=_so
_F=[(80,16,'파워'),(96,16,'주력'),(112,16,'어깨'),(128,16,'수비'),(144,24,'미트|커서'),(168,16,'투타'),(184,16,'폼')]
_P=[(112,16,'스태'),(128,16,'제구'),(144,16,'수비'),(160,16,'투타'),(176,16,'폼')]
FIX['SCS_MINY#2'].append(side(_F+[(200,16,'타입')])); FIX['DAT_PDSP#2'].append(side(_F))
FIX['SCS_MINT#2'].append(side(_P)); FIX['DAT_PDSP#3'].append(side(_P))
def thin(L):                              # 경기 중 세로 단추: 두 글자짜리도 옆 «플레이·스코어» 와 같은 가는 글자
    def g(I,O):
        for i,t in enumerate(L):
            if len(t)!=2: continue
            a=48+16*i; bg=rowbg(I,(a+1,10,a+14,48),{1,2,0x11,0x12},0); fill(O,(a+1,10,a+15,48),bg); Q=set()
            for k,c in enumerate(t):
                w,h,m=X.small(c,11); Q|=at(m,a+1+(14-w)//2,(13,30)[k]+(11-h)//2)
            put(O,Q,thin.ol(I),thin.fc(I),(),(a,10,a+15,48))
        return O
    return g
thin.ol=lambda I:0x12
thin.fc=lambda I:0x11
@on('SS_CMP3#0')
def cmp3b(I,O):
    for y in range(72,80): O[y][30:78]=I[y][30:78]
    return O

for n,L in (('SS_TIME1#0',('플레이','수비','투수 기록','스코어','취소')),('SS_TIME2#0',('플레이','투수','투수 기록','스코어','취소')),('SS_TIME3#0',('플레이','대주','투수 기록','스코어','취소')),('SS_TIME4#0',('플레이','대타','투수 기록','스코어','취소')),('SS_TIME5#0',('플레이','대타','대주','스코어')),('SS_TM5_1#0',('플레이','투수','수비','스코어'))): FIX[n].append(thin(L))
@on('SS_CMP3#0')
def cmp3c(I,O):                           # 타석·타점: 판 색을 옆 타율 칸과 같게(0x1e→0x1f), 글자·테두리는 그대로
    for a,b in((105,127),(177,199)):
        for y in range(65,78):
            for x in range(a,b):
                if O[y][x] in(0x1e,0x1c): O[y][x]=0x1f
    return O
import gradfix as _G
def gradclean(I,O): return _G.fix(I,O)[0]
for n in ['SS_PNT%s#0'%q for q in('6','61','62','63','64')]+['SCS_MINT#3','SS_PNT2#0','SS_PNT2#1','SS_TIME1#0','SS_TIME2#0','SS_TIME3#0','SS_TIME4#0','SS_TIME5#0','SS_TM5_1#0']: FIX.setdefault(n,[]).append(gradclean)
FIX['SS_SEHAI#0'].append(lambda I,O:recomp(I,O,(49,44,77,63),{0x11,0x12}) or O)
FIX['SS_SEHAI#0'].append(lambda I,O:recomp(I,O,(9,44,46,63),{0x11,0x12}) or O)
for n in('SCS_MINT#5','SCS_MINY#4'): FIX[n].append(lambda I,O:recomp(I,O,(17,41,63,55),{1,0x14}) or O)
for n in('SCS_MINT#5','SCS_MINY#4'):
    pass
def pw(L):                                # 경기 중 표 머리 파워·주력: 같은 높이, 칸 안에
    def g(I,O):
        for x,y,t in L:
            bg=rowbg(I,(x-40,y+1,x+15,y+15),{0x11,0x13,0x1e},0); fill(O,(x+1,y+1,x+15,y+15),bg); O[y][x:x+16]=[0x11]*15+[0x9e]
            for q in range(y+1,y+15): O[q][x]=0x11; O[q][x+15]=0x9f
            ms=[nar(c) for c in t]; w=sum(m[0] for m in ms)+1; p=x+1+(14-w)//2; Q=set(); hh=max(m[1] for m in ms)
            for m in ms: Q|=at(m[2],p,y+4+(hh-m[1]+1)//2); p+=m[0]+1
            put(O,Q,0x13,0x11,(),(x+1,y+1,x+15,y+15))
        return O
    return g
FIX['SS_TIME3#0'].append(pw([(168,64,'파워'),(184,64,'주력'),(168,104,'파워'),(184,104,'주력')])); FIX['SS_TIME4#0'].append(pw([(168,104,'파워'),(184,104,'주력')]))
def stat3(I,O):                           # 능력 상승 화면 머리: 근력·민첩·기술 세 칸(y24~39)
    for q in range(24,40): O[q][64:138]=I[q][64:138]
    for x,t in((64,'근력'),(88,'민첩'),(112,'기술')):
        for q in range(25,39): O[q][x+1:x+23]=[I[q][30]]*22; O[q][x+23]=0x97; O[q][x]=1
        w,h,m=X.small(t,10); put(O,at(m,x+1+(22-w)//2,25+(14-h)//2),0x14,1,(),(x+1,25,x+23,39))
    for q in range(57,64): O[q][0:140]=I[q][0:140]
    return O
for n in('SCS_MINT#5','SCS_MINY#4'): FIX[n].append(stat3)

# 상태·의욕 판: 원본 판(24×16 볼록 판 + 오른쪽 그림자 2줄 + 옆 빈 칸)을 색 번호째 되살리고 판 안쪽에만 글자
def mood(L):
    def g(I,O):
        for x,y,t in L:
            for q in range(16):
                O[y+q][x-1:x+40]=I[y+q][x-1:x+40]
                O[y+q][x:x+24]=[0x77]+[0x76]*22+[0x75] if q==0 else [0x75]+[0x74]*23 if q==15 else [0x76]+[0x75]*22+[0x74]
                if I[y+q][x-1] in(1,0x72): O[y+q][x-1]=0x74
            w,h,m=X.small(t,10); assert w<=20 and h<=12,(t,w,h)
            put(O,{(p+x+1+(22-w)//2,r+y+1+(14-h)//2) for p,r in m},0x72,1,(),(x+1,y+1,x+23,y+15))
        return O
    return g
for n in('SCS_MINT#1','SCS_MINT#2','SCS_MINY#1','SCS_MINY#2'): FIX[n].append(mood([(96,16,'상태'),(136,16,'의욕')]))
for n in('SCS_SAVE#0','SCS_SEL0#0'): FIX[n].append(mood([(x,y,t) for y in(112,160) for x,t in((144,'상태'),(184,'의욕'))]))

# 아래 줄(년째·세·등번호): 숫자 자리(스샷 41 실측: 연차 ~95, 나이 113~127, 등번호 161~)를 피해 그린다
G11={'년':'#...#|#.###|#...#|#.###|###.#|....#|.....|#....|#....|#....|#####',
'째':'#####.#.#|.#.#..#.#|.#.#..#.#|.#.#..#.#|.#.#..###|#.#.#.#.#|#.#.#.#.#|#.#.#.#.#|......#.#|......#.#|......#.#',
'등':'######|#.....|#.....|######|......|######|......|.####.|#....#|#....#|.####.',
'호':'..##..|######|......|.####.|#....#|#....#|.####.|..##..|..##..|######|......'}
G6={'구':'#####|....#|....#|#####|..#..|..#..','속':'...#...|.##.##.|...#...|#######|.......|.#####.|.....#.','구5':'#####|....#|#####|..#..|..#..','스':'...#...|...#...|..#.#..|.#...#.|.......|#######',
'태':'###.#.#|#...#.#|###.###|#...#.#|###.#.#|....#.#','제':'###.#.#|.#..#.#|.#.##.#|#.#.#.#|#.#.#.#|....#.#','수':'...#...|..#.#..|.#...#.|#######|...#...|...#...',
'비':'#..#.#|####.#|#..#.#|####.#|.....#|.....#','파':'####.#.|.##..#.|.##..##|.##..#.|####.#.|.....#.','워':'.##..#|#..#.#|.##..#|####.#|.#.###|.#...#',
'주':'#######|..#.#..|.#...#.|#######|...#...','력':'###.##|.##..#|#...##|####.#|......|.#####|.....#','어':'.##..#|#..#.#|#..###|#..#.#|.##..#|.....#','깨':'#####.#|.#.##.#|.#.##.#|.#.####|#.#.#.#|....#.#'}
def dots(r): r=r.split('|'); return len(r[0]),len(r),{(x,y) for y,l in enumerate(r) for x,v in enumerate(l) if v=='#'}
def low(sx,y,end):                       # sx=구분선(어두운 쪽) x, end=오른쪽 판 끝(75 마지막 다음)
    def g(I,O):
        fill(O,(sx-46,y,sx,y+14),0x75); fill(O,(sx+2,y,end,y+14),0x75)
        for r in range(y,y+14): O[r][sx]=0x74; O[r][sx+1]=0x76
        for t,x in(('년째',sx-39),('세',sx-8),('등번호',sx+3)):
            for c in t:
                w,h,m=dots(G11[c]) if c in G11 else X.small(c,10)
                put(O,at(m,x,y+1),0x72,1); x+=w+1
        return O
    return g
def abil(cells):                         # 오른쪽 능력 네 칸: 원본 칸 자리 그대로 비우고 두 글자를 위아래로
    def g(I,O):
        for q in range(12,33): O[q][174:246]=I[q][174:246]
        for t,a,b in zip(cells,(177,194,210,226),(190,206,222,239)):
            fill(O,(a,17,b,32),0x75); p=[dots(G6['구5' if t=='구속' and c=='구' else c]) for c in t]; y=18
            for w,h,m in p: put(O,at(m,a+(b-a-w)//2,y),None,1); y+=h+1
            assert y-1<=31,t
        return O
    return g
for n in('SCS_MINT#1','SCS_MINT#2'): FIX[n]+=[abil(('구속','스태','제구','수비'))]
for n in('SCS_MINY#1','SCS_MINY#2'): FIX[n]+=[abil(('파워','주력','어깨','수비'))]
for n in('SCS_MINT#1','SCS_MINT#2','SCS_MINY#1','SCS_MINY#2'): FIX[n].append(low(135,33,175))
for n in('SCS_SAVE#0','SCS_SEL0#0'): FIX[n]+=[low(103,113,143),low(103,161,143)]

def month(I,O):                          # 석세스 칠판 월·주: 숫자 칸(어두움)·월 칸(밝음)·숫자 칸·주 칸을 원본대로
    for q in range(32,50):
        O[q][31:88]=I[q][31:88]
        if 33<=q<=46: O[q][32:87]=[0x72]+[0x73]*14+[0x75]+[0x73 if q==33 else 0x74]*8+[0x72]+[0x73]*15+[0x75]+[0x74]*14
    O[47][47:57]=[0x75]+[0x74]*8+[0x73]; O[47][72:87]=[0x75]+[0x74]*14
    put(O,at(X.small('월',10)[2],49,35),0x72,1); put(O,at(X.small('주',11)[2],74,35),0x72,1); return O
for n in('SCS_MINT#1','SCS_MINT#2','SCS_MINY#1','SCS_MINY#2'): FIX[n].append(month)
RYO='##########|.......###|##########|###.......|##########|..........|..##..##..|..##..##..|..##..##..|##########|##########'
def save2(I,O):
    for k,y in enumerate((96,144)):
        for q in range(y-4,y+36): O[q][28:61]=I[q][28:61]
        for q in range(y,y+33):
            O[q][32:48]=[0x70]*15+[0x72] if q==y else [0x70,0x71]+[0x72]*13+[0x73 if q==y+1 else 0x74]
        rc={}
        for q in range(y,y+33):
            c=Counter(v for v in I[q][32:48] if v>=0x80 or v==1); rc[q]=c.most_common(1)[0][0] if c else None
        f=lambda p,Q:next(rc[q] for q in sorted(rc,key=lambda q:abs(q-p[1])) if rc[q])
        put(O,at(X.glyph('자',12,10),34,y+1)|at(dots(RYO)[2],35,y+12)|at(X.glyph('12'[k],6,8),37,y+24),2,f,((1,0x71),),(33,y+1,47,y+33))
    # 벽돌: 깨끗한 벽돌(16점)을 통째로 옮겨 채운다
    for y in range(183,217): O[y][16:240]=I[y][16:240]
    for y in(192,200,208): O[y][72:184]=[0xd1]*112
    for y in range(193,200):
        for i,a in enumerate((184,200,56,184,40,200,56)): O[y][72+16*i:88+16*i]=I[y][a:a+16]
    for y in range(201,208): O[y][64:192]=I[y-16][64:192]
    clean=[40,56,184,200]
    for x in range(72,184,16):
        a=min(((sum(I[210+j][x+i]!=I[r+1+j][c+i] for j in range(4) for i in range(16)),r,c) for r in(193,209) for c in clean)); O[209][x:x+16]=I[a[1]][a[2]:a[2]+16]
    rc={y:Counter(v for v in I[y] if 0xb8<=v<=0xbe).most_common(1) for y in range(190,210)}; rc={y:c[0][0] for y,c in rc.items() if c}
    Q=big('처음부터',92,15,82,193,4,1.25); Q|={(82+5+i,191+j) for i in range(4) for j in(0,1)}      # ㅊ 꼭지
    put(O,Q,0x12,lambda p,_:rc[min(rc,key=lambda q:abs(q-p[1]))],((1,0xd4),)); return O
for n in('SCS_SAVE#0','SCS_SEL0#0'): FIX[n].append(save2)
