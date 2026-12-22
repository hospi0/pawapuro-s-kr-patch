# -*- coding: utf-8 -*-
"""배경(BGD) 묶음 읽기·되쓰기. 조각 번호는 되도록 그대로 두고 내용만 바꾼다."""
import sys,os,struct
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,os.path.join(ROOT,'tools'))
import bgd,opd
JP=os.path.join(ROOT,'work/jp/')
rgb=lambda c:tuple(((c>>s)&31)*255//31 for s in(0,5,10))
class Set: pass
def load(f):
    """→ (원본 바이트, 묶음 목록). 레이어 형식 85(4비트 1조각)는 TOP1~4 에서 크기로 확정"""
    d,L,S,o,sz=bgd.load(JP+f+'.BGD'); b=((o+3)&~3)+4; R=[]
    for k,(n,m) in enumerate(S):
        z=128 if f.startswith('SS_TOP') and 1<=k<=4 else 256 if f=='SS_REC2' and k==1 else sz
        s=Set(); s.f,s.k,s.n,s.m,s.b,s.z=f,k,n,m,b,z; b+=n*z
        s.map=[struct.unpack_from('>H',d,m+c*2)[0] for c in range(256)]; R.append(s)
    return d,R
def canvas(d,s):
    I=[[0]*256 for _ in range(256)]
    for c in range(256):
        t=s.map[c]&0xfff
        for y in range(16):
            for x in range(16):
                a=((y>>3)*2+(x>>3))*64+(y&7)*8+(x&7)
                I[c//16*16+y][c%16*16+x]=px(d,s,t,a)
    return I
def px(d,s,t,a):
    if s.z==256: o=s.b+t*256+a; return d[o] if o<len(d) else 0
    o=s.b+t*128+a//2; return (d[o]>>(0 if a&1 else 4))&15 if o<len(d) else 0
def cell(I,c):
    X,Y=c%16*16,c//16*16; return bytes(I[Y+(q>>1)*8+a//8][X+(q&1)*8+a%8] for q in range(4) for a in range(64))
def put(d,s,I,O,warn):
    """d=bytearray. 결과 그림 O 를 조각으로 되쓴다"""
    use={}
    for c in range(256): use.setdefault(s.map[c]&0xfff,[]).append(c)
    free=[];need=[];n=0; cur={}
    for t,cs in use.items():
        w={}
        for c in cs: w.setdefault(cell(O,c),[]).append(c)
        old=cell(I,cs[0])
        if set(w)=={old}: cur[old]=t; continue
        if t>=s.n: warn.append((s.f,s.k,'범위 밖 조각',t)); continue
    left=0; import numpy as np
    pool=[t for t in range(1,s.n) if t not in use and len(set(px(d,s,t,a) for a in range(256)))==1]
    asg={}  # 내용 → 칸들
    chg={t for t,cs in use.items() if t<s.n and any(cell(O,c)!=cell(I,c) for c in cs)}
    fix={b for b,t in cur.items() if t not in chg}      # 안 바뀐 조각(내용 고정)
    for c in range(256):
        t=s.map[c]&0xfff
        if t in chg: asg.setdefault(cell(O,c),[]).append(c)
    todo={b:cs for b,cs in asg.items() if b not in fix}; cap=len(chg)+len(pool); lost=0
    if len(todo)>cap:
        A=[*todo]+[*fix]; M=np.array([list(b) for b in A],dtype=np.int32); m=len(todo); alive=[True]*len(A)
        D=np.array([(M!=M[i]).sum(1) for i in range(m)]).astype(float); w=np.array([len(todo[A[i]]) for i in range(m)],float)
        for i in range(m): D[i,i]=1e9
        n_=m
        while n_>cap:
            K=D*w[:,None]; i,j=divmod(int(K.argmin()),len(A)); lost=max(lost,int(D[i,j])); 
            if j<m: todo[A[j]]=todo[A[j]]+todo.pop(A[i]); w[j]+=w[i]
            else: fx=todo.pop(A[i]); t=cur[A[j]]; [struct.pack_into('>H',d,s.m+c*2,s.map[c]&0xf000|t) for c in fx]
            D[i,:]=1e9; D[:,i]=1e9; n_-=1
        warn.append((s.f,s.k,'조각 합침',m-cap,'가장 큰 차이 화소',lost))
    slots=sorted(chg)+pool; rest=[]; used=set()
    for b,cs in sorted(todo.items(),key=lambda q:-len(q[1])):
        pr=[s.map[c]&0xfff for c in cs]; t=next((t for t in pr if t not in used),None)
        if t is None: rest.append((b,cs)); continue
        used.add(t); setb(d,s,t,b)
        for c in cs: struct.pack_into('>H',d,s.m+c*2,s.map[c]&0xf000|t)
    it=(t for t in slots if t not in used)
    for b,cs in rest:
        t=next(it); setb(d,s,t,b)
        for c in cs: struct.pack_into('>H',d,s.m+c*2,s.map[c]&0xf000|t)
    for b,cs in asg.items():
        if b in fix:
            for c in cs: struct.pack_into('>H',d,s.m+c*2,s.map[c]&0xf000|cur[b])
    return len(chg)
def setb(d,s,t,b):
    if s.z==256: d[s.b+t*256:s.b+t*256+256]=b
    else: d[s.b+t*128:s.b+t*128+128]=bytes(b[i]<<4|b[i+1] for i in range(0,256,2))
def pals(f):
    q=open(JP+f+'.OPD','rb').read(); n,e,p,_=opd.head(q); return [[rgb(c) for c in struct.unpack_from('>256H',q,e+4+k*512)] for k in range(p)]
def image(I,P,box=(0,0,256,256),sc=1,bg=(120,120,120)):
    from PIL import Image
    x0,y0,x1,y1=box; g=Image.new('RGB',(x1-x0,y1-y0)); g.putdata([P[I[y][x]] if I[y][x] else bg for y in range(y0,y1) for x in range(x0,x1)]); return g.resize((g.width*sc,g.height*sc),0)
