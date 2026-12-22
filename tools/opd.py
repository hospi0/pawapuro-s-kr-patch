# -*- coding: utf-8 -*-
"""OPD = 스프라이트 조각 묶음 (2026-12-22 확정, 압축 없음)
  +0x00 10000000 · +0x04 크기(LE) · +0x08 1 · +0x0C 끝 위치 · +0x10 조각 수 n(BE)
  +0x14 조각 12 B × n : 속성 u16 · 폭 u8 · 높이 u8 · x s16 · y s16 · 그림 주소 u32(그림 시작 기준)
        속성 0x2000 = 그림, 0x0200 = 4비트(없으면 8비트), 0x4000 = 묶음의 마지막 조각
  E=0x14+12n : 색표 수 p u32 → 색표 512 B × p → 그림 크기 u32 → 그림"""
import os,struct
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def head(d):
    n=struct.unpack_from('>I',d,16)[0]; e=0x14+12*n; p=struct.unpack_from('>I',d,e)[0]
    return n,e,p,e+4+p*512+4
def load(path):
    d=open(path,'rb').read(); r=load_b(d); return None if r is None else (d,r)
def load_b(d):
    if d[:4]!=b'\x10\0\0\0' or struct.unpack_from('>I',d,8)[0]!=1: return None
    n,e,p,base=head(d); size=struct.unpack_from('>I',d,base-4)[0] if base<=len(d) else -1
    if p>64 or base+size>len(d) or size<0: return None
    out=[]
    for i in range(n):
        f,w,h,x,y,o=struct.unpack_from('>HBBhhI',d,20+i*12)
        if not f&0x2000 or not w or not h or w%8: continue
        s=w*h//(2 if f&0x200 else 1)
        if o+s>size: continue
        out.append((i,f,w,h,x,y,base+o,s))
    return out
def groups(rec):
    g=[];cur=[];last=None
    for r in rec:
        if cur and r[0]!=last+1: g.append(cur);cur=[]
        cur.append(r);last=r[0]
        if r[1]&0x4000: g.append(cur);cur=[]
    if cur: g.append(cur)
    return g
