# -*- coding: utf-8 -*-
"""배경(BGD) 고유 묶음 목록·색·글자 자리 자동 검출 → work/bgset.json (묶음마다 색표·글자 상자 번호)"""
import sys,os,json,struct
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT); sys.path[:0]=['tools','work']
import bgd_sheet as S, bgd_sheet2 as G
def canvas(d,m,b,sz):
    I=[[0]*256 for _ in range(256)]
    for c in range(256):
        t=struct.unpack_from('>H',d,m+c*2)[0]&0xfff
        for q in range(4):
            for a in range(64):
                if sz==256: o=b+t*256+q*64+a; v=d[o] if o<len(d) else 0
                else: o=b+t*128+q*32+a//2; v=(d[o]>>(0 if a&1 else 4))&15 if o<len(d) else 0
                I[c//16*16+(q>>1)*8+a//8][c%16*16+(q&1)*8+a%8]=v
    return I
def boxes(I,P):
    L=lambda c:c[0]*.3+c[1]*.59+c[2]*.11
    l=[[L(P[v]) if v else 120 for v in r] for r in I]
    T=[[0]*256 for _ in range(256)]
    for y in range(1,255):
        for x in range(1,255):
            n=[l[y+a][x+b] for a in(-1,0,1) for b in(-1,0,1)]
            if min(n)<60 and max(n)>165: T[y][x]=1
    lab={};out=[]
    for y in range(256):
        for x in range(256):
            if T[y][x] and (x,y) not in lab:
                st=[(x,y)];lab[x,y]=1;c=[]
                while st:
                    a,b=st.pop();c.append((a,b))
                    for dx in range(-4,5):
                        for dy in(-1,0,1):
                            q=(a+dx,b+dy)
                            if 0<=q[0]<256 and 0<=q[1]<256 and T[q[1]][q[0]] and q not in lab: lab[q]=1;st.append(q)
                x0=min(p[0] for p in c);x1=max(p[0] for p in c)+1;y0=min(p[1] for p in c);y1=max(p[1] for p in c)+1
                if x1-x0>=6 and 6<=y1-y0 and len(c)>=30: out.append((x0,y0,x1,y1))
    return sorted(out,key=lambda b:(b[1]//8,b[0]))
def one(a):
    h,names,st,wall=a; f,k,n,m,b,sz=G.info[h]; d=open('work/jp/'+f,'rb').read()
    if wall: return None
    sc,s,bk=G.best(d,m,b,sz,n,st); I=canvas(d,m,b,sz)
    P=[G.pal(s)[(bk*(256 if sz==256 else 16)+v)&2047] for v in range(256)]
    return dict(names=names,file=f,k=k,n=n,sz=sz,screen=s,bank=bk,pal=P,boxes=boxes(I,P))
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(8) as ex: R=[r for r in ex.map(one,G.U) if r]
    json.dump(R,open('work/bgset.json','w')); print(len(R),sum(len(r['boxes']) for r in R))
