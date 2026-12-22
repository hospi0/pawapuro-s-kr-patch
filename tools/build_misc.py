# -*- coding: utf-8 -*-
"""점수판(SS_AUTO·SS_GSET0~2.CBG)과 어레인지 안내판(SEL_PANE·ARG_PANE.TFR) → work/build. 256 폭 4비트"""
import sys,os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT); sys.path[:0]=['tools','work']
import gfxlib as X
class Pic:
    def __init__(s,f,head): s.f=f; s.d=open('work/jp/'+f,'rb').read(); s.h=head; b=s.d[head:]; v=[q for c in b for q in(c>>4,c&15)]; s.n=len(v)//256; s.g=[v[y*256:y*256+256] for y in range(s.n)]; s.t=v[s.n*256:]
    def save(s): v=[c for r in s.g for c in r]+s.t; o=s.d[:s.h]+bytes(v[i]<<4|v[i+1] for i in range(0,len(v),2)); assert len(o)==len(s.d); open('work/build/'+s.f,'wb').write(o)
    def fill(s,b,c,only=None):
        for y in range(b[1],b[3]):
            for x in range(b[0],b[2]):
                if only is None or s.g[y][x] in only: s.g[y][x]=c
    def text(s,b,t,f,o,fm,al='c',bg=None,clip=True):
        """상자 b 안에. f=글꼴 후보 목록(큰 것부터) 또는 'big'"""
        x0,y0,x1,y1=b
        if bg is not None: s.fill(b,bg)
        if f=='big': w,h,m,k=X.big(t,x1-x0-2,y1-y0-2,1.0,2)
        else:
            for z in f:
                for sp in(0,3,2):
                    w,h,m=X.small(t,z,0,sp)
                    if w<=x1-x0-2: break
                if w<=x1-x0-2: break
            else: assert w<=x1-x0,(s.f,t,w,x1-x0)
        X0=x0+1 if al=='l' else x1-1-w if al=='r' else x0+round((x1-x0-w)/2); Y0=y0+round((y1-y0-h)/2); M={(p+X0,q+Y0) for p,q in m}
        for x,y in M:
            for a,b_ in X.N8:
                if (x0<=x+a<x1 and y0<=y+b_<y1) or not clip: s.g[y+b_][x+a]=o
        for x,y in M: s.g[y][x]=fm(y) if callable(fm) else fm
def board():
    for f,dy in(('SS_GSET0.CBG',0),('SS_GSET1.CBG',0),('SS_GSET2.CBG',0),('SS_AUTO.CBG',8)):
        p=Pic(f,32)
        for i in range(10): p.text((34+16*i,5+dy,47+16*i,15+dy),str(i+1),[9],6,1,bg=4)
        p.text((193,5+dy,206,15+dy),'계',[9],6,1,bg=4)
        if dy==0: p.text((21,129,59,143),'경기 시간',[9,7],6,1,bg=4); p.text((49,145,59,159),'분',[7],6,1,bg=4)
        if f=='SS_GSET0.CBG': p.text((25,57,39,71),'승',[11,9],6,1,bg=4); p.text((17,81,63,95),'오늘의 영웅',[9,7],6,1,bg=4)
        gr=lambda y:3 if y<80 else 8 if y<86 else 9 if y<91 else 10 if y<97 else 11
        if f[-5] in '12':
            b=(60,72,196,104) if f[-5]=='1' else (10,72,246,104); p.fill(b,15,(3,4,8,9,10,11)); p.text(b,'무승부' if f[-5]=='1' else '무승부 재경기','big',4,gr)
        p.save()
def pane():
    p=Pic('SEL_PANE.TFR',28); BL='B·C 결정  Y·Z 이전 화면'
    T=[['이 데이터로 어레인지 팀을 만듭니다',''],['이 데이터의 어레인지 팀을 다시 만듭니다',''],None,['이 데이터의 어레인지 팀을 지웁니다',''],['데이터가 손상되었습니다','‘팀 지우기’를 고르세요'],['데이터가 지워집니다. 괜찮습니까?',('네','아니요')],['이 데이터는 리그에서 쓰고 있어','바꿀 수 없습니다'],['이 데이터는 페넌트에서 쓰고 있어','바꿀 수 없습니다'],['이 데이터는 이동 팀 데이터라','바꿀 수 없습니다'],0,None]
    for i,t in enumerate(T):
        y=64*i
        if t==0: p.fill((16,y+14,130,y+50),11,(1,2)); p.text((17,y+17,130,y+32),'어느 데이터의 내용을',[11,9],2,1,'l'); p.text((17,y+33,120,y+48),'지울까요?',[11],2,1,'r'); continue
        x0=54 if t and i not in(4,5) else 46
        p.fill((x0,y+8,228,y+40),11,(1,2)); p.fill((43,y+40,226,y+56),11,(1,3)); p.text((46,y+41,216,y+55),BL,[11,9],3,1,'l')
        if t:
            p.text((x0+3 if x0==54 else x0,y+8,228,y+24),t[0],[11,10,9,7],2,1,'l')
            if isinstance(t[1],tuple): p.text((76,y+24,100,y+40),t[1][0],[11],2,1); p.text((122,y+24,158,y+40),t[1][1],[11],2,1)
            elif t[1]: p.text((x0,y+24,228,y+40),t[1],[11,9],2,1,'r' if i>5 else 'r')
    p.save()
    p=Pic('ARG_PANE.TFR',28); bg=p.g[20][60]; p.fill((46,14,180,50),bg,(1,2)); p.fill((46,78,180,112),bg,(1,2,3))
    p.text((46,15,180,32),'어레인지한 팀을 저장합니다',[11,10,9],2,1); p.text((72,34,102,50),'네',[11],2,1); p.text((126,34,168,50),'아니요',[11],2,1)
    p.text((46,79,180,96),'저장했습니다',[11],2,1); p.text((46,97,180,112),'B·C 파일 선택 화면으로',[11,9],3,1); p.save()
LOGO=['.'.join(t) for t in zip(*[g.split() for g in(
 '#######.##. #######.##. .##.##..##. .##.##..##. .##.##..### .##.##..### .##.##..##. .##.##..##. #######.##. #######.##. ........##.',
 '.####...## ##..##..## ##..##..## .####...## ........## ######..## ######..## ..##.##### ..##.##### ..##....## ..##....##',
 '########## ########## ..##..##.. ..##..##.. ..##..##.. ########## ########## .......... .......... ########## ##########',
 '########## ........## ........## ########## ##........ ##........ ########## ....##.... ....##.... ########## ##########')])]
def chg():
    """공수교대 화면(SS_CHGBG.CBG): 압축된 256×224 네 장 — 회차 숫자·계·파워프로 로고·7회 럭키"""
    import struct,lz,lzpack
    d=open('work/jp/SS_CHGBG.CBG','rb').read(); E=struct.unpack_from('>I',d,0x1c)[0]; body=bytearray(); H=bytearray(d[:0x20]); out=[]
    for k in range(4):
        q=0x20+(struct.unpack_from('>I',d,0xc+4*k)[0]&0x7fffffff); z=struct.unpack_from('<I',d,q)[0]; u=lz.unpack(d,q+4,q+z)[0]
        p=Pic.__new__(Pic); v=[c for b in u for c in(b>>4,b&15)]; p.f='CHG%d'%k; p.g=[v[y*256:y*256+256] for y in range(224)]
        for i in range(10): p.fill((34+16*i,13,47+16*i,23),4); p.text((34+16*i,14,47+16*i,24),str(i+1),[9],6,1)
        p.fill((193,13,206,23),4); p.text((193,14,206,24),'계',[9],6,1)
        x0=196 if k in(0,2) else 15; p.fill((x0,186,x0+45,201),0); w=44; X0=240-w-1 if k in(0,2) else x0+2; Y0=188; M={(c+X0,r+Y0) for r,l in enumerate(LOGO) for c,v in enumerate(l) if v=='#'}
        for a,b in M:
            for i,j in X.N8: p.g[b+j][a+i]=2
        for a,b in M: r=b-Y0; p.g[b][a]=9 if r<1 else 0xb if r<4 else 8 if r<8 else 0xa
        if k>1:
            x0=126 if k==2 else 70; p.fill((x0,139,x0+60,160),0)
            for y in range(139,160):      # 7 의 획: 비스듬히 내려오다 곧게
                l=max(18,161-y); r=max(41,188-y); L=[5,2,2,2,13,13] if y<143 else [5,2,2,13,13]; R=[14,14,14,2,2,2,5] if y<147 else [14,14,2,2,5]
                row=L+[12]*(r-l+1-len(L)-len(R))+R; p.g[y][x0+l:x0+r+1]=row
            M={(a+x0+3+26*i,b+141) for i,c in enumerate('럭키') for a,b in X.glyph(c,25,17)}; I={(a+i,b+j) for a,b in M for i in(-1,0,1) for j in(-1,0,1)}; O={(a+i,b+j) for a,b in I for i,j in((0,0),(1,0),(-1,0),(0,1),(0,-1))}
            for a,b in O: p.g[b][a]=13
            for a,b in I: p.g[b][a]=2
            for a,b in M: p.g[b][a]=8 if (a,b-1) not in M or (a-1,b) not in M else 3 if (a,b+1) not in M or (a+1,b) not in M else 10
        v=[c for r in p.g for c in r]; n=bytes(v[i]<<4|v[i+1] for i in range(0,len(v),2)); c=lzpack.pack(n); struct.pack_into('>I',H,0xc+4*k,0x80000000|len(body)); body+=struct.pack('<I',len(c)+4)+c; out.append(n)
    assert len(body)<=E,('공수교대 크기',len(body),E); o=bytes(H)+bytes(body)+bytes(E-len(body))+d[0x20+E:]; assert len(o)==len(d)
    for k in range(4):
        q=0x20+(struct.unpack_from('>I',o,0xc+4*k)[0]&0x7fffffff); assert lz.unpack(o,q+4,q+struct.unpack_from('<I',o,q)[0])[0]==out[k]
    open('work/build/SS_CHGBG.CBG','wb').write(o); print('공수교대 화면 4장 · 크기',len(body),'/',E); return out
if __name__=='__main__': board(); pane(); chg(); print('점수판·안내판 7개')
