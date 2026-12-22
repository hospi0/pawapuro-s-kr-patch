import sys;sys.path[:0]=['tools','work']
from prop8 import *
import bpd
from bpsheet import dec
from PIL import ImageFont
F=ImageFont.truetype('C:/Windows/Fonts/malgun.ttf',20); OUT='미리보기/'
def pic(M,p,box=None,z=4,bg=(0,96,64)):
    m=Image.new('RGB',(len(M[0]),len(M))); m.putdata([tuple(p[v]) if (v or not bg) else bg for l in M for v in l]); c=m.crop(box) if box else m; return c.resize((c.width*z,c.height*z),0)
def sheet(name,rows):
    W=max(i.width for t,i in rows)+20; H=sum(i.height+38 for t,i in rows)+8; s=Image.new('RGB',(W,H),(32,32,32)); D=ImageDraw.Draw(s); y=4
    for t,i in rows: D.text((10,y),t,font=F,fill=(255,255,255)); s.paste(i,(10,y+30)); y+=i.height+38
    s.save(OUT+name); print(name,s.size)
# 칠판
p=S['SCS_YSU0#3']; I=cv('work/jp/','SCS_YSU0',3);Z=cv('work/build_base/','SCS_YSU0',3); b=(4,156,104,212)
sheet('스윙칠판_고친안.png',[('원본',pic(I,p,b,5,None)),('지금',pic(Z,p,b,5,None)),('고친 안',pic(board(I,[r[:] for r in Z]),p,b,5,None))])
# 능력 띠
p=S['SS_MENU4#2']; I=cv('work/jp/','SS_MENU4',2);Z=cv('work/build_base/','SS_MENU4',2); b=(132,4,256,60); R=[('원본',pic(I,p,b,5,None)),('지금',pic(Z,p,b,5,None))]
for m,t in(('가','고친 안: 두 글자, 같은 높이(하스피 결정)'),):
    O=[r[:] for r in Z]; ab(O,136,8,m); mark(I,O,136,8); R.append((t,pic(O,p,b,5,None)))
sheet('능력띠_고친안.png',R)
# 성장 타입
p=S['SCS_YSU0#1']; B=cv('work/build_base/','SCS_YSU0',1); R=[]
def comp(new):
    m=pic(B,p,None,1,None).crop((0,0,256,224))
    rows=[(951+i,56+16*i) for i in range(7)]+[(958,192)]; rows+=[(k+11,y) for k,y in rows]
    for k,y in rows:
        d,C,A,O=grow(k); f,i,_=L.K[k][0]
        if not new: O,_=L.canvas(open('work/build_base/'+f,'rb').read(),L.file(f)[1][i])
        x0=min(r[4] for r in L.file(f)[1][i]); q=L.image(d,O,A); x=(32 if k<962 else 96)+x0
        for yy in range(16):
            for xx in range(q.width):
                if O[yy][xx]: m.putpixel((x+xx,y+yy),q.getpixel((xx,yy)))
    return m.resize((1024,896),0)
sheet('성장타입_고친안.png',[('지금',comp(0)),('고친 안: 설명 줄을 왼쪽 끝에 맞추고 글자 크기 통일',comp(1))])
q=Image.new('RGB',(900,3*40),(90,90,90))
for n,k in enumerate((959,960,961,970,971,972)):
    d,C,A,O=grow(k); q.paste(L.image(d,O,A,2),((n//3)*300+10,(n%3)*40+4))
q.save('work/o2.png')
# 시작 소개
d,T,_,RR=tbp.load(); y=['0']; P={0:(0,96,64)}
pal={v:(0,96,64) for v in range(256)}; pal.update({1:(248,248,248),2:(16,16,40),17:(248,248,248),18:(16,16,40),32:(16,16,40),33:(248,248,248),34:(16,16,40),81:(248,248,248),82:(16,16,40),0x53:(24,8,80),0x54:(208,8,24),0x56:(136,0,16),0x57:(248,96,104),0xf1:(248,248,248)})
pd=dict(pal); pd[0x51]=(248,200,200)
r=RR[0]; I0=[list(r[k*32:k*32+32]) for k in range(24)]; Ia,Oa=ann(RR[1]); s=Image.new('RGB',(1000,180+13*40),(0,96,64))
s.paste(pic(I0,pd,None,4),(10,4)); s.paste(pic(dae(),pd,None,4),(300,4))
s.paste(pic(Ia,pal,None,3),(10,108)); 
s2=Image.new('RGB',(1000,60),(0,96,64)); s2.paste(pic(Oa,pal,None,3),(10,4)); s.paste(s2,(0,156+0))
for n,k in enumerate(sorted(STAD)):
    v=[a for b in RR[k] for a in(b>>4,b&15)]; W=len(RR[k])//8; Ik=[v[i*W:i*W+W] for i in range(16)]; O=stad(k,len(RR[k]))
    yy=214+(n%7)*66; xx=10+(n//7)*490; s3=pic(Ik,pal,None,2); s4=pic(O,pal,None,2); 
    if yy+34>s.height: s=s.crop((0,0,1000,yy+70))
    s.paste(s3,(xx,yy)); s.paste(s4,(xx+240,yy))
sheet('경기시작소개_고친안.png',[('위에서부터 원본 → 고친 안(구장 이름은 왼쪽 원본, 오른쪽 고친 안)',s)])
# 경기 화면
K=bpd.load('work/build_base/SS_BPD00.BPD'); a=Image.open('work/n3.png').convert('RGB')
def find(k):
    w,h,v=dec(K,k)[:3]; best=None
    for y in range(140,190):
        for x in range(30,110):
            e=n=0
            for i,c in enumerate(v):
                if c in(1,2):
                    q=a.getpixel((min(x+i%w,319),y+i//w)); e+=(min(q)<215) if c==1 else (max(q)>60); n+=1
            if best is None or e<best[0]: best=(e,x,y,n)
    return best,w,h,v
fu=find(115); fh=find(116); print(fu[:3],fh[:3])
def game(hr):
    m=a.copy()
    for (bs,w,h,v),Q in((fu,bm('타',1,2)|bm('율',8,2)),(fh,bm('홈',1,2) if hr==0 else None)):
        _,x,y,_=bs
        if Q is None: Q={(p,q+2) for p,q in X.small('H',7)[2]}; Q={(p,q) for q,r in enumerate(['#.#']*5+['###']+['#.#']*5,2) for p,c in enumerate(r,1) if c=='#'}|{(p,q) for q,r in enumerate(['##.','#.#','#.#','#.#','##.','##.','#.#','#.#','#.#','#.#','#.#'],2) for p,c in enumerate(r,5) if c=='#'}
        for i,c in enumerate(v):
            if c in(1,2): m.putpixel((x+i%w,y+i//w),a.getpixel((38 if w==16 else 95,y+i//w)))
        for p,q in N8(Q):
            if p<w+0: m.putpixel((x+p,y+q),(8,8,8))
        for p,q in Q: m.putpixel((x+p,y+q),(248,248,248))
    return m.crop((32,142,120,198)).resize((880,560),0)
sheet('타율_홈런_고친안.png',[('지금',a.crop((32,142,120,198)).resize((880,560),0)),('가 안: 타율 / 홈(세로로 길게)',game(0)),('나 안: 타율 / HR',game(1))])
# 수비 위치 칸
U=json.load(open('work/opd_unnumbered.json')); PM={**{456+i:237+i for i in range(12)},468:258,469:259,470:260,471:261}; J=bpd.load('work/jp/SS_BPD00.BPD')
s=Image.new('RGB',(16*66,140),(0,160,90)); C4=[(0,160,90),(248,248,248),(16,16,16)]
for n,k in enumerate(PM):
    for j,b in enumerate((J,K)):
        w,h,v=dec(b,PM[k])[:3]; q=Image.new('RGB',(w,h)); q.putdata([C4[c] for c in v]); s.paste(q.resize((w*4,h*4),0),(n*66,j*70))
R=[('수비 위치 칸 — 위 원본(지금도 그대로), 아래 고친 안',s)]
s=Image.new('RGB',(900,290),(0,160,90)); pp=[(0,160,90),(248,248,248),(16,16,16)]+[(0,0,0)]*13
for n,(k,t) in enumerate(((466,'우타'),(467,'좌타'),(468,'양타'))):
    f,i,_=L.K[k][0]; dd,G=L.file(f); C,A=L.canvas(dd,G[i]); Bk,_=L.canvas(open('work/build_base/'+f,'rb').read(),G[i])
    for j,M in enumerate((C,Bk,cell(t,24,16,10,col=(1,2)))): s.paste(pic(M,pp,None,5,(0,160,90)),(n*300+10,j*95+5))
R.append(('우타·좌타·양타 — 원본 / 지금 / 고친 안',s)); sheet('수비위치_우타_고친안.png',R)
