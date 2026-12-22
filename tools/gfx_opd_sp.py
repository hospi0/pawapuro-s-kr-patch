# -*- coding: utf-8 -*-
"""조각 묶음 가운데 따로 그리는 것"""
from PIL import Image,ImageDraw,ImageFont
import opdlib as L,gfxlib as X
FT=X.FD+'blackhansans/BlackHanSans-Regular.ttf'
def aa(t,w,h,sc=4):
    """글자 하나를 w×h 에 꽉 채운 부드러운 덮임 0~1"""
    f=ImageFont.truetype(FT,h*sc*2); b=f.getbbox(t); im=Image.new('L',(b[2]-b[0],b[3]-b[1])); ImageDraw.Draw(im).text((-b[0],-b[1]),t,font=f,fill=255)
    return im.resize((w,h),Image.LANCZOS)
def jikkyo(C):      # 2100 붉은 판 검은 글자
    f,c,A=L.cv(2100); P=L.pal(L.file(f)[0],next(a[2] for l in A for a in l if a)); O=[r[:] for r in C]; use=sorted({v for l in C for v in l if v},key=lambda v:P[v][0])
    red=max(use,key=lambda v:sum(l.count(v) for l in C)); full=P[red][0]
    for t,x0 in(('실',7),('황',112)):
        im=aa(t,49,46).load(); X0=x0+4; ys=[y for y in range(len(C)) if C[y][x0+3]]; y0=min(ys)+3
        for y in ys:
            for x in range(x0,x0+57):
                if C[y][x]==0: continue
                k=im[x-X0,y-y0]/255 if 0<=x-X0<49 and 0<=y-y0<46 else 0
                O[y][x]=red if k<.04 else min(use,key=lambda v:abs(P[v][0]-full*(1-k))+(P[v][1]+P[v][2]))
    return O

def goje(C):        # 1468 高/低 막대
    O=[r[:] for r in C]
    for t,a,b in(('고',2,15),('저',64,80)):
        col=[next((v for v in C[y][1:14] if v not in(0,13,15,1)),1) for y in range(len(C))]
        for y in range(a,b):
            for x in range(0,15):
                O[y][x]=0 if x<8 or y<7 or y>74 else 1 if x==8 or y==7 else C[y][16]
                if x==8 and y==7: O[y][x]=1
        w,h,m=X.small(t,11); M={(p+2,q+a+2) for p,q in m}
        for x,y in M:
            for i,j in X.N8: O[y+j][x+i]=13 if a<9 else 15
        for x,y in M: O[y][x]=col[y] if col[y] else 1
    return O
def quad(im,Q,W,H,S):
    """글자 그림을 네 점(왼위·오른위·오른아래·왼아래) 안으로 투시 변환"""
    import numpy as np
    w,h=im.size; src=[(0,0),(w,0),(w,h),(0,h)]; A=[];B=[]
    for (x,y),(u,v) in zip([(a*S,b*S) for a,b in Q],src):
        A+=[[x,y,1,0,0,0,-u*x,-u*y],[0,0,0,x,y,1,-v*x,-v*y]]; B+=[u,v]
    return im.transform((W*S,H*S),Image.PERSPECTIVE,tuple(np.linalg.solve(np.array(A,float),np.array(B,float))),Image.BICUBIC)
def word(t,gap=0):
    f=ImageFont.truetype(FT,200); G=[]
    for c in t:
        b=f.getbbox(c); im=Image.new('L',(b[2]-b[0],b[3]-b[1])); ImageDraw.Draw(im).text((-b[0],-b[1]),c,font=f,fill=255); G.append(im.resize((170,200),Image.LANCZOS))
    im=Image.new('L',(len(t)*(170+gap)-gap,200))
    for i,g in enumerate(G): im.paste(g,(i*(170+gap),0))
    return im
def logo(j,spec):
    def fn(C):
        import numpy as np
        from PIL import ImageFilter
        f,c,A=L.cv(j); P=L.pal(L.file(f)[0],next(a[2] for l in A for a in l if a)); H,W=len(C),len(C[0]); S=4
        O=np.array(C); img=np.array([[P[v] for v in l] for l in C]).astype(int)
        r,g,b=img[...,0],img[...,1],img[...,2]; kx0,ky0,kx1,ky1=spec['zone']
        yy,xx=np.mgrid[0:H,0:W]; gray=(abs(r-g)<30)&(abs(b-r)<40)&(r>150)
        z=(xx>=kx0)&(xx<kx1)&(yy>=ky0)&(yy<ky1)&(O>0)&~gray
        for a in spec.get('keep',[]): z&=~((xx>=a[0])&(xx<a[2])&(yy>=a[1])&(yy<a[3]))
        a=spec['zone2']; z|=(xx>=a[0])&(xx<a[2])&(yy>=a[1])&(yy<a[3])&(O>0)&~gray
        base=np.zeros((H,W,4),np.uint8); m=(O>0)&~z; base[m]=np.dstack([img,np.full((H,W),255)])[m]
        cv=Image.fromarray(base,'RGBA').resize((W*S,H*S),0)
        d=ImageDraw.Draw(cv)
        for poly in spec.get('white',[]): d.polygon([(x*S,y*S) for x,y in poly],fill=(248,248,248,255))
        def dil(mk,n): return mk.filter(ImageFilter.MaxFilter(2*n+1))
        for t,Q,top,bot,edge,ew,shc,sho in spec['words']:
            mk=quad(word(t,spec.get('gap',10)),Q,W,H,S); e=dil(mk,int(ew*S)); 
            if shc:
                sm=Image.new('L',e.size); 
                for k in range(1,int(sho*S)+1): sm.paste(255,(k,k),e)
                cv.paste(Image.new('RGBA',cv.size,shc+(255,)),(0,0),sm)
            cv.paste(Image.new('RGBA',cv.size,edge+(255,)),(0,0),e)
            y0=min(q[1] for q in Q)*S; y1=max(q[1] for q in Q)*S; G=Image.new('RGBA',cv.size); gd=ImageDraw.Draw(G)
            for y in range(cv.size[1]):
                k=max(0,min(1,(y-y0)/(y1-y0))); gd.line([(0,y),(cv.size[0],y)],fill=tuple(int(a+(b_-a)*k) for a,b_ in zip(top,bot))+(255,))
            cv.paste(G,(0,0),mk)
        for a in spec.get('top',[]):      # 맨 위에 그대로 얹을 원본 부분(S)
            part=np.zeros((H,W,4),np.uint8); m=(xx>=a[0])&(xx<a[2])&(yy>=a[1])&(yy<a[3])&(O>0)&(b>r+15); part[m]=np.dstack([img,np.full((H,W),255)])[m]
            p2=Image.fromarray(part,'RGBA').resize(cv.size,0); cv.alpha_composite(p2)
        a=np.array(cv).astype(float); al=a[...,3:]/255; pm=(a[...,:3]*al).reshape(H,S,W,S,3).mean((1,3)); aa_=al.reshape(H,S,W,S).mean((1,3)); use=sorted({v for l in C for v in l if v}); U=np.array([P[v] for v in use])
        R=[[0]*W for _ in range(H)]
        for y in range(H):
            for x in range(W):
                if aa_[y,x]<.5: continue
                q=pm[y,x]/aa_[y,x]; R[y][x]=use[int(((U-q)**2).sum(1).argmin())]
        return [[R[y][x] if A[y][x] else 0 for x in range(W)] for y in range(H)]
    return fn
NAVY=(56,80,144); RED=(200,40,16); YE=((255,240,60),(248,100,0)); PK=((232,120,208),(208,0,104)); YL=(248,232,72); GO=((255,236,40),(216,160,0)); BR=(112,80,0)
L22=dict(zone=(8,13,172,82),zone2=(8,36,75,78),keep=[(0,0,20,34),(56,0,70,17),(160,60,176,96)],top=[(127,55,153,90)],white=[[(20,24),(66,14),(100,15),(150,18),(163,11),(158,24),(150,60),(60,66),(24,44)]],words=[
 ('프로야구',[(66,22),(162,22),(158,68),(74,72)],*YE,RED,2,NAVY,3),
 ('파워풀',[(20,42),(70,38),(68,64),(15,68)],*PK,YL,1.6,NAVY,3),
 ('실황',[(25,18),(57,15),(58,33),(27,36)],*GO,BR,1.2,None,0)])
L21=dict(zone=(3,6,140,68),zone2=(0,28,60,66),keep=[(0,0,12,30),(44,0,70,10)],white=[[(12,18),(48,8),(80,7),(125,10),(134,4),(130,16),(124,50),(50,58),(16,36)]],words=[
 ('프로야구',[(50,15),(133,15),(129,56),(58,60)],*YE,RED,2,NAVY,3),
 ('파워풀',[(12,33),(55,29),(53,53),(7,57)],*PK,YL,1.6,NAVY,3),
 ('실황',[(14,10),(43,7),(44,24),(16,27)],*GO,BR,1.1,None,0)])
SP={2100:jikkyo,1468:goje,2121:logo(2121,L21),2122:logo(2122,L22)}

def plate(C):
    """번호 단추 아래 «어레인지» 띠(16~22줄)를 통째로 비우고 다시 쓴다"""
    import gfxlib as X
    O=[r[:] for r in C]; w,h,S=X.small('어레인지',7); x0=1+(30-w)//2; assert w<=30 and h<=7,(w,h)
    for y in range(16,23):
        for x in range(1,31): O[y][x]=C[17][1]
    for x,y in S: O[16+(7-h)//2+y][x0+x]=2
    return O
for _r in ((102,116),(117,131),(2539,2553)):
    for _j in range(*_r): SP[_j]=plate
def typ(C):
    """A/B 타입 표시: 글자판을 같은 줄 둘 빼서 줄이고 아래 7줄에 «타입»"""
    import gfxlib as X
    cut=(3,7) if C[0][3]==0 else (5,7); R=[r for y,r in enumerate(C[:10]) if y not in cut]; O=[r[:] for r in R]+[[0]*16 for _ in range(8)]
    T={(x,y+9) for y,r in enumerate(("####.#...##..#","#....#..#..#.#","#....#...##..#","####.##..#...#","#....#...#####","#....#...#...#","####.#...#####")) for x,c in enumerate(r) if c=='#'}
    for x,y in T:
        if (x+1,y) not in T: O[y][x+1]=241
    for x,y in T: O[y][x]=242
    return O
SP[1089]=SP[1090]=typ
