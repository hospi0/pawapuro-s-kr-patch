# -*- coding: utf-8 -*-
"""SS_CHGDM.TBP(경기 시작·끝 소개 그림 43장) 읽기. +0x0C 항목 수, +0x10 (속성 u32, 자리 u32 bit31=압축)×n, 그림 크기 u32, 그림(LE 크기+lz), 끝 표시 3"""
import struct,lz
def load(p='work/jp/SS_CHGDM.TBP'):
    d=open(p,'rb').read(); u=lambda o:struct.unpack_from('>I',d,o)[0]; n=u(12); T=[(u(16+8*k),u(20+8*k)) for k in range(n)]; B=16+8*n+4; R=[]
    for a,o in T:
        p=B+(o&0x7fffffff); assert o>>31; R.append(lz.unpack(d,p+4,p+struct.unpack_from('<I',d,p)[0])[0])
    return d,T,B,R
