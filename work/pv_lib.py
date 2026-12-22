import sys,struct;sys.path[:0]=['tools','work']
import bgd_sheet as G,bgd_sheet2 as S
d,L,r,b,sz=G.sets('SS_MENU0.BGD'); n,m,bb=r[0]; P=S.pal(1)
def idx():
    o=[[0]*256 for _ in range(256)]
    for k in range(256):
        t=struct.unpack_from('>H',d,m+k*2)[0]&0xfff
        for q in range(4):
            for a in range(64): o[k//16*16+(q>>1)*8+a//8][k%16*16+(q&1)*8+a%8]=d[bb+t*256+q*64+a]
    return o
I=idx()
