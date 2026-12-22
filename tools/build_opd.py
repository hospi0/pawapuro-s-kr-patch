# -*- coding: utf-8 -*-
"""조각 원고(gfx_opd.py) → work/build/*.OPD + 확인 시트 work/ko_*.png"""
import sys,os,re,struct
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT); sys.path[:0]=['tools','work']
import opdlib as L,gfxlib as X,gfx_opd as S,gfx_opd_sp
from collections import defaultdict
RX={}; RF={}
def parse():
    R=defaultdict(list)
    for l in S.T.strip().split('\n'):
        a,t=l.split(':',1); op={}
        rx=None
        if a[0]=='!':      # !번호:조각=x,…  → 조각 가로 자리만 옮기기
            for kv in t.split(','): k,v=kv.split('='); RX.setdefault(int(a[1:]),{})[int(k)]=int(v)
            continue
        if ';' in t:
            t,o=t.rsplit(';',1)
            for kv in o.split():
                k,v=kv.split('='); op[k]=v if k in('f','al') else tuple(map(int,v.split(','))) if k=='clip' else int(v)
        a,_,b=a.partition('@'); a,_,pk=a.partition('#')
        if pk: op['pk']=tuple(map(int,pk.split(',')))
        b=tuple(map(int,b.split(','))) if b else None
        if '-' in a:
            i,j=map(int,a.split('-')); W=['어레인지']*(j-i+1) if t=='%A' else t.split(','); assert len(W)==j-i+1,(l,len(W),j-i+1)
            for k,w in zip(range(i,j+1),W):
                if w!='@': R[k].append((b,w,op))
        else: R[int(a)].append((b,t,op))
    return R
def segs(C,b,gap,ax=0,bg=0):
    x0,y0,x1,y1=b; n=(y1-y0) if ax else (x1-x0); on=[any((C[y0+i][x] if ax else C[y][x0+i])!=bg for (x) in (range(x0,x1) if ax else (0,)) for y in ((0,) if ax else range(y0,y1))) if ax==0 else any(C[y0+i][x]!=bg for x in range(x0,x1)) for i in range(n)]
    if ax==0: on=[any(C[y][x0+i]!=bg for y in range(y0,y1)) for i in range(n)]
    out=[]
    for i,v in enumerate(on):
        if v:
            if out and i-out[-1][1]<=gap: out[-1][1]=i+1
            else: out.append([i,i+1])
    o=y0 if ax else x0
    return [(a+o,b_+o) for a,b_ in out]
SP=dict(gfx_opd_sp.SP); ZERO={*range(2198,2221)}
def geo(j,g,xs=0,rx=None,rf=0):
    """조각 가로 자리 바꾸기: xs 전체 옮김, rx 조각별, rf=1 줄마다 빈틈없이 붙이고 원래 줄 가운데에 둔다(2=세로)"""
    x0=min(r[4] for r in g); g=[list(r) for r in g]
    for k,x in (rx or {}).items(): g[k][4]=x0+x
    if rf==1:
        for y in {r[5]//12 if 0 else r[5] for r in g}:
            l=sorted((r for r in g if r[5]==y),key=lambda r:r[4]); a=l[0][4]; b=max(r[4]+r[2] for r in l); w=sum(r[2] for r in l); x=(a+b-w)//2
            for r in l: r[4]=x; x+=r[2]
    if rf==2:      # 세로 간판: 넓은 조각만 위에서부터 쌓는다
        y=y0=min(r[5] for r in g)
        for r in sorted(g,key=lambda r:(r[4]<x0+30 and j in(2213,2217) or (r[4]<x0+20 and j==2210),r[5])):
            r[4]=x0+(32-r[2])//2
            if r[2]>=24 and r[3]>=16: r[5]=y; y+=r[3]
        for r in g:
            if not(r[2]>=24 and r[3]>=16): r[4]=x0; r[5]=y      # 남는 작은 조각은 비워서 아래에
    for r in g: r[4]+=xs
    return [tuple(r) for r in g]
FW=set(); XS={}
def one(j,L_,warn):
    f,i0,n0=L.K[j][0]; d0,G0=L.file(f); C,A=L.canvas(d0,geo(j,G0[i0],0,RX.get(j,{}),RF.get(j,0))); H,W=len(C),len(C[0]); O=[r[:] for r in C]; PX=[]
    if j in SP: return f,C,A,SP[j](C),PX
    if j in ZERO:      # 큰 간판 글자: 빈 바탕에 새로(채움·테두리 색은 원본에서 배움)
        o0,a0=L.canvas(d0,G0[i0]); an=X.analyze(o0,(0,0,len(o0[0]),len(o0)),bgv=0); from collections import Counter
        o=an.o; main=Counter(o0[y][x] for x,y in an.F).most_common(1)[0][0]; t=L_[0][1]; N=[[0]*W for _ in range(H)]; M=set()
        cov=[(x,y) for y in range(H) for x in range(W) if A[y][x]]; w1=max(x for x,y in cov)+1; h1=sum(r[3] for r in G0[i0] if r[2]>=24 and r[3]>=16)
        if RF[j]==2:
            n=len(t.replace(' ','')); sp=t.count(' '); pit=min(30,(h1-2)/(n+sp*.3)); y=1+(h1-2-pit*(n+sp*.3))/2
            for c in t:
                if c==' ': y+=pit*.3; continue
                gw=min(28 if all(r[2]==32 for r in geo(j,G0[i0],0,{},2) if r[2]>=24 and r[3]>=16) else 20,round(pit*1.05)); gh=round(pit-3); M|={(p+16-gw//2,q+round(y)+1) for p,q in X.glyph(c,gw,gh)}; y+=pit
        else:
            w_,h_,m,k=X.big(t,w1-6,28,1.0,2); M={(p+round(w1/2-w_/2),q+2) for p,q in m}
        for x,y in M:
            for a_,b_ in((1,1),(2,2),(-1,-1),(0,-1),(1,-1),(-1,0),(1,0),(-1,1),(0,1),(2,1),(1,2)):
                if 0<=x+a_<W and 0<=y+b_<H: N[y+b_][x+a_]=o
        for x,y in M:
            if 0<=x<W and 0<=y<H: N[y][x]=main
        sp=sum(N[y][x]>0 and A[y][x] is None for y in range(H) for x in range(W))
        if sp: warn.append((j,t,'조각 밖',sp))
        return f,C,A,N,PX
    for b,t,op in L_:
        op=dict(op); pk=op.pop('pk',None)
        if 'bq' in op: q=L.cv(op.pop('bq'))[1]; op['bgv']=[r[1] for r in q]
        if pk:      # 조각만 골라 그린다: 그 조각들로 된 작은 캔버스에서 그리고 조각 내용으로 돌려준다
            f_,i,n=L.K[j][0]; g=L.file(f_)[1][i]; g2=[g[k] for k in pk]; c,a=L.canvas(L.file(f_)[0],g2); o=[r[:] for r in c]; h,w=len(c),len(c[0]); q=b or (0,0,w,h)
            if sum(v==0 for r in c for v in r)>.35*w*h: op.setdefault('bgv',0); op.setdefault('clip',(0,w))
            X.redraw(c,o,q,t,name=j,warn=warn,**op)
            for y in range(h):
                for x in range(w):
                    if o[y][x]!=c[y][x] and a[y][x]: PX.append((a[y][x][:2],o[y][x]))
            continue
        if op.pop('cell',0):
            if 'bgv' not in op: op['bgv']=0      # 칸을 통째로 비우고 정한 색으로 가운데에
            x0,y0,x1,y1=b; bv=op['bgv']; w,h,m=X.small(t,int(op.get('f',7)),op.get('gap',0)); M={(p+x0+(1 if op.get('al')=='l' else round((x1-x0-w)/2))+op.get('dx',0),q+y0+round((y1-y0-h)/2)+op.get('dy',0)) for p,q in m}
            for y in range(y0,y1):
                for x in range(x0,x1): O[y][x]=bv[y] if isinstance(bv,list) else bv
            for x,y in M:
                for a_,b_ in X.N8:
                    if x0<=x+a_<x1 and y0<=y+b_<y1 and op.get('o',-1)>=0: O[y+b_][x+a_]=op['o']
            for x,y in M:
                if x0<=x<x1 and y0<=y<y1: O[y][x]=op['fm']
            continue
        if 'pt' in op:      # 가로 4칸 되풀이 바탕: 깨끗한 열에서 다시 깔고 글자만 얹는다
            c0=op.pop('pt'); op['clear']=0
            for y in range(b[1]-3,b[3]+3):
                for x in range(b[0],b[2]): O[y][x]=C[y][c0+(x-c0)%4]
        full=b is None; b=b or (0,0,W,H)
        z=sum(C[y][x]==0 for y in range(b[1],b[3]) for x in range(b[0],b[2]))/((b[2]-b[0])*(b[3]-b[1]))
        if z>.35 and 'bgv' not in op and 'bx' not in op:
            op['bgv']=0
            if full: op.setdefault('clip',(0,W))
        LN=t.split('|')
        if op.get('bgv')==0 and full and not op.get('v') and (len(LN)>1 or '/' in t):
            ys=segs(C,b,0,1); ys=[s for s in ys if s[1]-s[0]>=4]
            while len(ys)>len(LN): 
                k=min(range(len(ys)-1),key=lambda i:ys[i+1][0]-ys[i][1]); ys[k:k+2]=[(ys[k][0],ys[k+1][1])]
            if len(ys)!=len(LN): warn.append((j,t,'줄 수 다름',ys)); ys=[(H*i//len(LN),H*(i+1)//len(LN)) for i in range(len(LN))]
            for ln,(a,c) in zip(LN,ys):
                op=dict(op); op['clip']=(0,W) if full else op.get('clip')
                cv_=[x for x in range(W) if all(A[y][x] for y in range(a,c))]
                if cv_ and 'clip' in op and op['clip']==(0,W): op['clip']=(cv_[0],cv_[-1]+1)
                P=ln.split('/'); xs=segs(C,(0,a,W,c),11 if len(P)>1 else 999)
                if len(P)>1 and len(xs)!=len(P): warn.append((j,ln,'토막 수 다름',xs)); xs=[(W*i//len(P),W*(i+1)//len(P)) for i in range(len(P))]
                for p,(l,r) in zip(P,xs):
                    o=dict(op); 
                    if len(P)>1:
                        l1,r1=l,r
                        while l1>0 and all(A[y][l1-1] for y in range(a,c)): l1-=1
                        while r1<W and all(A[y][r1] for y in range(a,c)): r1+=1
                        o['clip']=(l1,r1)
                    X.redraw(C,O,(l,a,r,c),p,name=j,warn=warn,**o)
        else: X.redraw(C,O,b,t,name=j,warn=warn,**op)
    sp=sum(O[y][x]!=C[y][x] and A[y][x] is None for y in range(H) for x in range(W))
    if sp: warn.append((j,'조각 밖으로 나간 화소',sp))
    return f,C,A,O,PX
def work(a):
    j,l,RX_,RF_=a; w=[]; RX.update(RX_); RF.update(RF_); f,C,A,O,PX=one(j,l,w)
    if PX:      # 자리 → (몇 번째 조각, 조각 안 위치)
        f_,i,n=L.K[j][0]; g=L.file(f_)[1][i]; q=[]
        for (o,nb),v in PX:
            k=next(k for k,r in enumerate(g) if r[6]<=o<r[6]+r[7]); q.append((k,o-g[k][6],nb,v))
        PX=q
    return j,(O,PX),w
def relay(a):
    r=relay_(a,0); return r if not r[2][2] else relay_(a,1)
def relay_(a,dd):
    """한 파일의 조각 자료 다시 배정: 제자리에 겹침 없이 쓰고, 다른 문장과 부딪치는 조각만 빈 자리로 옮긴다"""
    f,LS=a; src=open(L.SRC+f,'rb').read(); d=bytearray(src); n,e,p,base=L.opd.head(src); _,G=L.file(f); ref=defaultdict(int); mine=defaultdict(int); WANT=[]; follow=[]
    for i,g in G.items():
        for r in g:
            for o in range(r[6]-base,r[6]-base+r[7],8): ref[o>>3]+=1
    for j,i,(O,PX),fo,xs in LS:
        g0={r[0]:r[4] for r in G[i]}; gy={r[0]:r[5] for r in G[i]}; g=geo(j,G[i],*xs); C,A=L.canvas(src,g); new=bytearray(src)
        if j in ZERO:
            for r in g: new[r[6]:r[6]+r[7]]=bytes(r[7])
            C=[[-1]*len(l) for l in C]
        L.store(new,A,C,O)
        for k,o,nb,v in PX:
            o+=g[k][6]; new[o]=v if nb is None else (new[o]&15|v<<4) if nb else (new[o]&0xF0|v)
        for r in g:
            if r[5]!=gy[r[0]]: struct.pack_into('>h',d,20+r[0]*12+6,r[5])
            if r[4]!=g0[r[0]]: struct.pack_into('>h',d,20+r[0]*12+4,r[4])
            if fo and new[r[6]:r[6]+r[7]]==src[r[6]:r[6]+r[7]]: ref[-1]+=0; follow.append(r); continue      # 안 고친 조각은 다른 묶음이 고친 대로 따라간다
            WANT.append((r[0],r[6]-base,r[7],bytes(new[r[6]:r[6]+r[7]]),j))
            for o in range(r[6]-base,r[6]-base+r[7],8): mine[o>>3]+=1
    claim={}; left=[]; seen=defaultdict(int)
    for w in WANT: seen[w[1],w[3]]+=1
    WANT.sort(key=lambda w:(-w[2],-seen[w[1],w[3]],w[0]))
    first={}; fo_={k for r in follow for k in range(r[6]-base>>3,(r[6]-base+r[7])>>3)}
    for w in WANT:
        r,o,s,b,j=w
        if dd and first.get(b,o)!=o and not any(k in fo_ or ref[k]!=mine[k] for k in range(o>>3,(o+s)>>3)):
            struct.pack_into('>I',d,20+r*12+8,first[b]); 
            for k in range(first[b]>>3,(first[b]+s)>>3): ref[k]+=1; mine[k]+=1
            continue
        if all(claim.get((o+k)>>3,b[k:k+8])==b[k:k+8] for k in range(0,s,8)):
            for k in range(0,s,8): claim[(o+k)>>3]=b[k:k+8]
            first.setdefault(b,o)
        else: left.append(w)
    for k,b in claim.items(): d[base+(k<<3):base+(k<<3)+8]=b
    if left:      # 같은 내용의 다른 조각을 하나로 합쳐 자리를 만든다(글자 묶음이 안 쓰는 조각만)
        TW={r[0] for j,i,*_ in LS for r in G[i]}; H=defaultdict(dict); need=sum(len(b) for b in {w[3] for w in left})*4+4096; got=0
        for i,g in G.items():
            for r in g:
                if r[0] not in TW: H[src[r[6]:r[6]+r[7]]].setdefault(r[6]-base,[]).append(r[0])
        def freeable(o,s,m): return all(ref[k]-mine.get(k,0)==m and k not in claim for k in range(o>>3,(o+s)>>3))
        cl=set(claim)
        for b,os_ in sorted(H.items(),key=lambda t:-len(t[0])*(len(t[1])-1)):
            if len(os_)<2 or got>need: continue
            keep=min(os_); 
            if any(d[base+keep+k]!=b[k] for k in range(len(b))): continue
            for o,rs in os_.items():
                if o==keep or not freeable(o,len(b),len(rs)) or abs(o-keep)<len(b): continue
                for r in rs: struct.pack_into('>I',d,20+r*12+8,keep)
                for k in range(o>>3,(o+len(b))>>3): ref[k]-=len(rs); mine.setdefault(k,0)
                for k in range(keep>>3,(keep+len(b))>>3): ref[k]+=len(rs); claim.setdefault(k,1)
                got+=len(b)
    free=sorted(k for k in mine if mine[k]==ref[k] and k not in claim); FS=set(free); lost=[]; put={}; mv=0
    for r,o,s,b,j in left:
        if b in put: q=put[b]
        else:
            q=None; k=d.find(b,base)
            while k>=0 and ((k-base)%32 or any(t in FS for t in range((k-base)>>3,(k-base+s)>>3))): k=d.find(b,k+1)
            if k>=0: q=k-base
            else:
                run={}; best=None
                for k in sorted(FS,reverse=True): run[k]=run.get(k+1,0)+1
                for k in FS:
                    if k%4==0 and run[k]>=s>>3 and (best is None or run[k]<best[0]): best=(run[k],k)
                if best: q=best[1]<<3
                if q is None: lost.append((j,r,s)); continue
                d[base+q:base+q+s]=b; FS-=set(range(q>>3,(q+s)>>3))
            put[b]=q
        struct.pack_into('>I',d,20+r*12+8,q); mv+=1
        for k in range(q>>3,(q+s)>>3): claim[k]=1
    return f,bytes(d),(mv,len(FS)*8,len(lost),sum(x[2] for x in lost),lost[:200])
FCP=[(0,0,0)]+[((v*67)%200+55,(v*151)%200+55,(v*31)%200+55) for v in range(1,256)]
FC={*range(253,299),1092,1093,*range(2022,2091),*range(1497,1507),2430,*range(532,539)}
def main():
    from concurrent.futures import ProcessPoolExecutor
    R=parse(); FO=set()
    for j in list(SP)+list(RX): R.setdefault(j,[])
    for j,l in R.items():
        if j not in SP and all('pk' in o or 'fw' in o for _,_,o in l): FO.add(j)
        for _,_,o in l:
            o.pop('fw',None)
            if 'xs' in o: XS[j]=o.pop('xs')
            if 'rf' in o: RF[j]=o.pop('rf')
    with ProcessPoolExecutor(10) as ex: RES=list(ex.map(work,[(j,l,{j:RX[j]} if j in RX else {},{j:RF[j]} if j in RF else {}) for j,l in sorted(R.items())],chunksize=8))
    warn=[w for r in RES for w in r[2]]; D={}; per=defaultdict(list); st=[]
    for j,O,_ in RES:
        for f,i,n in L.K[j]: per[f].append((j,i,O,j in FO,(XS.get(j,0),RX.get(j,{}),RF.get(j,0))))
    with ProcessPoolExecutor(10) as ex:
        for f,d,info in ex.map(relay,per.items()):
            D[f]=d; st.append((f,)+info); open('work/build/'+f,'wb').write(d)
    bad=[x for x in st if x[3]]; print('옮긴 조각 합',sum(x[1] for x in st),'최소 남은 칸',min(x[2] for x in st),'자리 부족 파일',len(bad)); 
    from collections import Counter
    for x in bad: print('  부족',x[:5],Counter(q[0] for q in x[5]).most_common(9))
    for w in warn: print(w)
    print('묶음',len(RES),'파일',len(D),'경고',len(warn))
    from oview import sheet
    IT=[]; nz=0; DZ={}
    for j,O,_ in RES:
        f,i,n=L.K[j][0]; g=L.file(f)[1][i]; C,A=L.canvas(L.file(f)[0],g); nd=D[f]; nb=L.opd.head(nd)[3]; g2=[r[:4]+(struct.unpack_from('>h',nd,24+r[0]*12)[0],struct.unpack_from('>h',nd,26+r[0]*12)[0],nb+struct.unpack_from('>I',nd,28+r[0]*12)[0],r[7]) for r in g]; N,A2=L.canvas(nd,g2); dz=sum(p!=q for u,v in zip(N,O[0]) for p,q in zip(u,v)); nz+=dz; d=L.file(f)[0]; DZ[j]=dz
        P_=FCP if j in FC else None; im1,im2=L.image(d,C,A,2,P_),L.image(d,N,A2,2,P_)
        from PIL import Image
        q=Image.new('RGB',(max(im1.width,im2.width),im1.height+im2.height+2),(255,0,0)); q.paste(im1,(0,0)); q.paste(im2,(0,im1.height+2)); IT.append((j,q))
    print('되읽기 다름 화소',nz,sorted(((v,k) for k,v in DZ.items() if v and k not in FO and k not in RX and k not in RF),reverse=True)[:60])
    IT.sort(key=lambda t:(t[1].height,t[0])); p=0; cur=[]; x=y=mh=0
    for j,q in IT:
        if x+q.width>1500: x=0;y+=mh+3;mh=0
        if y+q.height>1400: sheet(cur,'work/ko_%02d.png'%p); p+=1; cur=[]; x=y=mh=0
        cur.append((str(j),q)); x+=max(q.width,len(str(j))*6)+5; mh=max(mh,q.height+10)
    sheet(cur,'work/ko_%02d.png'%p); print('시트',p+1)
if __name__=='__main__': main()
