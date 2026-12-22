# 규칙 밖의 판들: 빈 판을 손으로 정해 다시 그림. new(k, 원본 캔버스, 지금 캔버스)
import sys;sys.path[:0]=['tools','work']
import plates as P
from plates import text,N4,N8
WOL='.###..# #...#.# .###..# #####.# ..#.### ..#...# ####### ......# ####### #...... #######'.split()
IL='.###..# #...#.# #...#.# #...#.# .###..# ......# ####### ......# ####### #...... #######'.split()
KS=[49,50,1298,1616,1617,*range(1663,1669),1684,1687,1688,2430,2467,2468]
def new(k,C,b):
    import build_opd as B
    if P.WORD is None: P.WORD=B.parse()
    H,W=len(C),len(C[0]); O=[r[:] for r in C]
    if k in(49,50):
        T,Oc,S,bg=C[5][5],C[4][4],C[3][9],C[1][1]
        for y in range(1,30): O[y][1:30]=[bg]*29
        text(O,'팀',(1,2,30,15),T,Oc,N8,S,lim=(1,1,30,30)); text(O,'지우기',(1,16,30,28),T,Oc,N8,S,lim=(1,1,30,30),fonts=(9,)); 
        return O
    if k in range(1663,1669):
        O=[r[:] for r in b]
        for y in range(H): O[y][:2]=C[y][:2]
        return O
    if k==1298:
        for y0,h,t,bg in((0,16,('플레이',),187),(16,16,('투수',),203),(32,16,('수비',),203),(48,24,('투수','데이터'),203)):
            for y in range(y0+1,y0+h-2): O[y][1:32]=[bg]*29+[bg-3,bg-1]
            O[y0+h-2][1:32]=[bg-3]*30+[bg-1]
            for i,w in enumerate(t): a,z=(0,32) if len(w)==3 else (1,31); text(O,w,(a,y0+1+10*i,z,y0+12+10*i) if h==24 else (a,y0+1,z,y0+14),241,23,N8,bg-1,lim=(1,y0+1,31,y0+h-1),fonts=(9,) if h==24 else (11,9))
        return O
    if k in(1616,1617):
        for y in range(1,15): O[y][17:87]=[23]*70
        text(O,P.WORD[k][0][1],(17,1,87,15),17,33,N8,22); return O
    if k in(1687,1688):
        for y in range(1,14): O[y][1:47]=[C[y][5]]*46
        for g,x0 in((WOL,17),(IL,39)):
            I={(x0+i,3+j) for j,r in enumerate(g) for i,c in enumerate(r) if c=='#'}; Q={(x+a,y+c) for x,y in I for a,c in N8}|I
            for x,y in Q:
                if x+1<47 and y<14: O[y][x+1]=82
            for x,y in Q:
                if y<14: O[y][x]=242
            for x,y in I: O[y][x]=81
        return O
    if k==1684:
        for y in range(15): O[y]=[124]*16
        text(O,'대',(0,0,16,14),118,126,N8); return O
    if k==2430:
        for y in range(21,31): O[y][24:39]=[95]*15
        text(O,'무',(24,22,39,31),81,82,N8,94,fonts=(7,)); return O
    for bx,t,op in P.WORD[k]:
        x0,y0,x1,y1=bx
        for y in range(1,15): O[y][x0:x1]=[11]*(x1-x0)
        try: P.fit(t,x1-x0-3); S=8
        except AssertionError: S=None
        q=len(t)==3 and ' ' not in t; text(O,t,(x0-q,1,x1+q,15),1,2,N8,None if q and x1-x0==30 else S,lim=(x0,1,x1,15))
    return O
