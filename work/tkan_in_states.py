import sys,zlib,struct,re,os
from concurrent.futures import ProcessPoolExecutor
k=open('work/jp/T_KAN.BIN','rb').read()
def g4(n):
    o=b''
    for y in range(16):
        w=k[n*32+y*2]|k[n*32+y*2+1]<<8; v=0
        for x in range(8): v=v<<4|((w>>(14-2*x))&3)
        o+=struct.pack('>I',v)
    return o
sw=lambda b:bytes(b[i^1] for i in range(len(b)))
def load(n):
    d=open('work/user_state_1222/%d.state'%n,'rb').read()
    if d[:8]==b'#RZIPv\x01#':
        o=20;out=b''
        while o<len(d):
            s=struct.unpack_from('<I',d,o)[0]; out+=zlib.decompress(d[o+4:o+4+s]); o+=4+s
        return out
    return d
def one(n):
    d=load(n); r={}
    raw=k[0x114*32:0x114*32+128]
    r['글꼴 원본']=any(d.find(x)>=0 for x in (raw,sw(raw)))
    for enc,f in (('반쪽4bpp',lambda b:b),('반쪽4bpp뒤집힘',sw)):
        hit=[g for g in range(0x100,0x4E8) if (p:=f(g4(g)))[8:52] in d]
        r[enc]=(len(hit),[hex(h) for h in hit[:8]])
    pa=[g for g in range(0x100,0x4E8,2) if sw(b''.join(g4(g)[i:i+4]+g4(g+1)[i:i+4] for i in range(0,64,4)))[16:96] in d]
    r['한글자16폭']=(len(pa),[hex(h) for h in pa[:6]])
    return n,len(d),r
if __name__=='__main__':
    with ProcessPoolExecutor(6) as ex:
        for x in ex.map(one,range(1,44)): print(*x)
