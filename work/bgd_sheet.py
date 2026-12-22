import sys,os,struct,json;sys.path[:0]=['tools','work']
import bgd,tkan_in_states as T,dump_state as D,bg_match as B
from concurrent.futures import ProcessPoolExecutor
from collections import defaultdict
from PIL import Image,ImageDraw,ImageFont
F=[f for f in sorted(os.listdir('work/jp')) if f.endswith('.BGD')]
def sets(f):
    d,L,S,o,sz=bgd.load('work/jp/'+f); b=((o+3)&~3)+4; r=[]
    for n,m in S: r.append((n,m,b)); b+=n*sz
    return d,L,r,b,sz
def st(n):
    d=T.load(n); v=D.swap16(B.v2(d)); i=d.find(b'\x04CRAM\0\x10\0\0'); cr=D.swap16(d[i+9:i+9+4096]); hit=[]
    for f in F:
        x,L,S,e,sz=sets(f)
        for k,(c,m,b) in enumerate(S):
            t=[x[b+i*sz:b+i*sz+sz] for i in range(1,c)]; t=[a for a in t if len(set(a))>3]
            if len(t)<8: continue
            q=sum(a in v for a in t)/len(t)
            if q>.9: hit.append((round(q,2),f,k))
    return n,hit,cr
def render(d,m,b,sz,P,bank):
    im=Image.new('RGB',(256,256),(120,120,120)); px=im.load()
    for k in range(256):
        n=struct.unpack_from('>H',d,m+k*2)[0]&0xfff
        for q in range(4):
            for y in range(8):
                for z in range(8):
                    if sz==256: o=b+n*256+q*64+y*8+z; v=d[o] if o<len(d) else 0
                    else: o=b+n*128+q*32+y*4+z//2; v=(d[o]>>(4 if z%2==0 else 0))&15 if o<len(d) else 0
                    if v: px[k%16*16+(q&1)*8+z,k//16*16+(q>>1)*8+y]=P[(bank*256+v)&2047]
    return im
if __name__=='__main__':
    with ProcessPoolExecutor(6) as ex: R=list(ex.map(st,range(1,44)))
    own=defaultdict(list)
    for n,h,cr in R:
        print(n,[(a,f[:-4],k) for a,f,k in h])
        for a,f,k in h: own[f+'#%d'%k].append(n)
    json.dump({'own':own,'cram':{n:cr.hex() for n,h,cr in R}},open('work/bg_own.json','w'))
