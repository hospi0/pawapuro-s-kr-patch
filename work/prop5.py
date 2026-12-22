# 어레인지 저장 데이터 판 고친 안(미리보기 전용)
import sys;sys.path[:0]=['tools','work']
import gfxlib as X
from prop4 import cv,S
from PIL import Image,ImageDraw,ImageFont
def save(I,O,L):
    for y in range(86,114):
        for x in range(21,81): O[y][x]=91
    Q=set()
    for t,sz,x0,y0,al in L:
        w,h,s=X.small(t,sz,sp=3 if ' ' in t else 0); print(t,sz,w,h); x=x0-w if al=='r' else x0; Q|={(a+x,b+y0) for a,b in s}
    R={(x+a,y+b) for x,y in Q for a,b in X.N8}|Q
    A={(x,y) for y in range(86,114) for x in range(21,81)}; assert R<=A,sorted(R-A)[:5]
    out=set(); q=[(21,113)]                      # 글자 바깥과 이어진 바탕만 그림자 자리
    while q:
        p=q.pop()
        if p in out or p not in A or p in R: continue
        out.add(p); x,y=p; q+=[(x+1,y),(x-1,y),(x,y+1),(x,y-1)]
    for x,y in R:
        if (x+1,y+1) in out: O[y+1][x+1]=88
    B=A-R-out
    while B:                                     # 갇힌 서너 점은 테두리 색으로
        q=[B.pop()]; C=set(q)
        while q:
            x,y=q.pop()
            for n in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
                if n in B: B.remove(n); C.add(n); q.append(n)
        if len(C)<=4: R|=C
    for x,y in R: O[y][x]=82
    for x,y in Q: O[y][x]=81
    return O
if __name__=='__main__':
    P=S['SS_ARG2#1']; I=cv('work/jp/','SS_ARG2',1);N=cv('work/build/','SS_ARG2',1)
    V=[('원본',I),('지금',N)]
    for n,L in (('가: 어레인지 / 저장 데이터 (작은 글자)',(('어레인지',9,23,89,'l'),('저장 데이터',9,78,102,'r'))),('나: 어레인지 (큰 글자) / 저장 데이터',(('어레인지',11,23,87,'l'),('저장 데이터',9,78,102,'r')))):
        try: V.append((n,save(I,[r[:] for r in N],L)))
        except AssertionError as e: print(n,'안 들어감',e)
    ft=ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',24); im=Image.new('RGB',(1500,80+340*((len(V)+1)//2)),(60,60,60)); D=ImageDraw.Draw(im)
    for i,(t,Z) in enumerate(V):
        m=Image.new('RGB',(256,256)); m.putdata([tuple(P[v]) for l in Z[:256] for v in l]); x=10+i%2*745; y=6+i//2*350
        D.text((x,y),t,font=ft,fill=(255,255,255)); im.paste(m.crop((16,80,124,120)).resize((735,272),0),(x,y+36))
    im.save('미리보기/어레인지저장데이터_고친안.png')
