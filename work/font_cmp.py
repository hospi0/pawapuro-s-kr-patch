import sys,json;sys.path.insert(0,'tools');sys.path.insert(0,'work');import build as B,rogo_font as F
from PIL import Image,ImageDraw,ImageFont
G=r'C:/claude/utils/font/Galmuri-v2.40.3/'
f11=ImageFont.truetype(G+'Galmuri11.ttf',12); lab=ImageFont.truetype(G+'Galmuri11.ttf',24)
def ink(ch):
    im=Image.new('1',(24,24)); d=ImageDraw.Draw(im); d.fontmode='1'; d.text((4,4),ch,font=f11,fill=1); return im
bbs=[ink(c).getbbox() for c in json.load(open('work/charmap.json',encoding='utf-8')) if '가'<=c<='힣']
x0=min(b[0] for b in bbs);y0=min(b[1] for b in bbs);x1=max(b[2] for b in bbs);y1=max(b[3] for b in bbs)
print('갈무리11 한글 잉크 범위',x1-x0,'x',y1-y0)
OX=(16-(x1-x0))//2; OY=(16-(y1-y0))//2
def draw11(ch):
    im=ink(ch); px=[[0]*16 for _ in range(16)]; bb=im.getbbox()
    sx=0
    if not '가'<=ch<='힣' and ch not in ',.': sx=(16-(bb[2]-bb[0]))//2-(bb[0]-x0+OX)
    elif ch in ',.': sx=2-(bb[0]-x0+OX)
    pts=[(x-x0+OX+sx,y-y0+OY) for y in range(24) for x in range(24) if im.getpixel((x,y))]
    for x,y in pts:
        assert 1<=x<15 and 0<=y<16,(ch,x,y)
        for a in(-1,0,1):
            for b in(-1,0,1):
                if 0<=y+b<16: px[y+b][x+a]=2
    for x,y in pts: px[y][x]=1
    return px
if __name__=='__main__':
    code=B.cells(open('work/jp/P_SCS.BIN','rb').read()); o=open('work/jp/ROGO.BIN','rb').read()
    jp=lambda c:F.glyph(o,code[int.from_bytes(c.encode('cp932'),'big')])
    KO=['내 이름은 모모.','어릴 때부터 동경해 온','프로야구.','소년 시절의 나는 하얀','공만 쫓아다녔다.','(됐다!) 1군은 2군보다']
    JP=['ぼくの名は足足。','子供の頃から憧れていたプロ野球','ぼくの少年時代は白いボールばか','り追いかけていた。']
    def panel(T,g):
        im=Image.new('RGB',(16*15+8,16*len(KO)+8),(118,120,232))
        for r,s in enumerate(T):
            for i,c in enumerate(s):
                if c==' ': continue
                for y,row in enumerate(g(c)):
                    for x,q in enumerate(row):
                        if q: im.putpixel((4+i*16+x,4+r*16+y),(255,255,255) if q==1 else (16,16,16))
        return im.resize((im.width*4,im.height*4),0)
    keep={k:j for j,k in B.KEEP.items()}
    P=[('원본 일본어',panel(JP,jp)),('지금 (갈무리14)',panel(KO,lambda c:jp(keep[c]) if c in keep else B.draw(c))),('바꿀 글꼴 (갈무리11)',panel(KO,lambda c:jp(keep[c]) if c in keep else draw11(c)))]
    w,h=P[0][1].size; S=Image.new('RGB',(w,(h+40)*3),(30,30,30)); d=ImageDraw.Draw(S)
    for i,(t,p) in enumerate(P): d.text((8,i*(h+40)+6),t,font=lab,fill=(255,255,0)); S.paste(p,(0,i*(h+40)+40))
    S.save('work/글꼴비교_갈무리14_11.png')
    for c in json.load(open('work/charmap.json',encoding='utf-8')): draw11(c)
