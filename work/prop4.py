# 네 곳 고친 안(미리보기 전용 — work/build 는 건드리지 않음). 승인되면 gfx_special.POST 로 옮긴다
import sys,json;sys.path[:0]=['tools','work']
import gfxbgd as G,gfxlib as X,pv_menus as P
from PIL import Image,ImageDraw,ImageFont
S={n:e['pal'] for e in json.load(open('work/bgset.json',encoding='utf-8')) for n in e['names']}
def cv(r,f,k): G.JP=r; d,R=G.load(f); return G.canvas(d,R[k])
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
def names(I,O):
    for y in (79,119,175):
        for x in range(216,248): O[y][x]=I[y][x]
    for top,t in ((105,'전각'),(129,'반각')):          # 빈 판 → 같은 글자·같은 테두리, 그림자 낱점 없음
        for y in range(top,top+14):
            for x in range(217,247): O[y][x]=184+(y-top)//2
        gs=[X.small(c,11) for c in t]; W=sum(g[0] for g in gs)+2; x0=217+(30-W)//2; Q=set()
        for w,h,g in gs: Q|={(x+x0,y+top+1+(12-h)//2) for x,y in g}; x0+=w+2
        R={(x+a,y+b) for x,y in Q for a,b in X.N8}|Q
        B={(x,y) for y in range(top,top+14) for x in range(217,247)}-R
        while B:                                      # 글자 사이에 갇힌 서너 점짜리 녹색은 테두리 색으로 메움
            q=[B.pop()]; C=set(q)
            while q:
                x,y=q.pop()
                for n in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
                    if n in B: B.remove(n); C.add(n); q.append(n)
            if len(C)<=4: R|=C
        for x,y in R: O[y][x]=2
        for x,y in Q: O[y][x]=1
    return O
def team(I,O):
    for y in range(41,54):
        for x in range(209,239): O[y][x]=137+(y-41)//5
    w,h,s=X.small('팀을',11); Q={(x+209+(30-w)//2,y+42) for x,y in s}; R={(x+a,y+b) for x,y in Q for a,b in X.N8}|Q
    for x,y in R:
        if (x+1,y+1) not in R and y+1<55: O[y+1][x+1]=28
    for x,y in R: O[y][x]=18
    for x,y in Q: O[y][x]=17
    return O
def ctrl():
    a=P.Pic('SS_MENU1',0,2); f0=P.big
    P.big=lambda t,W,H,m=1,g=2:(lambda r:(r[0],r[1],r[2]))(P.fixed(t,16,20)); a.text((73,170,181,198),'컨트롤러','pink',20,dy=-1); P.big=f0; return a.O
icon=[[None]*16 for _ in range(16)]
import opdlib as L,gfx_opd_sp as Q_
f_,i_,_=L.K[1089][0]; d_,g_=L.file(f_); icon=Q_.typ(L.canvas(d_,g_[i_])[0]); IC={242:(48,0,0),241:(248,248,248),231:(248,152,152),237:(200,64,0)}
L_=[('스타팅 오더','SS_MENU5',0,(70,8,190,48),start),('컨트롤러','SS_MENU1',0,(66,164,190,200),None),('이름 입력 단추','DAT_NAME',0,(208,60,254,206),names),('팀을 지움','SS_ARG0',1,(172,36,244,76),team)]
if __name__=='__main__':
    ft=ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',22); im=Image.new('RGB',(1540,1330),(60,60,60)); D=ImageDraw.Draw(im); y=40
    for i,t in enumerate(('원본','지금','고친 안')): D.text((170+i*460,6),t,font=ft,fill=(255,255,255))
    for t,f,k,b,fn in L_:
        I=cv('work/jp/',f,k); N=cv('work/build/',f,k); O=[r[:] for r in N]
        if fn: O=fn(I,O)
        else:
            C=ctrl()
            for yy in range(169,199):
                for x in range(74,183): O[yy][x]=C[yy][x]
        s=3 if f=='DAT_NAME' else 3 if f!='SS_ARG0' else 5
        D.text((6,y+20),t.replace(' ','\n'),font=ft,fill=(255,255,120))
        for i,Z in enumerate((I,N,O)):
            m=Image.new('RGB',(256,256)); m.putdata([tuple(S[f'{f}#{k}'][v]) for l in Z for v in l])
            if f=='SS_MENU1' and i:
                for ix in (73,165):
                    for a,r in enumerate(icon):
                        for c,v in enumerate(r):
                            if v: m.putpixel((ix+c,178+a),IC[v])
            m=m.crop(b); im.paste(m.resize((m.width*s,m.height*s),0),(170+i*460,y))
        y+=(b[3]-b[1])*s+16
    im.crop((0,0,1540,y)).save('미리보기/네곳_고친안.png')
