import re,sys;sys.path.insert(0,'tools');import compact as C,merge_ko as M
from collections import Counter
rows=[l.rstrip('\n').split('\t') for l in open('work/tsv/success.tsv',encoding='utf-8')][1:]
def raw(p):
    n=0
    for seg in re.split('[＼／]',re.sub(r'\[\d+\]','',p)):
        L=len(seg.replace('@','이름이름').replace('&','나나').replace('~','어미')); n+=max(1,-(-L//15))
    return n
D=Counter();O=Counter();bad=[]
for i,t,k in rows:
    a=re.split('[｜¶]',C.comp(t)[0]); b=re.split('[｜¶]',C.comp(k)[0].replace('‥','.'))
    for x,y in zip(a,b):
        if y.endswith('／'): y=y[:-1]
        if x.endswith('／'): x=x[:-1]
        r=raw(x); m=len(M.lines(y)); O[r]+=1; D[m-r]+=1
        if m>r and m>2: bad.append((m-r,i,r,m,y))
print('원문 줄 수 분포',sorted(O.items())); print('번역-원문 줄 차이',sorted(D.items())); print('3줄 이상이면서 늘어난 쪽',len(bad))
for b in sorted(bad,reverse=True)[:45]: print(*b)
