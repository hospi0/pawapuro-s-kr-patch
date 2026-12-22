# -*- coding: utf-8 -*-
"""선수 이름 표: 이름 = 반쪽 글자 번호 u16 × 6 (T_KAN.BIN 8x16, 04FF = 빈칸). 뒤에 능력치.
  python tools/names.py  → work/선수이름_*.png 시트"""
import struct,os,sys
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
k=open(os.path.join(ROOT,'work/jp/T_KAN.BIN'),'rb').read()
def half(n): return [[((k[n*32+y*2]|k[n*32+y*2+1]<<8)>>(14-2*x))&3 for x in range(8)] for y in range(16)]
def ok(w):
    """6칸이 이름으로 말이 되는가"""
    if all(x==0x4ff for x in w): return False
    if any(not(x<0xA0 or 0x100<=x<0x4E8 or x==0x4ff) or x==0 for x in w): return False
    i=0; good=0
    while i<6:
        x=w[i]
        if x==0x4ff or x<0xA0: i+=1; continue
        if x>=0x3D0: i+=1; good+=1; continue           # 반쪽 묶음(외국인 이름)
        if x&1 or i==5 or w[i+1]!=x+1: return False
        good+=1; i+=2
    return good>0
def find(d):
    out=[];o=0
    while o+12<=len(d):
        w=struct.unpack_from('>6H',d,o)
        if ok(w): out.append((o,w)); o+=12
        else: o+=2
    return out
def sheet(r,path,C=9):
    from PIL import Image,ImageDraw
    im=Image.new('RGB',(C*92,(len(r)+C-1)//C*18),(60,70,150)); dr=ImageDraw.Draw(im)
    for i,(o,ws) in enumerate(r):
        X=i%C*92; Y=i//C*18; dr.text((X,Y+3),'%05X'%o,fill=(255,255,0))
        for j,n in enumerate(ws):
            if n==0x4ff: continue
            for y,row in enumerate(half(n)):
                for x,v in enumerate(row):
                    if v: im.putpixel((X+36+j*8+x,Y+y),(255,255,255) if v==1 else (20,20,20))
    im.resize((im.width*2,im.height*2),0).save(path); return im.size
if __name__=='__main__':
    from collections import Counter
    J=os.path.join(ROOT,'work/jp')
    for f in sorted(os.listdir(J)):
        q=os.path.join(J,f)
        if not os.path.isfile(q) or f=='T_KAN.BIN': continue
        r=find(open(q,'rb').read())
        if len(r)<4: continue
        print(f,len(r),hex(r[0][0]),hex(r[-1][0]),'고유',len({w for _,w in r}),Counter(b[0]-a[0] for a,b in zip(r,r[1:])).most_common(5))
        if f=='0.BIN': 
            for n in range(0,len(r),270): sheet(r[n:n+270],os.path.join(ROOT,'work/선수이름_0BIN_%d.png'%(n//270)))
