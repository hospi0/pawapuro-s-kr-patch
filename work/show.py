import sys;sys.path.insert(0,'tools');import sserif as Q
from collections import Counter
sys.stdout.reconfigure(encoding='utf-8')
d=open('work/jp/S_SERIFU.DAT','rb').read(); w=Q.walk(d)
def dump(a,b):
    p=a; s=''
    while p<b:
        k=w.kind[p]
        if p in w.targets: s+='\n%05X: '%p
        if k==4: s+=d[p:p+2].decode('cp932','replace'); p+=2
        elif k==2:
            n=1
            while p+n<len(d) and w.kind[p+n] in(3,) : n+=1
            s+='{%s}'%d[p:p+n].hex(); p+=n
        else: s+='<%s>'%d[p:p+3].hex(); p+=3
    return s
print(dump(0x26D,0x700)); print(dump(0x6900,0x6C00)); print(dump(0x13540,0x13800)[:1500]); print(dump(0x13FD1,0x14260))
prev=Counter();nxt=Counter();cnt=Counter()
for p in range(len(d)):
    if w.kind[p]==2:
        c=d[p];cnt[c]+=1
        n=1
        while p+n<len(d) and w.kind[p+n]==3:n+=1
        if p and w.kind[p-1]==5: prev[c]+=1
        if p+n<len(d) and w.kind[p+n]==4: nxt[c]+=1
print('코드: 횟수/앞이 글자/뒤가 글자')
print('  '.join('%02X:%d/%d/%d'%(c,cnt[c],prev[c],nxt[c]) for c in sorted(cnt)))
