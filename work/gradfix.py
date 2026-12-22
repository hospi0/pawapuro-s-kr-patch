# 줄 어긋난 그라데이션 색 정리: 바뀐 점의 색 c 가 세로 그라데이션 색인데 그 줄 원본 둘레에는 거의 없고(≤2점), 같은 무리의 다른 색 d 가 그 줄 바탕이면 d 로
from collections import Counter
def grads(I):                             # 세로로 색 번호가 1씩 이어지는 무리(가로 4점 이상 줄)만 그라데이션 색으로 인정
    P=set(); H,W=len(I),len(I[0])
    for y in range(H-3):
        for x in range(0,W-3):
            c=I[y][x]
            if c<8 or any(I[y][x+k]!=c for k in(1,2,3)): continue
            for d in(1,2,3):
                e=I[y+d][x]
                if e!=c:
                    if abs(e-c)==1 and e>>4==c>>4 and all(I[y+d][x+k]==e for k in(1,2,3)): P.add((min(c,e),max(c,e)))
                    break
    S=set()
    for a,b in P: S|={a,b}
    return {c for c in S if (c-1,c) in P or (c,c+1) in P} if len(P)>=3 else set(), P
def fam(c,P):
    lo=hi=c
    while (lo-1,lo) in P: lo-=1
    while (hi,hi+1) in P: hi+=1
    return (lo,hi)
def fix(I,O):
    S,P=grads(I); out=[]
    if not S: return O,out
    F={c:fam(c,P) for c in S}; N=[r[:] for r in O]
    for y in range(len(I)):
        if I[y]==O[y]: continue
        for x in range(len(I[0])):
            c=O[y][x]
            if c==I[y][x] or c>>4==0: continue
            lohi=F.get(c) or F.get(c-1) or F.get(c+1)      # 테두리 음영(무리 바로 바깥 색)도 포함
            if not lohi or lohi[1]-lohi[0]<3: continue
            w=Counter(v for v in I[y][max(0,x-24):x+25] if lohi[0]<=v<=lohi[1])
            if not w: continue
            d,k=w.most_common(1)[0]
            if d!=c and k>=5 and I[y][max(0,x-24):x+25].count(c)<=2: N[y][x]=d; out.append((x,y,'%02x>%02x'%(c,d)))
    return N,out
