# 석세스 글자 아이콘 여섯 장(532 533 534 536 537 538): 빈 판 + 한글. draw(k, 원본 캔버스) → 새 캔버스
import sys;sys.path[:0]=['tools','work']
from PIL import Image,ImageDraw,ImageFont
from collections import Counter
GF='C:/claude/utils/font/Galmuri-v2.40.3/'
F={7:('Galmuri7.ttf',8),9:('Galmuri9.ttf',10),11:('Galmuri11.ttf',12),14:('Galmuri14.ttf',15)}
def glyph(t,f):
    fo=ImageFont.truetype(GF+F[f][0],F[f][1]); im=Image.new('1',(80,40)); d=ImageDraw.Draw(im); d.fontmode='1'; d.text((8,8),t,font=fo,fill=1); x0,y0,x1,y1=im.getbbox()
    return [[im.getpixel((x,y))!=0 for x in range(x0,x1)] for y in range(y0,y1)]
AB={'A':['...###...','..#####..','..##.##..','.##...##.','.#######.','##.....##'],'B':['#######..','##...##..','######...','##...###.','##....##.','#######..']}
def plate(I,soft):
    O=[r[:] for r in I]; H=[2,136,137]+[139]*18+[142,143,2] if soft else [2,144,147]+[149]*19+[151,2]
    assert len(I[0])==24==len(H); ys=[y for y in range(len(I)) if I[y][1] in (144,147,149,136,2,166) and 8<=y<=39]
    for y in range(8,40): O[y]=H[:]
    return O
def put(O,items,shadow):
    """items = [(점 표, x, y, 색함수(y))] — 그림자(오른쪽 아래) → 외곽선 → 채움"""
    ink={}
    for g,x,y,c in items:
        for j,r in enumerate(g):
            for i,v in enumerate(r):
                if v and v!='.': ink[x+i,y+j]=c(y+j) if callable(c) else c
    ol={(x+a,y+b) for x,y in ink for a in(-1,0,1) for b in(-1,0,1)}
    assert all(1<=x<=21 and 8<=y<=39 for x,y in ol),(min(ol),max(ol),min(y for _,y in ol),max(y for _,y in ol))
    for x,y in ol:
        if x+1<=20 and y+1<=39: O[y+1][x+1]=shadow
    for x,y in ol: O[y][x]=2
    for (x,y),c in ink.items(): O[y][x]=c
    return O
def draw(k,I):
    O=plate(I,k in(537,538)); mid=lambda g:3+(18-len(g[0])+1)//2
    if k in(532,533):
        q=Counter(I[y][x] for y in range(21,31) for x in range(5,20) if I[y][x] not in(2,149,151)).most_common(2); main=q[0][0]; top=q[1][0] if len(q)>1 else main; L_=[]
        for t,y in(('컨트',9),('롤러',17)): g=glyph(t,7); L_.append((g,mid(g),y,1))
        g=AB['A' if k==532 else 'B']; y=17+len(L_[1][0])+1; L_.append((g,mid(g),y,lambda q_,y=y:top if q_==y else main)); g=glyph('타입',7); L_.append((g,mid(g),y+7,1)); return put(O,L_,151)
    if k==536:
        L_=[]
        for t,cx,c in(('저장',3,167),('끝내기',13,183)):
            gs=[glyph(z,7) for z in t]; h=sum(map(len,gs)); gap=2 if len(gs)==3 else 3; y=8+(32-h-gap*(len(gs)-1))//2
            for g in gs: L_.append((g,cx+(8-len(g[0]))//2,y,c)); y+=len(g)+gap
        return put(O,L_,151)
    t,f={534:('시스템',9),537:('네',14),538:('아니요',9)}[k]; gs=[glyph(z,f) for z in t]; h=sum(map(len,gs)); gap=1 if len(gs)>1 else 0; y=8+(32-h-gap*(len(gs)-1))//2; y0=y; end=y+h+gap*(len(gs)-1); L_=[]
    ramp=[142,141,140,139,138,137,136] if k==534 else [190,189,188,187,186,185,184,1]
    col=lambda q_:ramp[min(len(ramp)-1,(q_-y0)*len(ramp)//(end-y0))]
    for g in gs: L_.append((g,mid(g),y,col)); y+=len(g)+gap
    return put(O,L_,151 if k==534 else 143)
JA=dict(zip(range(1002,1013),('나','이 몸','본인','내','이 사람','지','이놈','미','저','소인','짐')))
def jaching(t,I):
    """자칭 단추 글자(투명 바탕, 채움 1·테두리 5): 원본 글자 범위 가운데"""
    H,W=len(I),len(I[0]); O=[[0]*W for _ in range(H)]; xs=[x for r in I for x,v in enumerate(r) if v]; cx=(W-1)/2 if W==48 else (min(xs)+max(xs))/2
    gs=[None if c==' ' else glyph(c,11) for c in t]; full=glyph(t,11) if ' ' not in t else None
    fo=ImageFont.truetype(GF+F[11][0],12); im=Image.new('1',(80,40)); d=ImageDraw.Draw(im); d.fontmode='1'; d.text((8,8),t,font=fo,fill=1); x0,_,x1,_=im.getbbox(); r0=ImageDraw.Draw(im)
    ref=Image.new('1',(40,40)); e=ImageDraw.Draw(ref); e.fontmode='1'; e.text((8,8),'본',font=fo,fill=1); y0=ref.getbbox()[1]
    dx=round(cx-(x1-x0-1)/2)-x0; Q={(x+dx,y-y0+2) for x in range(80) for y in range(40) if im.getpixel((x,y))}
    for x,y in Q:
        for a in(-1,0,1):
            for b in(-1,0,1): assert 0<=x+a<W and 0<=y+b<H,(t,x,y,W,H); O[y+b][x+a]=5
    for x,y in Q: O[y][x]=1
    return O
if __name__=='__main__':
    import icoview as V,struct
    d=open('work/jp/SCS_M_C1.BIN','rb').read(); P=[((x&31)*255//31,(x>>5&31)*255//31,(x>>10&31)*255//31) for x in struct.unpack_from('<256H',d,0xC50)]
    f=ImageFont.truetype('C:/Windows/Fonts/malgun.ttf',16); g=Image.new('RGB',(1260,960),(0,104,248)); dr=ImageDraw.Draw(g)
    for n,k in enumerate((532,533,534,536,537,538)):
        I=V.get('work/jp/',k)[0]; B=V.get('work/build_before_icons/' if 0 else 'work/build/',k)[0]; O=draw(k,I)
        for j,c in enumerate((I,B,O)): g.paste(V.render(c,P,6).crop((0,0,144,288)),(n*205+20,j*310+25))
        dr.text((n*205+20,4),'%d 원본/지금/고친 안'%k,font=f)
    g.save('미리보기/확인용_고친안/21_석세스아이콘.png')
