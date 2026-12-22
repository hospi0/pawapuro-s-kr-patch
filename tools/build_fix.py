# -*- coding: utf-8 -*-
"""고친 안(확인용 01~18) 얹기: work/build_base(첫 그림 빌드 결과를 얼린 바탕) → work/build
 순서: build_opd·build_names·build_bgd·build_bpd·build_misc → work/build 를 work/build_base 로 복사 → 이 파일 → build_cp → check_end → overlay_build
 배경 = fix11.FIX + EXTRA · 작은 조각 = smallopd · 우타/성장 타입/이동일/쿄 = opd_groups 번호 · 타율/HR = BPD · 경기 시작 소개 = TBP"""
import sys,os,json,struct,shutil
from collections import defaultdict,Counter
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT); sys.path[:0]=['tools','work']
BASE,OUT='work/build_base/','work/build/'
import gfxbgd as G,gfxlib as X,opd,opdlib as L,lz,lzpack
def bgds():
    import fix11 as Z,prop5,prop6,prop7,prop8,gfx_special
    from prop4 import cv
    F={k:list(v) for k,v in Z.FIX.items()}
    ar=(('어레인지',9,23,89,'l'),('저장 데이터',9,78,102,'r'))
    for n,g in(('SCS_YSU0#3',prop8.board),('SS_LEG7#0',prop7.leg7),('SS_LEG5#0',prop6.ok),('DAT_NAME#0',gfx_special.inp),('DAT_TRKU#0',gfx_special.inp),('SCS_SEL0#2',gfx_special.inp),('SS_ARG2#1',lambda I,O:prop5.save(I,O,ar))): assert n not in F; F[n]=[g]
    by=defaultdict(dict)
    for n,g in F.items(): f,k=n.split('#'); by[f][int(k)]=g
    bad=0
    for f in sorted(by):
        G.JP='work/jp/'; d,R=G.load(f); D=bytearray(d); G.JP=BASE; b,_=G.load(f); W=[]
        for s in R:
            I=G.canvas(d,s); q=G.Set(); q.__dict__.update(s.__dict__); q.map=[struct.unpack_from('>H',b,s.m+c*2)[0] for c in range(256)]; N=G.canvas(b,q); O=[r[:] for r in N]
            for g in by[f].get(s.k,[]): O=g(I,O)
            if O==N: D[s.m:s.m+512]=b[s.m:s.m+512]; D[s.b:s.b+s.n*s.z]=b[s.b:s.b+s.n*s.z]       # 안 고친 묶음은 바탕 바이트 그대로
            else:
                w=[]; G.put(D,s,I,O,w); W+=w
            q.map=[struct.unpack_from('>H',D,s.m+c*2)[0] for c in range(256)]; m=sum(x!=y for u,v in zip(G.canvas(D,q),O) for x,y in zip(u,v))
            if m: bad+=1; print('★되읽기 다름',f,s.k,m,W)
        assert len(D)==len(d)
        rest=[i for i in range(len(d)) if b[i]!=d[i] and not any(s.m<=i<s.m+512 or s.b<=i<s.b+s.n*s.z for s in R)]; assert not rest,(f,rest[:5])
        open(OUT+f+'.BGD','wb').write(D)
    print('배경 파일',len(by),'고친 묶음',len(F),'되읽기 다름',bad)
def bpds():
    import build_bpd as B,bpd
    from bpsheet import dec
    from prop8 import N8
    b=bpd.load(BASE+'SS_BPD00.BPD'); jp=B.L; B.O.clear()
    for k in range(b[1]):
        q=dec(b,k); p=dec(jp,k)
        if q and q[2]!=p[2]: w,h,v=q[:3]; B.put(k,[list(v[y*w:y*w+w]) for y in range(h)])
    TA='###.#.|#...#.|#...##|#...#.|###.#.|#...#.|#...#.|#...#.|###.#.|....#.|....#.|....#.'
    YU='..##..|.#..#.|.#..#.|..##..|######|.#..#.|......|######|.....#|######|#.....|######'
    H=['#.#']*5+['###']+['#.#']*5; R=['##.']+['#.#']*4+['##.']+['#.#']*5
    ink=lambda r,x,y:{(x+p,y+q) for q,l in enumerate(r) for p,c in enumerate(l) if c=='#'}
    T=ink(TA.split('|'),1,2)|ink(YU.split('|'),7,2); HR=ink(H,1,2)|ink(R,5,2)
    for k,Q in((115,T),(226,T),(116,HR),(231,HR)):
        g=[[0]*16 for _ in range(16)]
        for x,y in N8(Q): 
            if 0<=x<16 and 0<=y<16: g[y][x]=2
        for x,y in Q: g[y][x]=1
        B.put(k,g)
    # 소수점까지 붙은 그림: 227 «율.»(타자 정보 화면이 실제로 쓰는 것) · 235 «율1.00» — 글자만 바꾸고 소수점·숫자는 원본 화소
    for k in(227,235):
        w,h,v=dec(jp,k)[:3]; I=[list(v[y*w:y*w+w]) for y in range(h)]; g=[[0]*w for _ in range(h)]
        if k==235: keep={(x,y):I[y][x] for y in range(h) for x in range(14,w) if I[y][x]}
        else: dot={(x,y) for y in(12,13) for x in(13,14)}; assert all(I[y][x]==1 for x,y in dot); dot={(x+1,y) for x,y in dot}; keep={p:2 for p in N8(dot)}; keep.update({p:1 for p in dot})      # 글자와 안 붙게 1점 오른쪽
        for x,y in N8(T):
            if 0<=y<h: g[y][x]=2
        for (x,y),c in keep.items(): g[y][x]=c
        for x,y in T: g[y][x]=1
        B.put(k,g)
    B.save()
def tbps():
    import tbp,prop8 as P
    d,T,B,R=tbp.load(); new={0:P.dae(),1:P.ann(R[1])[1],**{k:P.stad(k,len(R[k])) for k in P.STAD}}; body=bytearray(); h=bytearray(d[:B]); E=B+struct.unpack_from('>I',d,B-4)[0]; assert d[-8:]==b'\0\0\0\3'+b'\xff'*4; W=[]      # 그림 구역(B~E) 뒤는 그대로 둔다
    for k,r in enumerate(R):
        if k in new:
            v=[c for l in new[k] for c in l]; r2=bytes(v) if k<2 else bytes(v[i]<<4|v[i+1] for i in range(0,len(v),2)); assert len(r2)==len(r) and all(c<(256 if k<2 else 16) for c in v),k; r=r2
        W.append(r); q=lzpack.pack(r); struct.pack_into('>I',h,20+8*k,0x80000000|len(body)); body+=struct.pack('<I',len(q)+4)+q
    o=bytes(h)+bytes(body); assert len(o)<=E,(len(o),E); o+=bytes(E-len(o))+d[E:]; assert len(o)==len(d); open(OUT+'SS_CHGDM.TBP','wb').write(o); assert tbp.load(OUT+'SS_CHGDM.TBP')[3]==W; print('소개 그림',len(new),'· 새 크기',len(h)+len(body),'/',E)
def vacant(D,base,need,claim):          # 어느 조각도 가리키지 않는 연속 자리(32 정렬)
    use=set(claim); size=struct.unpack_from('>I',D,base-4)[0]; run=0
    for q in range(struct.unpack_from('>I',D,16)[0]):
        fl,w,h,_,_,o=struct.unpack_from('>HBBhhI',D,20+q*12); use.update(range(base+(o&~7),base+o+w*h//(2 if fl&0x200 else 1),8))
    a=base
    while a+need<=base+size:
        bad=[p for p in range(a,a+need,8) if p in use]
        if not bad: return a
        a=base+((bad[-1]+8-base+31)&~31)
    return -1
def dedup(D,base,claim,ref):
    n=struct.unpack_from('>I',D,16)[0]; H=defaultdict(lambda:defaultdict(list)); al=defaultdict(set)
    for q in range(n):
        fl,w,h,_,_,o=struct.unpack_from('>HBBhhI',D,20+q*12); s=w*h//(2 if fl&0x200 else 1)
        if not s or not fl&0x2000: continue
        for a in range((base+o)&~7 if 0 else base+(o&~7),base+o+s,8): al[a].add(q)
        H[bytes(D[base+o:base+o+s])][o].append(q)
    for b,os_ in sorted(H.items(),key=lambda t:-len(t[0])):
        if len(os_)<2: continue
        keep=min(os_)
        for o,rs in sorted(os_.items())[1:]:
            A=range(base+o,base+o+len(b),8)
            if o%32 or abs(o-keep)<len(b) or any(al[a]!=set(rs) or a in claim for a in A): continue
            for q in rs: struct.pack_into('>I',D,20+q*12+8,keep)
            for a in range(base+keep,base+keep+len(b),8): claim.setdefault(a,bytes(D[a:a+8])); ref[a]+=len(rs)
            for a in A: ref[a]=0
            return True
    return False
def opds():
    import smallopd as M,prop7,prop8 as P
    BAR=defaultdict(list); J=defaultdict(dict)                                  # 파일 → {묶음 첫 번호: (그림, 원래 자리로 되돌릴까)}
    for i in M.ALL:
        O=M.new(i)
        for t in M.U[i]: J[t[0]][t[1]]=(O,'U%d'%i)
    L.SRC='work/jp/'; L.file.cache_clear()
    for j,t in((466,'우타'),(467,'좌타'),(468,'양타')):
        O=P.cell(t,24,16,10,col=(1,2))
        for f,i,_ in L.K[j]: J[f][i]=(O,j)
    for j in P.GROW:
        O=P.grow(j)[3]
        for f,i,_ in L.K[j]: J[f][i]=(O,j)
    for j in(1673,1676):
        f,i,_=L.K[j][0]; d,g=L.file(f); O=prop7.idong(L.canvas(d,g[i])[0])
        for f,i,_ in L.K[j]: J[f][i]=(O,j)
    import success_icons as IC                                   # 석세스 글자 아이콘(빈 판부터) · 자칭 단추(한국식)
    for j in(532,533,534,536,537,538):
        f,i,_=L.K[j][0]; d,g=L.file(f); O=IC.draw(j,L.canvas(d,g[i])[0])
        for f,i,_ in L.K[j]: J[f][i]=(O,j)
    for j,t in IC.JA.items():
        f,i,_=L.K[j][0]; d,g=L.file(f); O=IC.jaching(t,L.canvas(d,g[i])[0])
        for f,i,_ in L.K[j]: J[f][i]=(O,j)
    import plates,plates2                                        # 빈 판부터 다시 그린 작은 판(포지션·이름표·설정 값·구단·기록 머리글)
    for j in plates.KS+plates2.KS:
        f,i,_=L.K[j][0]; d,g=L.file(f); C=L.canvas(d,g[i])[0]
        if j in plates2.KS: e,h=opd.load(BASE+f); O=plates2.new(j,C,L.canvas(e,{q[0][0]:q for q in opd.groups(h)}[i])[0])
        else: O=plates.new(j,C)
        for f,i,_ in L.K[j]:
            if 1663<=j<=1668: BAR[f].append(i); J[f]; continue      # 엔트리 번호판은 왼쪽 띠 두 줄만 제자리에 찍음
            J[f][i]=(O,j)
    J['SS_OPEN2.OPD'][L.K[2211][0][1]]=(None,2211)
    KY=['#'*22]*4+['.'*17+'#####']*3+['#'*22]*4+['.'*17+'#####']*2+['.'*22]*2+['...#####......#####....']*6+['#'*22]*5
    tot=bad=0
    for f,W in sorted(J.items()):
        jd,jr=opd.load('work/jp/'+f); jg={g[0][0]:g for g in opd.groups(jr)}; src=open(BASE+f,'rb').read(); assert len(src)==len(jd)
        if BAR[f]:
            t=bytearray(src); q={g[0][0]:g for g in opd.groups(opd.load(BASE+f)[1])}
            for i in BAR[f]:
                C,A=L.canvas(bytes(t),q[i]); O=[r[:] for r in C]; K=L.canvas(jd,jg[i])[0]
                for y in range(len(O)): O[y][:2]=K[y][:2]
                L.store(t,A,C,O)
            src=bytes(t)
        D=bytearray(src); br=opd.load(BASE+f)[1]; bg={g[0][0]:g for g in opd.groups(br)}; base=opd.head(src)[3]; want={}
        geo=lambda g:[(r[1:6]) for r in g]
        for i,(O,n) in W.items():
            if n==2211:
                C,A=L.canvas(src,bg[i]); O=[r[:] for r in C]
                for y in range(44,73): O[y]=[0]*len(O[y])
                Q={(x+5,y+45) for y,r in enumerate(KY) for x,c in enumerate(r) if c=='#'}
                for dx in(1,0):
                    for x,y in P.N8(Q): O[y+dx][x+dx]=5
                for x,y in Q: O[y][x]=1
            else:
                for r in jg[i]: struct.pack_into('>hh',D,20+r[0]*12+4,r[4],r[5])      # 원본 자리
                if n in(420,422):
                    for r in jg[i]: struct.pack_into('>I',D,20+r[0]*12+8,r[6]-base)      # 합쳐졌던 왼쪽 테두리 조각을 원래 주소로
            want[i]=O
        N=lambda:{g[0][0]:g for g in opd.groups(opd.load_b(bytes(D)))}
        g2=N(); own=Counter(); ref=Counter()
        for g in g2.values():
            for r in g:
                for a in range(r[6],r[6]+r[7],8):
                    ref[a]+=1
                    if g[0][0] in want: own[a]+=1
        # 조각마다 새 내용 → 자리 정하기
        claim={}; left=[]
        for i,O in want.items():
            C,A=L.canvas(bytes(D),g2[i]); tmp=bytearray(D)
            for r in g2[i]: 
                if i!=L.K[2211][0][1] or f!='SS_OPEN2.OPD': tmp[r[6]:r[6]+r[7]]=bytes(r[7])
            Z=[[-1]*len(l) for l in C]; assert (len(O),len(O[0]))==(len(C),len(C[0])),(f,i,len(O),len(O[0]),len(C),len(C[0])); L.store(tmp,A,Z,O)
            for r in g2[i]:
                b=bytes(tmp[r[6]:r[6]+r[7]]); A8=range(0,r[7],8)
                if b==bytes(D[r[6]:r[6]+r[7]]) : [claim.setdefault(r[6]+a,b[a:a+8]) for a in A8]; 
                left.append((r,b,i))
        mv=[]
        for r,b,i in left:
            A8=range(0,r[7],8)
            if all(claim.get(r[6]+a,b[a:a+8])==b[a:a+8] for a in A8) and all(ref[r[6]+a]==own[r[6]+a] or bytes(D[r[6]+a:r[6]+a+8])==b[a:a+8] for a in A8):
                for a in A8: claim[r[6]+a]=b[a:a+8]
            else: mv.append((r,b,i))
        for a,b in claim.items(): D[a:a+8]=b
        lost=0
        for r,b,i in mv:
            k=D.find(b,base)
            while k>=0 and ((k-base)%8 or any(ref[a]==0 for a in range(k,k+r[7],8))): k=D.find(b,k+1)
            if k<0:
                k=vacant(D,base,r[7],claim)
                while k<0 and dedup(D,base,claim,ref): k=vacant(D,base,r[7],claim)      # 같은 내용 조각을 합쳐 자리를 만든다
                if k<0: lost+=1; print('★자리 없음',f,i,W[i][1],r[7]); continue
                D[k:k+r[7]]=b
            struct.pack_into('>I',D,20+r[0]*12+8,k-base)
            for a in range(k,k+r[7],8): claim[a]=bytes(D[a:a+8]); ref[a]+=1; own[a]+=1
        g3=N()
        for i,g in g3.items():                            # 검산: 고친 묶음 = 의도, 나머지 묶음 = 바탕과 같음
            C,A=L.canvas(bytes(D),g)
            if i in want: w=want[i]; m=sum(1 for y,l in enumerate(C) for x,v in enumerate(l) if A[y][x] and v!=w[y][x])
            else: m=C!=L.canvas(src,bg[i])[0]
            if m: bad+=1; print('★',f,i,W.get(i,(0,'남의 조각'))[1],m)
        tot+=len(want); open(OUT+f,'wb').write(D)
        if mv or lost: print(f,'옮긴 조각',len(mv),'못 옮김',lost)
    print('조각 파일',len(J),'고친 묶음',tot,'이상',bad)
if __name__=='__main__':      # 인자 없음 = 전부 차례로 · copy 뒤에 bgd bpd tbp opd 는 서로 다른 파일만 쓰므로 따로 동시에 돌려도 된다
    for n in sys.argv[1:] or ['copy','bgd','bpd','tbp','opd']:
        if n=='copy':
            for f in os.listdir(BASE):
                if os.path.isfile(BASE+f): shutil.copyfile(BASE+f,OUT+f)
        else: globals()[n+'s']()
