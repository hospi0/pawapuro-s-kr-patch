import sys,struct;sys.path[:0]=['tools','work']
from pv_lib import I,P
import bpd,lz
from collections import Counter
from PIL import Image,ImageDraw,ImageFont
FD='C:/claude/utils/font/'
FONTS={'가. 도현':FD+'dohyeon/DoHyeon-Regular.ttf','나. 검은고딕':FD+'blackhansans/BlackHanSans-Regular.ttf','다. 주아':FD+'jua/Jua-Regular.ttf'}
def mask(t,font,W,H,maxr=1.12,gap=0):
    """글자 전체를 한 번에 크게 그려 W×H 안에 맞춤 → 화소 채움 비율 0.5 기준"""
    if gap:
        S=set();x0=0;f=ImageFont.truetype(font,H*10); top=f.getbbox(t)
        for ch in t:
            if ch==' ': x0+=H//3; continue
            bb=f.getbbox(ch); g=Image.new('L',(bb[2]-bb[0],top[3]-top[1])); ImageDraw.Draw(g).text((-bb[0],-top[1]),ch,font=f,fill=255)
            w=round(g.width*H/g.height*maxr); g=g.resize((w,H),Image.BOX); p=g.load(); S|={(x0+x,y) for y in range(H) for x in range(w) if p[x,y]>=118}; x0+=w+gap
        if x0-gap>W: return mask(t,font,W,H,maxr-.05,gap)
        return x0-gap,H,S
    f=ImageFont.truetype(font,H*10); b=f.getbbox(t); g=Image.new('L',(b[2]-b[0],b[3]-b[1])); ImageDraw.Draw(g).text((-b[0],-b[1]),t,font=f,fill=255); g=g.crop(g.getbbox())
    w=min(W,round(g.width*H/g.height*maxr)); g=g.resize((w,H),Image.BOX)
    p=g.load(); return w,H,{(x,y) for y in range(H) for x in range(w) if p[x,y]>=118}
N8=[(a,b) for a in(-1,0,1) for b in(-1,0,1) if a or b]
# --- 메뉴 단추
ORG={(16+c*96+24-0):0 for c in(0,1)}
def plate(X,Y):
    """빈 판: 못 구멍·테두리는 원본, 안쪽은 그 행의 바탕색"""
    for y in range(2,30):
        c=0x80+(y-2)//4
        for x in range(8,72): out[Y+y][X+x]=c
def put(X,Y,t,font,W=61,H=20):
    w,h,M=mask(t,font,W,H); ox=X+(80-w)//2-0; oy=Y+5
    M={(x+ox,y+oy) for x,y in M}; O={(x+a,y+b) for x,y in M for a,b in N8}-M; B=M|O
    for s,c in((2,0x86),(1,0x87)):
        for x,y in B:
            if (x+s,y+s) not in B: out[y+s][x+s]=c
    for x,y in O: out[y][x]=0x62
    for x,y in M:
        u=(x,y-1) not in M; l=(x-1,y) not in M; r=(x+1,y) not in M; d=(x,y+1) not in M
        out[y][x]=0x63 if (r or d) and not (u and l) else 0x61 if u else 0x64 if l else 0x65
def img(o,x0,y0,x1,y1,s):
    g=Image.new('RGB',(x1-x0,y1-y0)); g.putdata([P[o[y][x]] if o[y][x] else (120,120,120) for y in range(y0,y1) for x in range(x0,x1)]); return g.resize((g.width*s,g.height*s),0)
KO=[['대 전','캠프','석세스','데이터 관리'],['페넌트','리그','어레인지','사운드']]
X0=[40,136]; Y0=[36,68,100,132]
lab=ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',22)
res=[('원본',img(I,34,30,226,172,4))]
for nm,fp in FONTS.items():
    out=[r[:] for r in I]
    for c in(0,1):
        for r in range(4): plate(X0[c],Y0[r]); put(X0[c],Y0[r],KO[c][r],fp)
    left=[(x,y) for c in(0,1) for r in range(4) for y in range(2,7) for x in list(range(2,8))+list(range(72,78)) if out[Y0[r]+y][X0[c]+x]!=I[Y0[r]+y][X0[c]+x] and I[Y0[r]+y][X0[c]+x]==0x61]; print(nm,'못 구멍 달라진 화소',len(left))
    res.append((nm,img(out,34,30,226,172,4)))
im=Image.new('RGB',(2*778,2*600),(40,40,40)); dr=ImageDraw.Draw(im)
for k,(nm,g) in enumerate(res): x=k%2*778;y=k//2*600; dr.text((x+8,y+1),nm,font=lab,fill=(255,255,255)); im.paste(g,(x+4,y+30))
im.save('미리보기/지난것/미리보기_메인메뉴_글꼴비교.png')
# --- 판정 글자
D,n,T,B0=bpd.load(); pal=struct.unpack_from('>256H',D,16+12*n+4); rgb=lambda c:tuple(((c>>s)&31)*255//31 for s in(0,5,10))
def dec(k):
    a,w,h,o,z=T[k]; p=B0+(o&0x7fffffff); x=lz.unpack(D,p+4,p+struct.unpack_from('<I',D,p)[0])[0]
    return w,h,list(x) if len(x)==w*h else [q for c in x for q in(c>>4,c&15)]
def judge(k,lines,font):
    w,h,v=dec(k); at=lambda x,y:v[y*w+x] if 0<=x<w and 0<=y<h else 0
    ol=Counter(at(x,y) for y in range(h) for x in range(w) if at(x,y) and any(not at(x+a,y+b) for a,b in((1,0),(-1,0),(0,1),(0,-1)))).most_common(1)[0][0]
    rows={}
    for y in range(h):
        c=Counter(at(x,y) for x in range(w) if at(x,y) not in(0,ol)); 
        if c: rows[y]=c.most_common(1)[0][0]
    o=[0]*(w*h)
    for t,(ya,yb),Wd in lines:
        mw,mh,M=mask(t,font,Wd,yb-ya-2,*((1.45,5) if h==64 else (1.25,))); ox=(w-mw)//2; M={(x+ox,y+ya+1) for x,y in M}
        for x,y in M:
            for a,b in N8:
                if (x+a,y+b) not in M and 0<=x+a<w and 0<=y+b<h: o[(y+b)*w+x+a]=ol
        for x,y in M: o[y*w+x]=rows.get(y) or rows[min(rows,key=lambda r:abs(r-y))]
    return w,h,v,o
J=[(k,[(t,(0,24),70)]) for k,t in((0,'스트라이크'),(3,'볼'),(1,'아웃'),(7,'세이프'),(2,'파울'),(6,'페어'),(4,'체인지'),(9,'타임'),(5,'데드볼'),(8,'포볼'),(10,'투구 연습'),(11,'경기 종료'),(12,'인필드플라이'))]
BIG=[(270,[('홈런',(32,64),150)]),(271,[('투런',(0,32),150),('홈런',(32,64),150)]),(272,[('스리런',(0,32),150),('홈런',(32,64),150)]),(273,[('만루',(0,32),150),('홈런',(32,64),150)]),(269,[('인정',(0,32),142),('2루타',(32,64),142)]),(268,[('체인지',(32,64),134)]),(274,[('경기 종료',(32,64),172)])]
def pic(w,h,v,s):
    g=Image.new('RGB',(w,h)); g.putdata([rgb(pal[c]) if c else (40,120,60) for c in v]); return g.resize((w*s,h*s),0)
for name,L,s,cw,ch,cols in(('작은판정',J,3,226,82,5),('큰판정',BIG,2,360,136,4)):
    blk=((len(L)+cols-1)//cols)*ch+34; im=Image.new('RGB',(cw*cols+8,blk*4),(30,90,45)); dr=ImageDraw.Draw(im)
    for q,(nm,fp) in enumerate([('원본',None)]+list(FONTS.items())):
        dr.text((6,q*blk+2),nm,font=lab,fill=(255,255,255))
        for i,(k,ln) in enumerate(L):
            w,h,v,o=judge(k,ln,fp or FONTS['가. 도현']); im.paste(pic(w,h,o if fp else v,s),(4+i%cols*cw,q*blk+32+i//cols*ch))
    im.save('미리보기/지난것/미리보기_%s_글꼴비교.png'%name)
