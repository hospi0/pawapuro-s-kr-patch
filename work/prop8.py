# 고친 안(미리보기 전용, work/build 안 건드림): 시작 소개 화면·능력 띠·수비 위치·타율/홈런·스윙 칠판
import sys,json;sys.path[:0]=['tools','work']
import gfxlib as X,opdlib as L,tbp,struct
from prop4 import cv,S
from PIL import Image,ImageDraw
def N8(Q): return {(x+a,y+b) for x,y in Q for a,b in X.N8}|set(Q)
BM={'타':'###.#.|#...#.|#...#.|###.#.|#...##|#...#.|#...#.|###.#.|....#.|....#.|....#.',
 '율':'.#####.|.#...#.|.#####.|.......|#######|..#.#..|.#####.|.....#.|.#####.|.#.....|.#####.',
 '홈':'...#...|.#####.|..###..|.#...#.|..###..|...#...|#######|.......|.#####.|.#...#.|.#####.',
 '점':'####..#|.##...#|.##.###|#..#..#|#..#..#|......#|.######|.#....#|.#....#|.#....#|.######',
 'H':'#...#|#...#|#...#|#...#|#####|#####|#...#|#...#|#...#|#...#|#...#','R':'####.|#...#|#...#|#...#|####.|####.|#.#..|#.#..|#..#.|#..#.|#...#'}
def bm(c,x0,y0): return {(x0+x,y0+y) for y,r in enumerate(BM[c].split('|')) for x,v in enumerate(r) if v=='#'}
def sm(t,f,x0,y0): w,h,m=X.small(t,f); return {(x+x0,y+y0) for x,y in m}
def ab(O,x,y,mode):                       # 능력 띠: x,y = 띠 왼쪽 위
    for cx,cw in ((x,16),(x+16,16),(x+32,16),(x+48,32)):
        for r in range(16):
            for c in range(cw):
                e=cw-1
                v=(17 if c==0 else 31 if c==e-1 else 28 if c==e else 29) if r==0 else (31 if c==0 else 30 if c==e else 28) if r==14 else (28 if c==0 else 30) if r==15 else (29 if c==0 else 28 if c==e-1 else 30 if c==e else 31)
                O[y+r][cx+c]=v
    Q=set()
    for i,(a,b) in enumerate((('파워','파'),('주력','주'),('어깨','어'),('수비','수비'))):
        t,f=(a,7) if mode=='가' else (b,11); w,h,m=X.small(t,f); W=32 if i==3 else 16
        px=x+16*i+(W-w)//2-(1 if mode!='가' and i<3 else 0); Q|={(px+p,y+(15-h)//2+q) for p,q in m}
    lim=lambda p:x<=p[0]<x+80 and y<p[1]<y+14
    for a,b in filter(lim,N8(Q)): O[b][a]=19
    for a,b in filter(lim,Q): O[b][a]=17
def board(I,O):                           # 스윙 칠판
    for y in range(168,204):
        for x in range(16,90):
            if y>=184 or x>=40: O[y][x]=116
    for y in range(184,202):
        for x in range(8,16): O[y][x]=O[183][x]
        for x in range(90,96): O[y][x]=I[y][x]
    w,h,m=X.small('버튼으로',11); Q={(x+41,y+171) for x,y in m}
    w,h,m=X.small('스윙을 봅니다',10); Q|={(x+16+(74-w)//2,y+187) for x,y in m}
    for x,y in N8(Q): O[y][x]=114
    for x,y in Q: O[y][x]=1
    return O

def mark(I,O,x,y):                        # 오더 화면 홈·점: 빈 칸부터(원본 칸 테두리 그대로) 길쭉한 글자
    for c,x0,x1,r in (('홈',x+66,x+80,x+79),('점',x+98,x+112,x+111)):
        for q in range(y+33,y+48):
            for p in range(x0,x1+1):
                v=I[q][p]
                if y+33<=q<y+46:
                    v=85 if q==y+32 else 86 if p==r-(0 if c=='홈' else -0) and False else v
                    if v in (81,83) or (v==84 and p<x1-(2 if c=='점' else 2)): v=87
                O[q][p]=v
        gx=x+70 if c=='홈' else x+102
        Q={(a,b) for a,b in bm(c,gx,y+34)}
        for a,b in N8(Q): O[b][a]=83
        for a,b in Q: O[b][a]=81
GROW={951:'맡기기 타입',952:'만능 타입',953:'1번 타자 타입',954:'2번 타자 타입',955:'3번 타자 타입',956:'4번 타자 타입',957:'8번 타자 타입',958:'수동',959:'선발 타입',960:'정통파 타입',961:'기교파 타입',
 962:'컴퓨터에게 맡기기',963:'고르게 성장',964:'출루율・기동력 중시',965:'출루율・번트력 중시',966:'종합 타격력 중시',967:'파워 중시',968:'수비력 중시',969:'직접 성장시키기',970:'지구력・체력 중시',971:'구속 중시',972:'변화구 중시'}
def cell(t,W,H,f,left=False,col=(1,5),y=2):
    O=[[0]*W for _ in range(H)]; w,h,m=X.small(t,f); assert w+2<=W,(t,w,W); x0=1 if left else (W-w)//2
    Q={(a+x0,b+y) for a,b in m}
    for a,b in N8(Q):
        if 0<=a<W and 0<=b<H: O[b][a]=col[1]
    for a,b in Q: O[b][a]=col[0]
    return O
def grow(k):
    f,i,_=L.K[k][0]; d,G=L.file(f); C,A=L.canvas(d,G[i]); return d,C,A,cell(GROW[k],len(C[0]),16,10,k>=962)
STAD={30:'메이지 진구 야구장',31:'히로시마 시민 구장',32:'도쿄 돔',33:'요코하마 스타디움',34:'나고야 구장',35:'한신 고시엔 구장',36:'그린 스타디움 고베',37:'치바 마린 스타디움',38:'세이부 라이온스 구장',39:'후쿠오카 돔',40:'후지이데라 구장',41:'오사카 돔',42:'나고야 돔'}
def stad(k,n):                            # n = 원본 바이트 수
    W=n//8; f=11 if X.small(STAD[k],11)[0]+2<=W else 10; return cell(STAD[k],W,16,f,col=(1,2))
def dae():
    Q=set(X.glyph('대',21,21)); mx=min(x for x,y in Q); my=min(y for x,y in Q); Q={(x-mx+3,y-my+1) for x,y in Q}; O=[[0]*32 for _ in range(24)]
    for x,y in N8(Q): O[y][x]=0x53
    for x,y in Q:
        l,u,r,d=(x-1,y) not in Q,(x,y-1) not in Q,(x+1,y) not in Q,(x,y+1) not in Q
        O[y][x]=0x51 if l and u else 0x57 if l or u else 0x56 if r or d else 0x54
    return O
def ann(raw):
    I=[list(raw[y*224:y*224+224]) for y in range(16)]; O=[[0]*224 for _ in range(16)]; P=[]
    a=X.small('실황 담당',10); c=X.small('스포츠 아나운서',10); e=X.small('아베 노리유키',10)
    tot=a[0]+44+c[0]+e[0]+15; x=(224-tot)//2; print('담당 줄 폭',tot,a[0],c[0],e[0]); Q=set()
    Q|={(p+x,q+3) for p,q in a[2]}; x+=a[0]+4; ax=x
    for y in range(16):
        for p in range(58,97): 
            if I[y][p]: O[y][p-52+ax]=I[y][p]
    x+=45+3; Q|={(p+x,q+3) for p,q in c[2]}; x+=c[0]+5; Q|={(p+x,q+3) for p,q in e[2]}
    for p,q in N8(Q):
        if not O[q][p]: O[q][p]=82
    for p,q in Q: O[q][p]=81
    return I,O
