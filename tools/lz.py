# -*- coding: utf-8 -*-
"""CP_* 등 압축 풀이. +0 u32 LE = 압축 크기(추정), 그 뒤 명령:
 00~7F 앞쪽 복사 길이 (c>>2)+2, 거리 (c&3)<<8|다음 · 80~BF 그대로 c&3F 개 · C0~DF 같은 값 반복 · E0~FE 0 반복 (c&1F)+2 · FF n = 0 반복 n+2"""
import struct
K=2  # CP_GAME1.OPD 로 확정(풀린 크기 = 머리 크기, 끝 여백 8)
def unpack(d,p=4,end=None,log=None):
    o=bytearray(); end=len(d) if end is None else end
    while p<end:
        c=d[p];p+=1
        if log is not None: log[c>>5]=log.get(c>>5,0)+1
        if c<0x80:
            q=(c&3)<<8|d[p];p+=1;n=(c>>2)+2
            if q==0 or q>len(o): raise ValueError('거리 %x @%x 출력 %x'%(q,p-2,len(o)))
            for _ in range(n): o.append(o[-q])
        elif c<0xC0:
            n=c&0x3f
            if n==0: raise ValueError('80 @%x 출력 %x'%(p-1,len(o)))
            o+=d[p:p+n];p+=n
        elif c<0xE0: o+=bytes([d[p]])*((c&0x1f)+2);p+=1
        elif c==0xFF: o+=bytes(d[p]+K);p+=1
        else: o+=bytes((c&0x1f)+2)
    return bytes(o),p
