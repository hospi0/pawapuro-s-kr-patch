# -*- coding: utf-8 -*-
"""그림 글자 다시 그리기(색 번호 그대로). 원본 글자의 바탕·테두리·채움·그림자 규칙을 배워 한글로 옮긴다.
 redraw(I,O,box,text,**opt)  I=원본 색 번호 [y][x], O=결과(제자리)
 opt: f='11|10|9|7|B18'(글꼴 강제) al='c|l|r' v=1(세로) dx dy g=좌우 넓힘 한도 bx=바탕을 읽을 열 tex=무늬 주기(가로,세로) keep=1(줄마다 원본 자리) gap ratio"""
from collections import Counter
from PIL import Image,ImageDraw,ImageFont
import functools
FD='C:/claude/utils/font/'; GD=FD+'Galmuri-v2.40.3/'
GAL={11:(GD+'Galmuri11.ttf',12),10:(GD+'Galmuri11-Condensed.ttf',12),9:(GD+'Galmuri9.ttf',10),7:(GD+'Galmuri7.ttf',8)}
N8=[(a,b) for a in(-1,0,1) for b in(-1,0,1) if a or b]; N4=[(0,1),(1,0),(0,-1),(-1,0)]
SH=[(1,1),(1,0),(0,1),(2,2),(2,1),(1,2)]
def _runs(L): return sum(1 for i,v in enumerate(L) if v and not(i and L[i-1]))
@functools.lru_cache(None)
def bfont(h): return ImageFont.truetype(FD+'blackhansans/BlackHanSans-Regular.ttf',h)
@functools.lru_cache(None)
def glyph(ch,w,H):
    f=bfont(H*12); top=f.getbbox('가나다'); bb=f.getbbox(ch); g=Image.new('L',(max(1,bb[2]-bb[0]),top[3]-top[1])); ImageDraw.Draw(g).text((-bb[0],-top[1]),ch,font=f,fill=255)
    q=g.resize((w,H),Image.BOX).load(); hi=g.load(); best=None
    R=[_runs([hi[x,min(g.height-1,int((y+.5)*g.height/H))]>127 for x in range(0,g.width,2)]) for y in range(H)]
    C=[_runs([hi[min(g.width-1,int((x+.5)*g.width/w)),y]>127 for y in range(0,g.height,2)]) for x in range(w)]
    for th in range(110,206,8):
        M={(x,y) for y in range(H) for x in range(w) if q[x,y]>=th}
        s=sum(abs(_runs([(x,y) in M for x in range(w)])-R[y]) for y in range(H))+sum(abs(_runs([(x,y) in M for y in range(H)])-C[x]) for x in range(w))+(th-110)/60
        if best is None or s<best[0]: best=(s,M)
    return best[1]
def big(t,W,H,maxr=1.0,gap=2):
    f=bfont(H*12); top=f.getbbox('가나다'); hh=top[3]-top[1]; sp=H*.32
    nat=[(f.getbbox(c)[2]-f.getbbox(c)[0])*H/hh if c!=' ' else None for c in t]
    k=min(maxr,(W-gap*(len(t)-1)-sp*t.count(' '))/sum(n for n in nat if n)); S=set();x=0
    for c,n in zip(t,nat):
        if n is None: x+=round(sp); continue
        w=max(3,round(n*k)); S|={(x+a,b) for a,b in glyph(c,w,H)}; x+=w+gap
    return x-gap,H,S,k
@functools.lru_cache(None)
def small(t,size,gap=0,sp=0):
    p,s=GAL[size]; f=ImageFont.truetype(p,s); im=Image.new('1',(700,40)); d=ImageDraw.Draw(im); d.fontmode='1'
    if sp:
        x=4
        for w in t.split(' '): d.text((x,8),w,font=f,fill=1); x+=round(f.getlength(w))+sp
    elif not gap: d.text((4,8),t,font=f,fill=1)
    else:
        x=4
        for c in t: d.text((x,8),c,font=f,fill=1); x+=round(f.getlength(c))+gap
    bb=im.getbbox(); q=im.load()
    return bb[2]-bb[0],bb[3]-bb[1],frozenset((x-bb[0],y-bb[1]) for y in range(bb[1],bb[3]) for x in range(bb[0],bb[2]) if q[x,y])
class An: pass
def outline(at,x0,y0,x1,y1,cand,ex=()):
    """글자를 둘러싼 테두리 색 찾기 → (안에 갇힌 화소 수, 색, 갇힌 화소)"""
    best=(0,None,set())
    for o in cand:
        if o in ex: continue
        st=[(x,y) for x in range(x0-1,x1+1) for y in(y0-1,y1)]+[(x,y) for x in(x0-1,x1) for y in range(y0,y1)]; seen=set(st)
        while st:
            x,y=st.pop()
            for dx,dy in N4:
                q=(x+dx,y+dy)
                if x0<=q[0]<x1 and y0<=q[1]<y1 and q not in seen and at(*q)!=o: seen.add(q); st.append(q)
        e={(x,y) for x in range(x0,x1) for y in range(y0,y1) if (x,y) not in seen and at(x,y)!=o}
        if len(e)>best[0]: best=(len(e),o,e)
    return best
def analyze(I,box,bx=None,tex=None,bgv=None,fo=None,ban=(),fc=None):
    ban=set(ban)|({fo} if fo is not None else set())
    H,W=len(I),len(I[0]); x0,y0,x1,y1=box; a=An(); at=lambda x,y:I[y][x] if 0<=x<W and 0<=y<H else -1
    Y0,Y1=max(0,y0-3),min(H,y1+3); bg={}
    if bgv is not None:
        for y in range(Y0,Y1): bg[y]=bgv[y] if isinstance(bgv,(list,tuple)) else bgv
    elif tex:
        ring=Counter(at(x,y) for y in range(y0,y1) for x in [*range(x0-4,x0),*range(x1,x1+4)]); ok={c for c,n in ring.items() if c>=0 and n>=2}; cand=[]
        for px,py in ([tex] if isinstance(tex,tuple) else [(2,2),(4,4),(8,8),(16,8),(16,16),(32,16),(32,32)]):
            T={}
            for y in range(max(0,y0-4),min(H,y1+4)):
                for x in range(max(0,x0-4),min(W,x1+4)):
                    if I[y][x] in ok: T.setdefault((x%px,y%py),Counter())[I[y][x]]+=1
            q=sum(c.most_common(1)[0][1] for c in T.values())/max(1,sum(sum(c.values()) for c in T.values())); cand.append((q-(1 if len(T)<px*py else 0),-px*py,(px,py),T))
        m=max(c[0] for c in cand); _,_,tex,T=max((c for c in cand if c[0]>=m-.04),key=lambda c:c[1])
        for i in range(tex[0]):
            for j in range(tex[1]): T.setdefault((i,j),Counter({ring.most_common(1)[0][0]:1}))
    elif bx is not None:
        if bx<0:      # 알아서: 테두리색이 가장 적고 색이 가장 부드럽게 바뀌는 열
            bx=min(range(x0-1,x1+1),key=lambda x:(sum(10*(at(x,y) in ban)+(abs(at(x,y)-at(x,y+1))>1)*3 for y in range(y0,y1)),abs(x-x0)))
        rc={y:Counter(I[y]) for y in range(Y0,Y1)}; ok=[y for y in range(Y0,Y1) if at(bx,y) not in ban]
        for y in range(Y0,Y1): bg[y]=at(bx,min(ok,key=lambda q:abs(q-y)))
    else:
        rc={y:Counter(at(x,y) for x in range(x0,x1)) for y in range(Y0,Y1)}; per=Counter([at(x,y) for x in range(x0,x1) for y in(y0,y1-1)]+[at(x,y) for y in range(y0,y1) for x in(x0,x1-1)]); np_=sum(per.values())
        inkc={c for c in {c for y in range(y0,y1) for c in rc[y]} if sum(c in rc[y] for y in range(y0,y1))>.5*(y1-y0) and per[c]<.25*np_ and c!=per.most_common(1)[0][0]}
        allc=Counter(at(x,y) for x in range(x0,x1) for y in range(y0,y1)); n0,o0,e0=outline(at,x0,y0,x1,y1,[c for c,_ in allc.most_common(6)],{c for c in allc if per[c]>.35*np_})
        if n0>=12:
            inkc.add(o0); ec=Counter(at(*q) for q in e0); inkc|={c for c,n in ec.items() if n>=.85*allc[c] and per[c]<.15*np_}
        o1=o0 if n0>=12 else None
        os_=ban|({o1} if o1 is not None else set()); hard=set()
        if os_:
            if n0>=12: hard|={c for c,n in ec.items() if n>=.85*allc[c] and per[c]<.15*np_ and allc[c]>=8}
            near=Counter(); 
            for y in range(y0,y1):
                for x in range(x0,x1):
                    if any(at(x-i,y-j) in os_ for i,j in((1,1),(0,1),(1,0))): near[at(x,y)]+=1
            hard|={c for c,n in allc.items() if n>=8 and c not in os_ and near[c]>=.93*n}       # 테두리 오른쪽·아래에만 붙어 있는 색 = 그림자
            if hard>=set(allc)-os_: hard=set()
        # 바탕 = 줄마다 한 색. 색 번호가 이웃한 색으로만 천천히 바뀌는 길을 고른다(비터비)
        bw=x1-x0; prev={}; back=[]
        for y in range(Y0,Y1):
            inb=y0<=y<y1; cur={}; bk={}; cand=[c for c in {c for q in range(y-2,y+3) for c in rc.get(q,())} if c>=0 and c not in ban and c!=o1 and c not in hard] or [c for c in rc[y] if c>=0]
            for c in cand:
                e=1.2*rc[y][c]/bw+.35*sum(at(x,y)==c for x in(x0,x0+1,x1-2,x1-1)); 
                if c in inkc: e-=1.6
                if not inb: e*=.4
                if prev:
                    q,pv=max(((v-(0 if k==c else .12 if abs(k-c)==1 else .5 if abs(k-c)<=4 else 1.5 if inb else .6),k) for k,v in prev.items()),key=lambda z:(z[0],-abs(z[1]-c)))
                else: q,pv=0,None
                cur[c]=q+e; bk[c]=pv
            if cur: back.append((y,bk)); prev=cur
        c=max(prev,key=prev.get)
        for y,bk in reversed(back): bg[y]=c; c=bk[c]
    B=(lambda x,y:T[x%tex[0],y%tex[1]].most_common(1)[0][0]) if tex else (lambda x,y:bg.get(y,bg[min(bg,key=lambda q:abs(q-y))]))
    ink={(x,y) for y in range(y0,y1) for x in range(x0,x1) if I[y][x]!=B(x,y)}
    if tex:
        ink={(x,y) for x,y in ink if I[y][x] not in ok}
    a.B=B; a.ink=ink; C=Counter(I[y][x] for x,y in ink); best=(0,None,set())
    for o in ([fo] if fo is not None and fo>=0 else [q for q,_ in C.most_common(5)]):
        seen=set(); st=[(x,y) for x in range(x0-1,x1+1) for y in(y0-1,y1)]+[(x,y) for x in(x0-1,x1) for y in range(y0,y1)]; seen|=set(st)
        while st:
            x,y=st.pop()
            for dx,dy in N4:
                q=(x+dx,y+dy)
                if x0<=q[0]<x1 and y0<=q[1]<y1 and q not in seen and I[q[1]][q[0]]!=o: seen.add(q); st.append(q)
        e={p for p in ink if p not in seen and I[p[1]][p[0]]!=o}
        if len(e)>best[0]: best=(len(e),o,e)
    if fo==-1: best=(0,None,set())
    n,o,F=best; a.o=None
    if fo is not None and fo>=0 and n<.12*len(ink):      # 테두리색을 지정했는데 갇힌 화소가 적으면: 그 색이 아닌 글자 화소를 채움으로
        F={p for p in ink if I[p[1]][p[0]]!=fo and any((p[0]+i,p[1]+j) in ink and I[p[1]+j][p[0]+i]==fo for i,j in N8)}; o=fo; n=len(ink)
    if ink and n>=.12*len(ink): a.o=o; Oset={p for p in ink if I[p[1]][p[0]]==o and any((p[0]+i,p[1]+j) in F for i,j in N8)}; body=F|{p for p in ink if I[p[1]][p[0]]==o}
    else:
        m=fc if fc is not None else C.most_common(1)[0][0] if C else 0; F={p for p in ink if I[p[1]][p[0]]==m}; body=F
    a.F=F; a.body=body
    k8=[any(q not in body for q in [(x+i,y+j)]) for x,y in F for i,j in((1,1),(1,-1),(-1,1),(-1,-1)) if (x+i,y) not in F and (x,y+j) not in F]
    a.diag=(sum(k8)/len(k8)<.5) if k8 else True
    m={}
    for y in range(Y0,Y1):
        for x in range(x0-2,x1+3):
            if (x,y) in body or not(0<=x<W): continue
            k=tuple((x-i,y-j) in body for i,j in SH)
            if any(k): m.setdefault(k,Counter())['bg' if I[y][x]==B(x,y) or (x,y) not in ink else I[y][x]]+=1
    a.sh={k:c.most_common(1)[0][0] for k,c in m.items() if sum(c.values())>=3}
    return a
def rows(P,n):
    if not P: return None
    ys=sorted({y for x,y in P}); seg=[]
    for y in ys:
        if seg and y<=seg[-1][1]+1: seg[-1][1]=y
        else: seg.append([y,y])
    seg=[s for s in seg if s[1]-s[0]>=3]
    if len(seg)==n: return seg
    a,b=ys[0],ys[-1]+1; return [[a+(b-a)*i//n,a+(b-a)*(i+1)//n-1] for i in range(n)]
def redraw(I,O,box,text,f=None,al='c',v=0,dx=0,dy=0,g=40,bx=None,tex=None,keep=1,gap=None,ratio=1.0,name='',warn=None,bgv=None,clear=1,cx=None,clip=None,solid=0,o=None,ban=(),fc=None,nb=0,sh=1,fm=None):
    if nb: ban=()
    H,W=len(I),len(I[0]); x0,y0,x1,y1=box; a=analyze(I,box,bx,tex,bgv,o,ban,fc); a.sh=a.sh if sh else {}; warn=warn if warn is not None else []
    if not a.F: warn.append((name,box,text,'글자 못 찾음')); return a
    if clear:
        S=set(a.ink); st=list(S); sc={c for c in a.sh.values() if c!='bg'}
        while st:
            x,y=st.pop()
            for i,j in N8:
                q=(x+i,y+j)
                if q not in S and x0-2<=q[0]<x1+2 and y0-2<=q[1]<y1+2 and 0<=q[0]<W and 0<=q[1]<H and I[q[1]][q[0]] in sc and I[q[1]][q[0]]!=a.B(*q): S.add(q); st.append(q)
        for x,y in S: O[y][x]=a.B(x,y)
    if not text: return a
    text=text.replace('・','·')
    L=text.split('|'); seg=rows(a.F,len(L)); s0=seg; pad=1 if a.o is not None and not solid else 0
    free=lambda x:0<=x<W and sum(I[y][x]==a.B(x,y) for y in range(y0,y1))>=(y1-y0)-1
    l,r=x0,x1
    while x0-l<g and free(l-1): l-=1
    while r-x1<g and free(r): r+=1
    if g and l<x0: l=min(x0,l+1)
    if g and r>x1: r=max(x1,r-1)
    if clip: l,r=clip
    sm=s0
    # 채움 규칙: 줄(높이) 또는 이웃 모양 가운데 원본을 더 잘 설명하는 쪽
    rm,cm=Counter(),{}; RM={}
    for sa,sb in seg:
        for x,y in a.F:
            if sa<=y<=sb:
                c=I[y][x]; RM.setdefault(round((y-sa)*15/max(1,sb-sa)),Counter())[c]+=1
                cm.setdefault(tuple((x+i,y+j) in a.F for i,j in N4),Counter())[c]+=1
    ra=sum(c.most_common(1)[0][1] for c in RM.values()); ca=sum(c.most_common(1)[0][1] for c in cm.values())
    main=Counter(I[y][x] for x,y in a.F).most_common(1)[0][0]; ALL=set()
    for t,(sa,sb) in zip(L,seg):
        t=t.strip() if al!='l' else t
        if not t: continue
        h=sb-sa+1; av=r-l-2*pad; row=[x for x,y in a.F if sa<=y<=sb] or [x for x,y in a.F]; c0=(min(row)+max(row)+1)/2 if cx is None else cx; z=None
        if v:
            ch=[c for c in t if c!=' ']; n=len(ch); hh=max(5,min((h-(n-1)*2)//n,x1-x0)) if not(f and f[0]!='B') else 0
            M=set(); y=sa
            for i,c in enumerate(ch):
                if f and f[0]!='B' or hh<12:
                    sz=int(f) if f and f[0]!='B' else (11 if h>=12*n and x1-x0>=12 else 9 if h>=10*n else 7)
                    w1,h1,m=small(c,sz)
                else: w1,h1,m,_=big(c,min(x1-x0-2*pad,hh*1.05),hh)
                yy=round(sa+(h*(i+.5))/n-h1/2); M|={(round(c0-w1/2)+p,yy+q) for p,q in m}
            M={(p+dx,q+dy) for p,q in M}
        else:
            if f and f[0]=='B': z=('B',int(f[1:]))
            elif f: z=('G',int(f))
            elif h>=15: z=('B',h)
            else: z=('G',11 if h>=10 else 9 if h>=9 else 7)
            if z[0]=='B':
                gp=gap if gap is not None else (2 if z[1]>=15 else 1); w,h1,m,k=big(t,av,z[1],ratio,gp)
                if k<.62: warn.append((name,box,t,'좁아짐 %.2f'%k,av))
            else:
                for s in [q for q in(11,10,9,7) if q<=z[1]]:
                    w,h1,m=small(t,s,gap or 0)
                    if w<=av: break
                    if ' ' in t:
                        for sp in(3,2,1):
                            w,h1,m=small(t,s,0,sp)
                            if w<=av: break
                        if w<=av: break
                if w>av: warn.append((name,box,t,'폭 넘침',w,av))
                elif s!=z[1] and not f and s<9: warn.append((name,box,t,'작은 글꼴',z[1],s))
            X=l+pad if al=='l' and keep==2 else min(row) if al=='l' else max(row)+1-w if al=='r' else round(c0-w/2)
            X=l+pad-1 if w>av else max(l+pad,min(X,r-pad-w)); Y=sa+round((h-h1)/2); Y=max(0+pad,min(Y,H-pad-h1)); M={(p+X+dx,q+Y+dy) for p,q in m}
        ALL|=M
        for x,y in M:
            if not(0<=x<W and 0<=y<H): continue
            if ca>ra*1.03: c=cm.get(tuple((x+i,y+j) in M for i,j in N4)); c=c.most_common(1)[0][0] if c else main
            else: q=max(0,min(15,round((y-sa)*15/max(1,sb-sa)))); c=RM[min(RM,key=lambda k:abs(k-q))].most_common(1)[0][0]
            O[y][x]=c if fm is None else fm
    body=set(ALL)
    if solid:
        for x,y in ALL: O[y][x]=a.o if a.o is not None else main
        a.new=ALL; return a
    if a.o is not None:
        for x,y in ALL:
            for i,j in (N8 if a.diag else N4):
                q=(x+i,y+j)
                if q not in ALL and 0<=q[0]<W and 0<=q[1]<H: O[q[1]][q[0]]=a.o; body.add(q)
    done=set()
    for x,y in body:
        for i,j in SH:
            q=(x+i,y+j)
            if q in body or q in done or not(0<=q[0]<W and 0<=q[1]<H): continue
            done.add(q); c=a.sh.get(tuple((q[0]-i2,q[1]-j2) in body for i2,j2 in SH),'bg')
            if c!='bg' and O[q[1]][q[0]]==a.B(*q): O[q[1]][q[0]]=c
    a.new=body; return a
