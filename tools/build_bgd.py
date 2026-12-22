# -*- coding: utf-8 -*-
"""배경 원고(gfx_bgd.py) → work/build/*.BGD + 확인 시트. python tools/build_bgd.py [시트 접두]"""
import sys,os,json
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT); sys.path[:0]=['tools','work']
import gfxbgd as G,gfxlib as X,gfx_bgd as S,gfx_special as Z
from collections import defaultdict
J=json.load(open('work/bgset.json')); BOX={};PAL={}
for r in J:
    for n in r['names']: BOX[n]=r['boxes']; PAL[n]=[tuple(c) for c in r['pal']]
def parse(txt,name):
    for l in txt.strip().split('\n'):
        if not l.strip(): continue
        a,t=l.split(':',1); op={}
        if ';' in t:
            t,o=t.rsplit(';',1)
            for kv in o.split():
                k,v=kv.split('=')
                if k=='top': op['top']=int(v)
                elif k=='clip': op['clip']=tuple(map(int,v.split(',')))
                elif k in('f','al'): op[k]=v
                else: op[k]=int(v)
        if ',' in a: b=tuple(map(int,a.split(',')))
        else:
            Q=[BOX[name][int(i)] for i in a.split('+')]; b=(min(q[0] for q in Q),min(q[1] for q in Q),max(q[2] for q in Q),max(q[3] for q in Q))
        if 'top' in op: b=(b[0],b[1],b[2],b[1]+op.pop('top'))
        yield b,t,op
def draw(name,I,warn):
    O=[r[:] for r in I]
    L=list(parse(S.T[name],name.split('+')[0])); from collections import Counter; C=Counter()
    for b,t,op in L:
        a=X.analyze(I,b,op.get('bx'),op.get('tex'),op.get('bgv'),op.get('o'))
        if a.o is not None: C[a.o]+=1
    ban={c for c,n in C.items() if n>=max(3,.2*len(L))} if 'MENU7' not in name else set()      # 같은 화면에서 거듭 테두리로 쓰인 색은 바탕 후보에서 뺀다
    for b,t,op in L:
        op.setdefault('ban',ban)
        X.redraw(I,O,b,t,name=name,warn=warn,**op)
    return O
def one(f):
    d,R=G.load(f); D=bytearray(d); warn=[]; ims=[]; done=set()
    for s in R:
        nm=f'{f}#{s.k}'; key=S.SAME.get(nm,nm)
        if nm in done: continue
        I=G.canvas(d,s)
        if nm in S.PV:
            import pv_menus as P
            O=next(p for p in P.build() if p.f==f and p.k==s.k).O
        elif nm+'+%d'%(s.k+1) in S.T:
            n2=nm+'+%d'%(s.k+1); s2=R[s.k+1]; J2=I+G.canvas(d,s2); OO=draw(n2,J2,warn); O,O2=OO[:256],OO[256:]
            G.put(D,s2,J2[256:],O2,warn); ims.append((f'{f}#{s.k+1}',J2[256:],O2)); done.add(f'{f}#{s.k+1}')
        elif nm in Z.SP: O=Z.SP[nm](I)
        elif key in S.T:
            O=draw(key,I,warn)
            if nm in Z.POST: O=Z.POST[nm](I,O)
            if nm=='SS_LEG5#0': import build_names as BN; O=BN.league_board(I,O)      # 리그 이름 입력판
        else: continue
        G.put(D,s,I,O,warn); ims.append((nm,I,O))
    # 되읽기 검산: 되쓴 파일을 다시 풀어 그린 결과와 비교
    from collections import Counter
    import tempfile
    for nm,I,O in ims:
        s=R[int(nm.split('#')[1])]; q=G.Set(); q.__dict__.update(s.__dict__); import struct
        q.map=[struct.unpack_from('>H',D,s.m+c*2)[0] for c in range(256)]; n=sum(a!=b for x,y in zip(G.canvas(D,q),O) for a,b in zip(x,y))
        if n: warn.append((nm,'되읽기 다름 화소',n))
    assert len(D)==len(d)
    return f,(bytes(D) if D!=d else None),ims,warn
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    from PIL import Image,ImageDraw
    F=sorted({n.split('#')[0] for n in list(S.T)+list(S.SAME)+list(S.PV)+list(Z.SP)}); os.makedirs('work/build',exist_ok=True); A=[];W=[]
    with ProcessPoolExecutor(10) as ex:
        for f,b,ims,w in ex.map(one,F):
            W+=w; A+=ims
            if b: open(f'work/build/{f}.BGD','wb').write(b)
    for w in W: print(w)
    print('파일',len(F),'묶음',len(A),'경고',len(W))
    PO=[]
    for f in ('SCS_SEL0','SS_BOARD','SS_PNT1'): PO+=[(f,k,p) for k,p in enumerate(G.pals(f))]
    def pal(nm):
        f=nm.split('#')[0]; ov={'SCS_GEND#0':('SCS_GEND',3),'SCS_GEND#1':('SCS_GEND',3),'SS_JAP_1#0':('SS_JAP_1',0),'SCS_MINT#3':('SS_LEG1',18),'DAT_TRKU#2':('SS_OPEN1',7),'SCS_LTSU#2':('SS_OPEN2',11),'SCS_RTSU#2':('SS_OPEN2',11),'SCS_MINT#6':('SS_OPEN2',11),'SCS_MINT#7':('SS_OPEN2',11),'SCS_MINT#5':('SS_OPEN2',5),'SCS_LTSU#1':('SS_OPEN2',5),'SCS_LTSU#3':('SS_OPEN2',5),'SCS_MINT#2':('SS_OPEN2',5),'DAT_PDSP#2':('SS_OPEN2',5),'DAT_PDSP#3':('SS_OPEN2',5),'SCS_MINY#2':('SS_OPEN2',5),'DAT_DDEL#1':('SS_OPEN1',5),'SS_BOARD#0':('SS_LGEND',0),'SS_PNT7#0':('SS_MEMCK',21),'SS_TIME3#0':('SS_OPEN1',3),'SS_TIME4#0':('SS_OPEN1',3),'SS_LGEND#0':('SS_LGEND',1),'SS_PNWIN#0':('SS_PNWIN',16),'SS_PNZAN#0':('SS_PNZAN',0),'SS_TIME6#2':('SS_TIME6',16),'SS_PNT9#1':('SS_OPEN1',5),'SS_TIME6#3':('SS_LGEND',0)}
        k=S.SAME.get(nm,nm)
        if k in ov: g,i=ov[k]; return G.pals(g)[i]
        if f.startswith('SS_TOP'): return G.pals(f)[1 if int(nm[-1]) else 0]
        if f.startswith('SS_'):
            P=G.pals(f)
            if nm in PAL and any(PAL[nm][v]!=(0,0,0) for v in range(1,256)): 
                import bgset
                return PAL[nm]
            return P[1] if len(P)>1 else P[0]
        return PAL.get(nm,PO[0][2])
    for p in range(0,len(A),6):
        im=Image.new('RGB',(3*516,2*2*262),(0,0,0)); d=ImageDraw.Draw(im)
        for i,(nm,I,O) in enumerate(A[p:p+6]):
            P=list(pal(nm)); x=i%3*516; y=i//3*524; 
            if nm.split('_')[0]in('SCS','DAT') and any(k in nm for k in('PDSP#2','PDSP#3','MINT#2','MINT#3','MINY#2','MINT#5','MINT#6','MINT#7','TSU#','TRKU#2','TRKU#1')): P[1]=(255,255,255);P[17]=(20,20,90);P[2]=(20,20,90)
            d.text((x,y),nm,fill=(255,255,0)); q=G.image(O,P); 
            im.paste(G.image(O,P,sc=2),(x,y+11))
        im.save('work/kb_%02d.png'%(p//6))
