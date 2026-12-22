# -*- coding: utf-8 -*-
"""조각(OPD) 묶음 ↔ 색 번호 캔버스. 번호 = work/opd_groups.json 순서(첫 번째 파일 기준, 같은 그림은 모든 파일에 있음)"""
import json,struct,functools,os
import opd
K=list(json.load(open('work/opd_groups.json')).values())
SRC='work/jp/'
@functools.lru_cache(6)
def file(f):
    d,r=opd.load(SRC+f); return d,{g[0][0]:g for g in opd.groups(r)}
def cv(j,at=0):
    """→ 파일, 캔버스[y][x], 자리[y][x]=(주소,니블|None), 색 함수 정보"""
    f,i,n=K[j][at]; d,G=file(f); return (f,)+canvas(d,G[i])
def canvas(d,g):
    x0=min(r[4] for r in g);y0=min(r[5] for r in g);W=max(r[4]+r[2] for r in g)-x0;H=max(r[5]+r[3] for r in g)-y0
    C=[[0]*W for _ in range(H)]; A=[[None]*W for _ in range(H)]
    for r in reversed(g):
        i,fl,w,h,x,y,o,s=r
        for q in range(w*h):
            yy=y-y0+q//w; xx=x-x0+q%w
            if fl&0x200: v=(d[o+q//2]>>(0 if q&1 else 4))&15; a=(o+q//2,1-(q&1),fl)
            else: v=d[o+q]; a=(o+q,None,fl)
            if v or A[yy][xx] is None: C[yy][xx]=v; A[yy][xx]=a
    return C,A
def store(D,A,I,O):
    for y,l in enumerate(O):
        for x,v in enumerate(l):
            if v!=I[y][x] and A[y][x]:
                o,n,_=A[y][x]
                if n is None: D[o]=v
                else: D[o]=(D[o]&15|v<<4) if n else (D[o]&0xF0|v)
def pal(d,fl):
    n,e,p,b=opd.head(d); v9=fl&0x1ff
    if fl&0x200: return [(0,0,0),(255,255,255),(20,20,20)]+[(k*16,)*3 for k in range(3,16)]
    k=(v9&15) if v9<16 else (v9>>4); k=k if k<p else 0
    t=struct.unpack_from('>256H',d,e+4+k*512) if p else [j*0x421>>3 for j in range(256)]
    return [tuple(((c>>z)&31)*8 for z in(0,5,10)) for c in t]
def image(d,C,A,sc=1,P=None):
    from PIL import Image
    im=Image.new('RGB',(len(C[0]),len(C)),(128,128,128)); px=im.load(); ca={}
    for y,l in enumerate(C):
        for x,v in enumerate(l):
            if v and A[y][x]:
                fl=A[y][x][2]
                if fl not in ca: ca[fl]=P or pal(d,fl)
                px[x,y]=ca[fl][v]
    return im.resize((im.width*sc,im.height*sc),0) if sc>1 else im
