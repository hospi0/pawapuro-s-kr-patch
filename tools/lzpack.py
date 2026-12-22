# -*- coding: utf-8 -*-
"""lz.unpack 의 짝: 가장 짧은 명령 열을 고르는 압축기(동적 계획). pack(b) → 명령 바이트(머리 4B 제외)"""
import lz
def pack(b):
    n=len(b); C=[0]*(n+1); W=[None]*n; r=[0]*(n+1)
    for i in range(n-1,-1,-1): r[i]=r[i+1]+1 if i+1<n and b[i+1]==b[i] else 1
    M=[0]*n; Q=[0]*n; m=0
    for i in range(1,n):
        m=max(m-1,0)
        q=Q[i-1] if m>=2 else 0
        while m<33 and i+m<n:
            k=b.rfind(b[i:i+m+1],max(0,i-1023),i+m)
            if k<0 or k>=i: break
            m+=1; q=i-k
        if m>=2 and q==0: q=i-b.rfind(b[i:i+m],max(0,i-1023),i+m-1)
        M[i]=m; Q[i]=q
    for i in range(n-1,-1,-1):
        e=min(31,n-i); s=C[i+1:i+e+1]; best=1<<60
        for k,c in enumerate(s,1):
            c+=k+1
            if c<best: best=c; w=(0,k)
        if M[i]>=2:
            s=C[i+2:i+M[i]+1]; c=min(s)
            if c+2<=best: best=c+2; w=(1,2+len(s)-1-s[::-1].index(c))
        R=r[i]
        if R>=2:
            if b[i]==0:
                s=C[i+2:i+min(R,32)+1]; c=min(s)
                if c+1<=best: best=c+1; w=(2,2+len(s)-1-s[::-1].index(c))
                if R>32:
                    s=C[i+2:i+min(R,257)+1]; c=min(s)
                    if c+2<best: best=c+2; w=(3,2+len(s)-1-s[::-1].index(c))
            else:
                s=C[i+2:i+min(R,32)+1]; c=min(s)
                if c+2<=best: best=c+2; w=(4,2+len(s)-1-s[::-1].index(c))
        C[i]=best; W[i]=w
    o=bytearray(); i=0
    while i<n:
        t,k=W[i]
        if t==0: o.append(0x80|k); o+=b[i:i+k]
        elif t==1:
            q=i-b.rfind(b[i:i+k],max(0,i-1023),i+k-1); assert 0<q<1024 and b[i-q:i-q+min(k,q)]==b[i:i+min(k,q)]; o+=bytes([(k-2)<<2|q>>8,q&255])
        elif t==2: o.append(0xE0|k-2)
        elif t==3: o+=bytes([0xFF,k-2])
        else: o+=bytes([0xC0|k-2,b[i]])
        i+=k
    o=bytes(o); assert lz.unpack(o,0,len(o))[0]==b; return o
