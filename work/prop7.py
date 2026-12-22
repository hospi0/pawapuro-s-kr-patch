# 리그전 진행 화면(SS_LEG7) 판·차전·성적 보기 + 이동일 조각(1673·1676) 고친 안(미리보기 전용)
import sys;sys.path[:0]=['tools','work']
import gfxlib as X,opdlib as L
from prop4 import cv,S
from PIL import Image,ImageDraw,ImageFont
CH=['..#...#. #####.#','......#. ..#...#','#####.#. ..#.###','..#...#. .#.#..#','..#...## #...#.#','.#.#..#. ......#','.#.#..#. ......#','#...#.#. .#.....','#...#.#. .#.....','......#. .#.....','......#. .######']
def ring(Q): return {(x+a,y+b) for x,y in Q for a,b in X.N8}|Q
def word(t,sz,gap,sp):
    x=0;Q=set()
    for c in t:
        if c==' ': x+=sp; continue
        w,h,s=X.small(c,sz); H=11; Q|={(x+a,(H-h)//2+b) for a,b in s}; x+=w+gap
    x0=min(a for a,b in Q); return {(a-x0,b) for a,b in Q}
def leg7(I,O):
    T={(x,y) for y in range(22,48) for x in range(17,64) if O[y][x] in(81,82,84,85,87)}; V={(x-(x>=49),y):O[y][x] for x,y in T}; T=set(V)      # «전»만 한 점 왼쪽(오른쪽 테두리 줄을 덮지 않게)
    for y in range(18,21):
        for x in range(8,72): O[y][x]=I[y][x]
    for y in range(21,76):
        for x in range(8,72): O[y][x]=I[52][x]         # 빈 판 줄
    def sh(R):
        for d,c in((2,92),(1,94)):
            for x,y in R:
                if (x+d,y+d) not in R and x+d<62: O[y+d][x+d]=c
    sh(T)
    for (x,y),v in V.items(): O[y][x]=v
    Q={(44+x,59+y) for y,l in enumerate(CH) for x,c in enumerate(l) if c=='#'}; R=ring(Q); R|={(x,y) for y in range(58,71) for x in range(43,62) if (x,y) not in R and (x-1,y) in R and (x+1,y) in R and (x,y-1) in R and (x,y+1) in R}
    assert max(x for x,y in R)<=61
    for x,y in R:
        if (x+1,y+1) not in R and x+1<62: O[y+1][x+1]=92
    for x,y in R: O[y][x]=82
    for x,y in Q: O[y][x]=81
    for y in range(89,110):
        for x in range(100,200): O[y][x]=127
    Q=word('성적 보기',11,2,6); w=max(x for x,y in Q)+1; Q={(155-w//2+x,94+y) for x,y in Q}
    for x,y in ring(Q): O[y][x]=126
    for x,y in Q: O[y][x]=118
    return O
def idong(C):
    H=len(C); O=[r[:] for r in C]
    for y in range(1,31):
        for x in range(1,46): O[y][x]=C[y][1]
    Q=word('이동일',11,2,0); w=max(x for x,y in Q)+1; Q={(23-w//2+x,10+y) for x,y in Q}; R=ring(Q)
    for x,y in R:
        if (x+1,y) not in R: O[y][x+1]=141
        if (x+1,y+1) not in R: O[y+1][x+1]=141
    for x,y in R: O[y][x]=82
    for x,y in Q: O[y][x]=81
    return O
if __name__=='__main__':
    ft=ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',24); im=Image.new('RGB',(1540,1330),(60,60,60)); D=ImageDraw.Draw(im); y=44
    for i,t in enumerate(('원본','지금','고친 안')): D.text((10+i*510,6),t,font=ft,fill=(255,255,255))
    P=S['SS_LEG7#0']; I=cv('work/jp/','SS_LEG7',0);N=cv('work/build_base/','SS_LEG7',0);F=(I,N,leg7(I,[r[:] for r in N]))
    for b,s in (((8,8,72,90),7),((74,84,242,114),3)):
        for i,Z in enumerate(F):
            m=Image.new('RGB',(256,256)); m.putdata([tuple(P[v]) for l in Z[:256] for v in l]); m=m.crop(b); im.paste(m.resize((m.width*s,m.height*s),0),(10+i*510,y))
        y+=(b[3]-b[1])*s+14
    x=10
    for k in(1673,1676):
        f,i,_=L.K[k][0]; d,g=L.file(f); C,A=L.canvas(d,g[i]); bd=open('work/build_base/'+f,'rb').read(); B=L.canvas(bd,g[i])[0]; print(k,len(C),len(C[0]))
        for i,Z in enumerate((C,B,idong(C))):
            m=L.image(d,Z,A,1,P=None); im.paste(m.resize((m.width*6,m.height*6),0),(10+i*510,y))
        y+=len(C)*6+14
    im.crop((0,0,1540,y)).save('미리보기/리그전화면_고친안.png')
