# -*- coding: utf-8 -*-
"""배경 가운데 그림 위에 큰 글자가 얹힌 화면(일군 승격·일본 제일)을 따로 그린다."""
import math
from collections import Counter
import gfxlib as X
def text(t,W,H,gap=2):
    w,h,S,k=X.big(t,W,H,1.15,gap); return w,h,S
def gend(I):
    O=[r[:] for r in I]; T1=set(range(48,62)); T2=set(range(32,46)); photo=lambda x,y:32<=x<224 and 32<=y<160
    tile={}
    for y in range(256):
        for x in range(256):
            if not photo(x,y) and 64<=I[y][x]<=71: tile.setdefault((x%64,y%64),Counter())[I[y][x]]+=1
    def bg(x,y,top):
        if not photo(x,y): return tile[x%64,y%64].most_common(1)[0][0]
        if top: 
            return next(I[y][c] for d in range(1,200) for c in(x-d,x+d) if 32<=c<224 and 84<=I[y][c]<=87)
        d=1
        while I[y-d][x] in T2: d+=1
        q=y-2*d+1 if y-2*d+1>=100 else y-d
        return I[q][x] if I[q][x] not in T2 else I[y-d][x]
    for y in range(256):
        for x in range(256):
            if I[y][x] in T1: O[y][x]=bg(x,y,1)
            elif I[y][x] in T2: O[y][x]=bg(x,y,0)
    solid=lambda x,y:I[y][x] in T1 or 64<=I[y][x]<=71 or 84<=I[y][x]<=87
    def put(t,cx,y0,W,H,row,o,side,ok,dep):
        w,h,S=text(t,W,H,3); x0=round(cx-w/2); S={(x+x0,y+y0) for x,y in S}
        R=S
        for _ in range(2): R=R|{(x+i,y+j) for x,y in R for i,j in(X.N4 if _ else X.N8)}
        for k in range(dep,0,-1):
            for x,y in R:
                if ok(x+(k+1)//2,y+k): O[y+k][x+(k+1)//2]=side
        for x,y in R:
            if ok(x,y): O[y][x]=o
        for x,y in S:
            if ok(x,y): O[y][x]=row(y-y0,x)
    dith=lambda v,x,y:int(v+(.25 if (x+y)&1 else .75))
    put('일군 승격',128,14,176,46,lambda y,x:max(48,min(56,56-dith(y*8/46,x,y))),61,57,solid,4)
    put('축하합니다!',128,139,214,48,lambda y,x:max(32,min(39,39-dith(y*7.5/48,x,y))),45,41,lambda x,y:0<=x<256 and 0<=y<256,5)
    return O
def jap1(I):
    O=[r[:] for r in I]; T={11,12,13,14,15}; cx,cy=127.5,152.0
    def ray(x,y):
        dx,dy=x+.5-cx,y+.5-cy
        for k in range(1,400):      # 같은 방향으로 가운데 쪽·바깥쪽 번갈아 찾기
            for s in(1-k*.004,1+k*.004):
                a,b=int(cx+dx*s),int(cy+dy*s)
                if 0<=a<256 and 0<=b<224 and I[b][a] in(1,2): return I[b][a]
        return 2
    for y in range(80):
        for x in range(256):
            if I[y][x] in T: O[y][x]=ray(x,y)
    w,h,S=text('일본 제일',212,56,5); x0=round(128-w/2); S={(x+x0,y+11) for x,y in S}
    for d,c in((3,14),(2,13),(1,12)):
        R=S
        for k in range(d): R=R|{(x+i,y+j) for x,y in R for i,j in(X.N8 if k%2==0 else X.N4)}
        for x,y in R-S: O[y][x]=c
    for x,y in S: O[y][x]=15 if (x,y+1) in S and (x+1,y) in S else 11
    return O
SP={'SCS_GEND#0':gend,'SCS_GEND#1':gend,'SS_JAP_1#0':jap1}

def arg0(I,O):
    """팀 고르기 화면 단추 둘: 모드/선택/으로 · 지움 — 빈 판(줄 색)부터"""
    def put(S,x0,y0,o,sh,fill,ok):
        P={(x+x0,y+y0) for x,y in S}; R={(x+a,y+b) for x,y in P for a,b in X.N8}|P
        for x,y in R:
            if (x+1,y+1) not in R and ok(x+1,y+1): O[y+1][x+1]=sh
        for x,y in R: O[y][x]=o
        for x,y in P: O[y][x]=fill(P,x,y)
    for y in range(41,71):
        for x in range(177,207): O[y][x]=129+(y-41)//5
        if y>=54:
            for x in range(209,239): O[y][x]=137+(y-41)//5
    L=[X.small(t,9) for t in ('모드','선택','으로')]; H=[h for w,h,S in L]; W=max(w for w,h,S in L); free=28-sum(H); y=42
    for i,(w,h,S) in enumerate(L):
        put(S,177+(30-w)//2,y,90,92,lambda P,x,y:81,lambda x,y:x<207 and y<71); y+=h+(free//2 if i==0 else free-free//2)
    put(X.glyph('지',13,14)|{(x+15,y) for x,y in X.glyph('움',13,14)},210,56,18,28,lambda P,x,y:25 if (x-1,y) not in P or (x,y-1) not in P else 17,lambda x,y:x<239 and y<71)
    for x in range(176,240): O[40][x]=I[40][x]; O[71][x]=I[71][x]
    for y in range(40,72):
        for x in (176,207,208,239): O[y][x]=I[y][x]      # 판 테두리는 원본대로
    return O
def sel0(I,O):
    """데이터 관리 단추 셋: 빈 판에 «선수» 윗줄 왼쪽, 둘째 줄 오른쪽 — 두 줄이 겹치지 않게"""
    for top,t in ((80,'패스워드 등록'),(112,'패스워드 표시'),(144,'등록 말소')):
        for y in range(top+1,top+31):
            for x in range(82,172): O[y][x]=I[y][84]
        for s,y0,al in (('선수',top+3,0),(t,top+17,1)):
            w,h,S=X.small(s,11); assert h<=11 and w<=80,(s,w,h); x0=168-w if al else 90; P={(x+x0,y+y0+(11-h)//2) for x,y in S}
            for x,y in P:
                for a,b in X.N8:
                    if (x+a,y+b) not in P: O[y+b][x+a]=18
            for x,y in P: O[y][x]=17
    return O
def start(I,O):                       # 스타팅 오더: 노란 입체 글자(원본 색 단계)
    for y in range(11,47):
        for x in range(85,171): O[y][x]=87
    Q=set()
    for t,x0,y0 in (('스타팅',89,14),('오더',133,30)):
        for i,c in enumerate(t): Q|={(x+x0+i*17,y+y0) for x,y in X.glyph(c,15,14)}
    R={(x+a,y+b) for x,y in Q for a,b in X.N8}|Q
    for d,c in ((2,84),(1,86)):
        for x,y in R:
            if (x+d,y+d) not in R: O[y+d][x+d]=c
    for x,y in R: O[y][x]=90
    for x,y in Q:
        l,u,r,d=(x-1,y) not in Q,(x,y-1) not in Q,(x+1,y) not in Q,(x,y+1) not in Q
        O[y][x]=81 if l and u else 93 if (l or u) else 92 if (r or d) else 95
    return O
def arg1(I,O):
    for y in range(41,54):
        for x in range(209,239): O[y][x]=137+(y-41)//5
    w,h,s=X.small('팀을',11); Q={(x+209+(30-w)//2,y+42) for x,y in s}; R={(x+a,y+b) for x,y in Q for a,b in X.N8}|Q
    for x,y in R:
        if (x+1,y+1) not in R and y+1<55: O[y+1][x+1]=28
    for x,y in R: O[y][x]=18
    for x,y in Q: O[y][x]=17
    return O
def inp(I,O):
    """이름 입력 단추 다섯: 빈 판 → 글자 → 같은 두께 테두리(원문 그림자 낱점은 넣지 않음)"""
    for y in (79,119,143,175,199):
        for x in range(216,248): O[y][x]=I[y][x]
    for top,c0,t in ((65,168,''),(105,184,'음절'),(129,184,'조합'),(161,136,''),(185,136,'')):
        A={(x,y) for y in range(top,top+14) for x in range(217,247)}
        if t:
            gs=[X.small(c,11) for c in t]; W=sum(g[0] for g in gs)+2; x0=217+(30-W)//2; Q=set()
            for w,h,g in gs: Q|={(x+x0,y+top+1+(12-h)//2) for x,y in g}; x0+=w+2
        else: Q={(x,y) for x,y in A if O[y][x]==1}
        R=({(x+a,y+b) for x,y in Q for a,b in X.N8}|Q)&A; B=A-R
        for x,y in A: O[y][x]=c0+(y-top)//2
        while B:                                      # 글자 사이에 갇힌 서너 점은 테두리 색으로 메움
            q=[B.pop()]; C=set(q)
            while q:
                x,y=q.pop()
                for n in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
                    if n in B: B.remove(n); C.add(n); q.append(n)
            if len(C)<=4: R|=C
        for x,y in R: O[y][x]=2
        for x,y in Q: O[y][x]=1
    return O
POST={'SS_ARG0#1':lambda I,O:arg1(I,arg0(I,O)),'DAT_SEL0#1':sel0,'SS_MENU5#0':start,'DAT_NAME#0':inp,'DAT_TRKU#0':inp,'SCS_SEL0#2':inp}
