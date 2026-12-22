import sys,random;sys.path.insert(0,'tools');import sserif as Q
sys.stdout.reconfigure(encoding='utf-8')
def ops(d,w):
    """명령 열(포인터는 목적지의 순번으로) — 위치 무관 비교용"""
    heads=[p for p in range(len(d)) if w.kind[p] in(2,4) or (w.kind[p]==1 and p in w.ptrs)]
    idx={p:i for i,p in enumerate(heads)}; idx[len(d)]=len(heads); r=[]
    for i,p in enumerate(heads):
        e=heads[i+1] if i+1<len(heads) else len(d)
        b=bytearray(d[p:e]); t=None
        for o in range(p,e):
            if o in w.ptrs: b[o-p:o-p+3]=b'PPP'; t=idx.get(w.ptrs[o],'명령속')
        r.append((bytes(b),t))
    return r
W={}
for f in 'UP':
    d=open('work/jp/S_SERIF%s.DAT'%f,'rb').read(); w=Q.walk(d); W[f]=(d,w)
    bad=[hex(t) for t in w.targets if t<len(d) and w.kind[t] in(3,5)]
    print(f,'오류',len(w.err),[('%05X'%e[0],e[1]) for e in w.err][:12],'죽은 대본',len(w.orphans),'명령 속 목적지',bad[:10],'남은 9:',w.kind.count(9))
    b,_=Q.rebuild(d,w,{}); print('  무변경 왕복',b==d)
    random.seed(7); R=Q.runs(d,w); new={}
    for a,e in R:
        if random.random()<.5: new[a]=(e-a,'가'.encode('cp949')*random.randrange(1,9))
    b,mp=Q.rebuild(d,w,new); w2=Q.walk(b)
    print('  늘린 크기',len(b),'오류',len(w2.err),'목적지 일치',all(w2.ptrs.get(mp.get(o,-1)) == mp[t] or o not in mp for o,t in w.ptrs.items()), '포인터 수',len(w.ptrs),len(w2.ptrs),'글 조각',len(R))
