import sys;sys.path.insert(0,'tools');import sserif as Q
from collections import Counter
sys.stdout.reconfigure(encoding='utf-8')
# 줄 폭 분포: 09/1A/01/끝/목적지에서 끊어 칸 수(호칭·어미는 2칸 짐작 안 하고 빼고 표시)
d=open('work/jp/S_SERIFU.DAT','rb').read(); w=Q.walk(d)
C=Counter(); ex={}; cur='';
p=0
while p<len(d):
    k=w.kind[p]
    if p in w.targets or (k==2 and d[p] in(9,0x1A,1,2,6,7,0)) or k==1:
        if cur: C[len(cur)]+=1; ex.setdefault(len(cur),(hex(p),cur))
        cur=''
    if k==4: cur+=d[p:p+2].decode('cp932','replace'); p+=2
    else: p+=1
print(sorted(C.items()))
for n in sorted(ex)[-22:]: print(n,*ex[n])
