# -*- coding: utf-8 -*-
"""경기 판정·기록 글자(SS_BPD00.BPD) → work/build/SS_BPD00.BPD. 풀어서 그리고 다시 압축, 파일 크기 그대로"""
import sys,os,struct
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT); sys.path[:0]=['tools','work']
import bpd,lz,lzpack,gfxlib as X
from bpsheet import dec
L=bpd.load(); D,n,T,B0=L; O={}
def grid(k): w,h,v=dec(L,k); return [v[y*w:y*w+w] for y in range(h)]
def put(k,g): O[k]=g
def cell(k,items):
    """items: (상자,글자,글꼴,바탕,테두리,채움[,왼쪽맞춤]) — 상자를 비우고 새로"""
    g=O.get(k) or grid(k)
    for it in items:
        (x0,y0,x1,y1),t,f,bg,o,fm=it[:6]; al=it[6] if len(it)>6 else 'c'
        if not t.strip(): w=h=0; m=()
        elif f=='big': w,h,m,_=X.big(t,x1-x0-2,y1-y0-2,1.0,1)
        else: w,h,m=X.small(t,f)
        M={(p+(x0+(o is not None) if al=='l' else x0+round((x1-x0-w)/2)),q+y0+round((y1-y0-h)/2)) for p,q in m}
        assert w<=x1-x0,(k,t,w,x1-x0)
        for y in range(y0,y1):
            for x in range(x0,x1):
                if bg is not None: g[y][x]=bg[y] if isinstance(bg,list) else bg
        if o is not None:
            for x,y in M:
                for a,b in X.N8:
                    if 0<=x+a<len(g[0]) and 0<=y+b<len(g): g[y+b][x+a]=o
        if len(it)>7:      # 오른쪽·아래 그림자만
            for x,y in M:
                for a,b in((1,0),(0,1)):
                    if x+a<len(g[0]) and y+b<y1: g[y+b][x+a]=it[7]
        for x,y in M: g[y][x]=fm[y] if isinstance(fm,list) else fm
    put(k,g)
def rd(k,box,t,**op):
    I=grid(k); g=O.get(k) or [r[:] for r in I]; w=[]; X.redraw(I,g,box,t,name=k,warn=w,**op); put(k,g)
    for x in w: print(x)
def main():
    import pv_judge as J
    for L_ in (J.J,J.BIG):
        for k,l in L_: w,h,v,o=J.judge(k,l); put(k,[o[y*w:y*w+w] for y in range(h)])
    f1=lambda k,t,f=11,box=None: rd_white(k,t,f,box)
    def rd_white(k,t,f,box=None):      # 흰 글자·검은 테두리·바탕 0
        g=grid(k); w,h=len(g[0]),len(g); b=box or (0,0,w,h); cell(k,[(b,t,f,0,2,1)])
    # 타구 기록 칸(파란 판)
    base=grid(21); bgc=base[3][3]
    for k,t in zip(range(13,45),'투포사공유고삼희123볼우중좌주23직구안홈희낫병땅뜬야파스실삼'):
        if k in(29,30): continue
        cell(k,[((1,1,15,15),t,9,bgc,2,1)])
    W=lambda k,t,box,f=11,al='c': cell(k,[(box,t,f,0,2,1,al)])
    for k,t,bg,o,fm in((45,'파울',19,None,17),(47,'외전',35,None,18),(48,'외후',17,None,19),(49,'내전',35,None,18),(50,'내후',17,None,19),(51,'번트',25,18,17)):
        w=32 if k==45 else 24; cell(k,[((1,1,w-1,15),t,9 if k in(47,48,49,50,51) else 11,bg,o,fm)])
    cell(46,[((2,2,16,14),'강',11,25,2,17),((16,2,30,14),'타',11,25,18,17)])
    for k,t in((64,'2'),(65,'3'),(66,'유'),(68,'중'),(69,'우')):
        bg=[r[1] for r in grid(k)]; cell(k,[((1,1,15,15),t,11,bg,*((10,1) if k<67 else (190,241)))])
    for k,t in((87,'세'),(88,'패')): cell(k,[((1,1,15,15),t,11,136,138,1)])
    for k in range(89,94): cell(k,[((1+16*i,5,(17+16*i),15),str(11+i),9,136,138,1) for i in range(k-88)])
    for k,a in((120,('투수','수비')),(121,('대타','대주'))):
        for t,b,f,o,fm in(('플레이',(14,10,52,24),11,6,11),('스코어',(53,10,90,24),11,138,137),(a[0],(14,25,52,40),11,25,24),(a[1],(14,41,52,56),11,25,24),('투수 기록',(53,25,90,40),7,150,153),('옵션',(53,41,90,56),11,198,207)):
            cell(k,[(b,t,f,7,o,fm)])
    for k,t in zip(range(97,111),'야히요코주한오롯세니다킨센퍼'): W(k,t,(0,0,16,16))
    for k,t in zip((123,124,125,126,127,128,129,130,131,133,160,161,162),('스트레이트','커브','슈트','슬라이더','체인지업','너클','싱커','스크루','포크','팜볼','H슬라이더','V슬라이더','슬로 커브')):
        g=grid(k); e=max(x for x in range(len(g[0])) if g[8][x])+1; cell(k,[((0,0,len(g[0]),8),t,7,0,None,1,'l',2)])
    for k,t in zip(range(145,159),('야쿠르트','히로시마','요미우리','요코하마','한신','주니치','오릭스','롯데','세이부','니혼햄','다이에','킨테츠','센트럴','퍼시픽')): rd(k,(0,0,48,24),t,bgv=0,clip=(0,48),f='B19')
    cell(159,[((0,0,232,16),'실황 담당 ABC 스포츠 아나운서 아베 노리유키',9,0,2,1)])
    for k in(113,230): W(k,'방',(7,0,16,16),7)
    for k in(115,226): W(k,'율',(0,0,16,16))
    for k in(227,235): W(k,'율',(0,0,14,16))
    for k in(116,231): W(k,'홈',(0,0,9,16),7)
    for k in(117,225): W(k,'타점',(0,0,24,16))
    W(223,'회초',(0,0,26,16)); W(224,'회말',(0,0,24,16)); W(229,'안',(0,0,9,16),7); W(232,'호',(0,0,16,16)); W(264,'점',(0,0,8,16),7)
    for k,t in zip((*range(237,246),247,248),'투포123유좌중우대구'): W(k,t,(0,0,16,16))
    for k,t in((249,'우타'),(250,'좌타'),(251,'양타')): W(k,t,(0,0,24,16))
    for k,t in zip(range(252,258),'123유외포'): W(k,t,(0,0,16,8),7)
    for k,t in zip(range(258,262),'상옆하외'): W(k,t,(0,0,16,16))
    cell(265,[((0,0,16,16),'제',11,0,2,1),((32,0,64,16),'타석',11,0,2,1)]); W(266,'토네',(0,0,16,16),7)
    H=dict(zip(range(293,324),('연장','회','초','말','의','선제','리드하는','역전','동점','끝내기','타','포','희타','희비','!','오늘','타점','안타','홈런','의 맹활약!','퍼펙트게임','노히트 노런','달성!','무사사구','완봉','완투','승리!','무','실점의 호투','점을 지킨 호구원','사이클')))
    for k,t in H.items():
        w=len(grid(k)[0]); one=len(t)*16<=w and ' ' not in t
        if k in(314,322): a=w//16-len(t); cell(k,[((0,0,w,16),'',11,0,2,1)]+[((16*(i+a),0,16*(i+a)+16,16),c,11,0,2,1) for i,c in enumerate(t)])
        elif one: cell(k,[((0,0,w,16),'',11,0,2,1)]) if 0 else cell(k,[((16*i,0,16*i+16,16),c,11,0,2,1) for i,c in enumerate(t)]+[((16*i,0,16*i+16,16),' ',11,0,2,1) for i in range(len(t),w//16)])
        else: cell(k,[((0,0,w,16),t,11 if k!=316 else 10,0,2,1,'l' if k!=316 else 'c')])
    save()
def save():
    body=bytearray(); d=bytearray(D[:B0]); used=0
    for k,(a,w,h,o,z) in enumerate(T):
        if o==0xffffffff: continue
        if k in O:
            v=[c for r in O[k] for c in r]; assert len(v)==w*h and all(0<=c<(256 if a>>15 else 16) for c in v)
            r=bytes(v) if a>>15 else bytes(v[i]<<4|v[i+1] for i in range(0,len(v),2))
        elif o>>31: p=B0+(o&0x7fffffff); r=lz.unpack(D,p+4,p+struct.unpack_from('<I',D,p)[0])[0]
        else: r=D[B0+o:B0+o+w*h//(1 if a>>15 else 2)]
        if o>>31: q=lzpack.pack(r); q=struct.pack('<I',len(q)+4)+q; no=0x80000000|len(body)
        else: q=r; no=len(body)
        struct.pack_into('>I',d,16+12*k+4,no); body+=q
    E=B0+struct.unpack_from('>I',D,B0-4)[0]; assert D[E:E+4]==b'\0\0\0\3'      # 그림 끝 = 끝 표시(3) 자리 — 반드시 원래 자리에 남긴다(지우면 읽기 함수가 폭주해 크래시)
    if len(d)+len(body)>E: raise SystemExit('BPD 넘침 %d'%(len(d)+len(body)-E))
    out=bytes(d+body); out+=bytes(E-len(out))+D[E:]; assert len(out)==len(D); open('work/build/SS_BPD00.BPD','wb').write(out)
    N=bpd.load('work/build/SS_BPD00.BPD'); assert N[3]==B0
    for k in range(n):
        q=dec(N,k); p=dec(L,k)
        if p is None: assert q is None; continue
        want=[c for r in O[k] for c in r] if k in O else p[2]; assert q[2]==want,k
    print('BPD 고친 항목',len(O),'원래 쓴 크기',len(D),'새 크기',len(d)+len(body))
if __name__=='__main__': main()
