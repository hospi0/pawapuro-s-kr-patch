import sys;sys.path[:0]=['tools','work']
from bgset_old import *
from collections import Counter
from PIL import Image,ImageDraw,ImageFont
FD='C:/claude/utils/font/'; BHS=FD+'blackhansans/BlackHanSans-Regular.ttf'
GAL={10:(FD+'Galmuri-v2.40.3/Galmuri11-Condensed.ttf',12),11:(FD+'Galmuri-v2.40.3/Galmuri11.ttf',12),9:(FD+'Galmuri-v2.40.3/Galmuri9.ttf',10),7:(FD+'Galmuri-v2.40.3/Galmuri7.ttf',8)}
N8=[(a,b) for a in(-1,0,1) for b in(-1,0,1) if a or b]
def runs(L): return sum(1 for i,v in enumerate(L) if v and not(i and L[i-1]))
def glyph(ch,W,H,f,top):
    """한 글자를 W×H 로 — 획 사이가 메워지지 않는 문턱값을 글자마다 고름"""
    bb=f.getbbox(ch); g=Image.new('L',(bb[2]-bb[0],top[3]-top[1])); ImageDraw.Draw(g).text((-bb[0],-top[1]),ch,font=f,fill=255)
    w=max(3,round(W)); q=g.resize((w,H),Image.BOX).load(); hi=g.load(); best=None
    R=[runs([hi[x,min(g.height-1,int((y+.5)*g.height/H))]>127 for x in range(g.width)]) for y in range(H)]
    C=[runs([hi[min(g.width-1,int((x+.5)*g.width/w)),y]>127 for y in range(g.height)]) for x in range(w)]
    for th in range(110,206,8):
        M={(x,y) for y in range(H) for x in range(w) if q[x,y]>=th}
        s=sum(abs(runs([(x,y) in M for x in range(w)])-R[y]) for y in range(H))+sum(abs(runs([(x,y) in M for y in range(H)])-C[x]) for x in range(w))+(th-110)/60
        if best is None or s<best[0]: best=(s,M)
    return w,best[1]
def big(t,W,H,maxr=1.0,gap=2):
    f=ImageFont.truetype(BHS,H*12); top=f.getbbox(t); hh=top[3]-top[1]; sp=H*.32
    nat=[(f.getbbox(c)[2]-f.getbbox(c)[0])*H/hh if c!=' ' else None for c in t]
    k=min(maxr,(W-gap*(len(t)-1)-sp*t.count(' '))/sum(n for n in nat if n)); S=set();x=0
    for c,n in zip(t,nat):
        if n is None: x+=round(sp); continue
        w,M=glyph(c,n*k,H,f,top); S|={(x+a,b) for a,b in M}; x+=w+gap
    return x-gap,H,S
GK=["#########....###"]*2+["#########.######","......###.######","......###....###",".....####....###","....####..######","...####...######",".#####.......###","####.........###","##...........###","................"]+["..##############"]*3+[".............###"]*5
def fixed(t,w,H):
    """글자마다 같은 칸(w×H)·같은 그림 — 같은 글자는 어느 단추에서나 똑같다"""
    import gfxlib as X
    S=set(); x=0
    for c in t:
        if c==' ': x+=3; continue
        S|={(x+a,b) for a,b in ({(i,j) for j,r in enumerate(GK) for i,q in enumerate(r) if q=='#'} if c=='격' else X.glyph(c,w,H))}; x+=w+2
    return x-2,H,S
def small(t,size):
    p,s=GAL[size]; f=ImageFont.truetype(p,s); im=Image.new('1',(400,40)); d=ImageDraw.Draw(im); d.fontmode='1'; d.text((4,8),t,font=f,fill=1); bb=im.getbbox(); q=im.load()
    return bb[2]-bb[0],bb[3]-bb[1],{(x-bb[0],y-bb[1]) for y in range(bb[1],bb[3]) for x in range(bb[0],bb[2]) if q[x,y]}
class Pic(Set):
    def __init__(s,*a): super().__init__(*a); s.O=[r[:] for r in s.I]; s.warn=[]
    def near(s,rgb,U): return min(U,key=lambda v:sum((a-b)**2 for a,b in zip(s.P[v],rgb)))
    def ink(s,v,pink=True):
        if not v: return False
        r,g,b=s.P[v]; return (r<50 and g<50 and b<150) or min(r,g,b)>225 or (pink and r>225 and b>150 and g<200)
    def clear(s,box,kind=''):
        x0,y0,x1,y1=box; s.bg={}
        for y in range(y0,y1):
            e=[s.I[y][x] for k in range(3) for x in (x0+k,x1-1-k)]; g=[v for v in e if not s.ink(v,kind!='white')]
            s.bg[y]=max(g,key=lambda v:(g.count(v),-g.index(v))) if len(g)>1 else None
        ok=[y for y in s.bg if s.bg[y] is not None]
        if not ok: s.warn.append((s.f,box,'바탕 못 찾음')); return
        if kind=='pink':      # 바탕은 아래로 갈수록 번호가 커짐 → 그림자 색이 섞인 줄을 거름
            c=999
            for y in sorted(ok,reverse=True): c=s.bg[y]=min(c,s.bg[y])
        for y in range(y0,y1):
            if s.bg[y] is None: s.bg[y]=s.bg[min(ok,key=lambda q:abs(q-y))]
            for x in range(x0,x1): s.O[y][x]=s.bg[y]
    def text(s,box,t,kind,H=0,align='c',size=11,dy=0,maxr=1.0,clear=True,W=None,gap=2):
        x0,y0,x1,y1=box; used=Counter(s.I[y][x] for y in range(y0,y1) for x in range(x0,x1))
        if clear=='투명':
            s.bg={0:0}
            for y in range(y0,y1):
                for x in range(x0,x1): s.O[y][x]=0
        elif clear: s.clear(box,kind)
        U=[v for v in used if v]; w=999
        if kind in('label','navy') or H==0:
            for z in [q for q in(11,10,9,7) if q<=size]:
                w,h,M=small(t,z)
                if w<=x1-x0-2: break
            if z!=size: s.warn.append((s.f,'작은 글꼴로 바꿈',t,z))
        elif isinstance(H,tuple): w,h,M=fixed(t,*H)
        else: w,h,M=big(t,W or x1-x0-4,H,maxr,gap)
        if w>x1-x0-2: s.warn.append((s.f,'폭 넘침',t,w,x1-x0))
        X=x0+1 if align=='l' else x1-w-1 if align=='r' else x0+(x1-x0-w)//2; Y=y0+(y1-y0-h)//2+dy
        M={(x+X,y+Y) for x,y in M}; O={(x+a,y+b) for x,y in M for a,b in N8}-M; B=M|O
        navy=s.near((0,0,96),U); white=s.near((248,248,248),U); put=lambda x,y,c: s.O[y].__setitem__(x,c)
        bgs=set(s.bg.values()) if clear else set()
        if kind=='pink':
            pk=s.near((248,120,224),U);dk=s.near((248,56,168),U);lt=s.near((248,176,248),U)
            for d,c in((2,s.near((248,192,0),U)),(1,s.near((248,144,0),U))):
                for x,y in B:
                    if (x+d,y+d) not in B and y+d<y1 and x+d<x1: put(x+d,y+d,c)
        elif kind!='navy':
            sh=[v for v,c in used.most_common() if v and v not in(navy,white) and v not in bgs and sum(s.P[v])>150 and min(s.P[v])<120]
            if sh and kind=='white':
                for x,y in B:
                    if (x+1,y+1) not in B and y+1<y1 and x+1<x1: put(x+1,y+1,sh[0])
        for x,y in (O if kind!='navy' else ()):
            if x0<=x<x1 and y0-1<=y<y1+1: put(x,y,navy)
        if kind=='gold':
            G=sorted({v for v in U if s.P[v][0]>200 and s.P[v][2]<215 and s.P[v][1]>140},key=lambda v:-sum(s.P[v]))[:6]; rows={y:G[min(len(G)-1,(y-Y)*len(G)//h)] for y in range(Y,Y+h)}
        for x,y in M:
            if kind=='pink':
                u=(x,y-1) not in M;l=(x-1,y) not in M;r=(x+1,y) not in M;d=(x,y+1) not in M
                c=dk if (r or d) and not(u and l) and not(l and r) else white if u else lt if l else pk
            elif kind=='gold': c=rows[y]
            else: c=navy if kind=='navy' else white
            put(x,y,c)
def build():
    R=[]
    a=Pic('SS_MENU0',0,1)
    for c,x in((['대 전','캠프','석세스','데이터 관리'],40),(['페넌트','리그','어레인지','사운드'],136)):
        for i,t in enumerate(c): a.text((x+8,36+32*i+2,x+73,36+32*i+30),t,'pink',*((16,'c',11,-1,1.0,True,63,1) if len(t)>5 else (20,'c',11,-1,1.0,True,61)))
    a.text((184,185,223,200),'파워프로','gold',11,W=35,gap=1,clear='투명'); R.append(a)
    a=Pic('SS_MENU1',0,2)
    for i,t in enumerate(('혼자서','둘이서','관전','옵션')): a.text((74,40+32*i+2,182,40+32*i+30),t,'pink',20,dy=-1)
    global big; b0=big; big=lambda t,W,H,m=1,g=2:fixed(t,16,20)      # 양옆에 «A 타입» 조각이 얹혀 좁게
    a.text((73,170,181,198),'컨트롤러','pink',20,dy=-1); big=b0
    R.append(a)
    a=Pic('SS_PNT1',0,3); a.text((70,43,188,66),'페넌트레이스','pink',16,W=104)
    for x,t in((32,'처음부터'),(96,'이어서'),(160,'데이터 삭제')): a.text((x+3,83,x+62,102),t,'white',12 if ' ' in t else 13,W=57,gap=1)
    R.append(a)
    a=Pic('SS_CMP1',0,4); a.text((83,31,173,57),'캠프','pink',20); a.text((77,72,180,88),'어느 팀으로 연습할까?','label')
    for i in range(14): a.text((17+i%7*32,168+i//7*24,47+i%7*32,176+i//7*24),'어레인지','navy',size=7)
    R.append(a)
    a=Pic('SS_CMP2',0,4); a.text((50,41,202,58),'연습 메뉴를 고르세요','label')
    for x,y,t in((48,64,'타격 연습'),(128,64,'투구 연습'),(48,96,'주루 연습'),(128,96,'수비 연습')): a.text((x+2,y+3,x+77,y+30),t,'gold',(16,20))
    y0_=128
    for x,t in((48,'공격'),(128,'수비')):
        a.clear((x+2,129,x+77,158)); 
        for bx,tt,H in (((x+4,130,x+38,144),'종합',0),((x+4,144,x+38,158),t,0),((x+40,y0_+3,x+76,y0_+30),'연습',(16,20))): a.text(bx,tt,'gold',H,clear=False,W=bx[2]-bx[0]-4)
    for x,t in((48,'게임 설정'),(128,'옵션')): a.text((x+2,163,x+77,190),t,'white',16,W=66)
    R.append(a)
    a=Pic('SS_LEG4',0,5); a.text((91,25,165,46),'이름 입력','pink',15,W=68); a.text((34,72,98,90),'엔트리 No.','label',align='r'); a.text((106,72,226,90),'님, 이름을 입력하세요','label',align='l')
    for x in(24,96,168):
        for y in(109,149): a.text((x+3,y,x+34,y+10),'엔트리','label',size=7,align='l')
    a.text((171,183,229,201),'입력 끝','label'); R.append(a)
    a=Pic('SS_LEG6',0,7); a.text((83,55,173,81),'게임 설정','pink',20,W=80); a.text((58,106,102,118),'경기 수','label'); a.text((138,106,186,118),'대전 수','label',align='l')
    a.text((138,122,152,134),'총','label',align='l'); a.text((172,122,195,134),'경기','label',align='r'); a.text((155,146,196,158),'다음','label'); R.append(a)
    a=Pic('SS_MENU3',0,12); a.text((83,39,173,65),'게임 설정','pink',20,W=80)
    for y,t in((96,'이닝'),(112,'콜드'),(128,'바람'),(144,'에러')): a.text((58,y+1,103,y+15),t,'label')
    for y,t in((96,'회'),(112,'점')): a.text((172,y+1,196,y+15),t,'label')
    a.text((155,170,196,182),'다음','label'); R.append(a)
    a=Pic('SS_SDSEL',0,20); a.text((70,43,186,69),'사운드 설정','pink',20,W=104)
    for y,t in((88,'사운드'),(104,'실황'),(120,'장내 방송'),(136,'심판')): a.text((57,y+1,103,y+15),t,'label',size=9 if ' ' in t else 11)
    a.text((147,162,188,174),'돌아가기','label',size=9); R.append(a)
    return R
if __name__=='__main__':
    R=build(); lab=ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',20)
    for a in R:
        for w in a.warn[:4]: print(w)
    for p in range(0,len(R),3):
        im=Image.new('RGB',(1564,3*750),(30,30,30)); d=ImageDraw.Draw(im)
        for i,a in enumerate(R[p:p+3]):
            d.text((6,i*750),a.f+' 원본',font=lab,fill=(255,255,255)); d.text((790,i*750),'한글',font=lab,fill=(255,255,255))
            im.paste(a.img(3,(0,8,256,248)),(4,i*750+27)); im.paste(a.img(3,(0,8,256,248),a.O),(788,i*750+27))
        im.save('미리보기/메뉴_%d.png'%(p//3+1))
