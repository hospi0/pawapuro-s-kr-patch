import sys,struct;sys.path[:0]=['tools','work']
import bpd,lz
from pv_menus import big,N8
from collections import Counter
from PIL import Image,ImageDraw,ImageFont
D,n,T,B0=bpd.load(); raw=struct.unpack_from('>512H',D,16+12*n+4); rgb=lambda c:tuple(((c>>s)&31)*255//31 for s in(0,5,10))
def dec(k):
    a,w,h,o,z=T[k]; p=B0+(o&0x7fffffff); x=lz.unpack(D,p+4,p+struct.unpack_from('<I',D,p)[0])[0]
    return w,h,list(x) if len(x)==w*h else [q for c in x for q in(c>>4,c&15)]
def bank(k): return 0 if k<13 else 16*(19 if T[k][0]==0x3d1 else 18)   # 게임 코드 0x06017B1C 의 색 지정
def judge(k,lines):
    w,h,v=dec(k); at=lambda x,y:v[y*w+x] if 0<=x<w and 0<=y<h else 0
    ol=Counter(at(x,y) for y in range(h) for x in range(w) if at(x,y) and any(not at(x+a,y+b) for a,b in((1,0),(-1,0),(0,1),(0,-1)))).most_common(1)[0][0]
    rows={}
    for y in range(h):
        c=Counter(at(x,y) for x in range(w) if at(x,y) not in(0,ol))
        if c: rows[y]=c.most_common(1)[0][0]
    o=[0]*(w*h)
    for t,(ya,yb),W in lines:
        mw,mh,M=big(t,W,yb-ya-2,1.35 if h==64 else 1.1,4 if h==64 else 2); assert mw<=w-2,(t,mw,w); ox=(w-mw)//2; M={(x+ox,y+ya+1) for x,y in M}
        for x,y in M:
            for a,b in N8:
                if (x+a,y+b) not in M and 0<=x+a<w and 0<=y+b<h: o[(y+b)*w+x+a]=ol
        for x,y in M: o[y*w+x]=rows.get(y) or rows[min(rows,key=lambda r:abs(r-y))]
    return w,h,v,o
J=[(k,[(t,(2,22),68)]) for k,t in((0,'스트라이크'),(3,'볼'),(1,'아웃'),(7,'세이프'),(2,'파울'),(6,'페어'),(4,'체인지'),(9,'타임'),(5,'데드볼'),(8,'포볼'),(10,'투구 연습'),(11,'경기 종료'),(12,'인필드 플라이'))]
BIG=[(270,[('홈런',(32,64),148)]),(271,[('투런',(0,32),148),('홈런',(32,64),148)]),(272,[('스리런',(0,32),148),('홈런',(32,64),148)]),(273,[('만루',(0,32),148),('홈런',(32,64),148)]),(269,[('인정',(0,32),140),('2루타',(32,64),140)]),(268,[('체인지',(32,64),132)]),(274,[('경기 종료',(32,64),172)])]
if __name__=='__main__':
    lab=ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',22); BG=(40,120,60)
    def pic(k,w,h,v,s): g=Image.new('RGB',(w,h)); g.putdata([rgb(raw[bank(k)+c]) if c else BG for c in v]); return g.resize((w*s,h*s),0)
    for nm,L,s,cw,ch,cols in(('작은판정',J,3,226,82,5),('큰판정',BIG,2,360,136,4)):
        blk=((len(L)+cols-1)//cols)*ch+34; im=Image.new('RGB',(cw*cols+8,blk*2),(30,90,45)); d=ImageDraw.Draw(im)
        for q in(0,1):
            d.text((6,q*blk+2),('원본','한글 · 검은고딕')[q],font=lab,fill=(255,255,255))
            for i,(k,l) in enumerate(L): w,h,v,o=judge(k,l); im.paste(pic(k,w,h,o if q else v,s),(4+i%cols*cw,q*blk+32+i//cols*ch))
        im.save('미리보기/판정_%s.png'%{'작은판정':'작은글자','큰판정':'큰글자'}[nm])
