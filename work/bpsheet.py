"""python work/bpsheet.py 출력 배율 번호들 [파일2] → 색 구분 임시 색"""
import sys,struct;sys.path[:0]=['tools','work']
import bpd,lz
from oview import sheet,rng
from PIL import Image
def dec(L,k):
    D,n,T,B0=L; a,w,h,o,z=T[k]
    if o==0xffffffff: return None
    if o>>31: p=B0+(o&0x7fffffff); r=lz.unpack(D,p+4,p+struct.unpack_from('<I',D,p)[0])[0]
    else: r=D[B0+o:B0+o+w*h//(1 if a>>15 else 2)]
    v=list(r) if a>>15 else [q for c in r for q in(c>>4,c&15)]
    return w,h,v
if __name__=='__main__':
    P=[(90,40,40),(255,255,255),(20,20,20)]+[((v*67)%200+55,(v*151)%200+55,(v*31)%200+55) for v in range(3,256)]; s=int(sys.argv[2]); it=[]
    LL=[bpd.load(p) for p in (sys.argv[4:] or ['work/jp/SS_BPD00.BPD'])]
    for k in rng(sys.argv[3]):
        G=[]
        for L in LL:
            q=dec(L,k)
            if q: g=Image.new('RGB',q[:2]); g.putdata([P[c] for c in q[2][:q[0]*q[1]]]); G.append(g.resize((q[0]*s,q[1]*s),0))
        if G:
            m=Image.new('RGB',(G[0].width,sum(g.height+2 for g in G)-2),(255,0,0)); y=0
            for g in G: m.paste(g,(0,y)); y+=g.height+2
            it.append((str(k),m))
    sheet(it,sys.argv[1])
