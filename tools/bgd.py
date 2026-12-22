# -*- coding: utf-8 -*-
"""BGD = 배경 묶음: 0x10 부터 레이어 머리 0x30×n → [0000][묶음수×2 u8][정렬 u8] → 묶음마다 [조각 수 u16][배치 u16×256] → 여백 → 조각 그림(8비트 256 B / 4비트 128 B)"""
import struct,os
def load(path):
    d=open(path,'rb').read(); n=struct.unpack_from('>I',d,12)[0]; e=0x10+n*0x30; ns=d[e+2]//2
    L=[struct.unpack_from('>4B',d,0x10+i*0x30)+(d[0x1e+i*0x30]//2,struct.unpack_from('>I',d,0x2a+i*0x30)[0]) for i in range(n)]
    sz=128 if d[0x10]&3==1 else 256
    o=e+4; S=[]
    for i in range(ns):
        S.append((struct.unpack_from('>H',d,o)[0],o+2)); o+=0x202
    return d,L,S,o,sz
