import sys,json;sys.path.insert(0,'tools');import sserif as Q,extract as X
sys.stdout.reconfigure(encoding='utf-8')
rows=[l.rstrip('\n').split('\t') for l in open('work/tsv/success.tsv',encoding='utf-8')][1:]
loc=json.load(open('work/tsv/success_loc.json'))
enc=lambda c:b'\x88\x9f' if '가'<=c<='힣' else b'\x81\x40'   # 크기만 보는 가짜 2바이트 글자
for f in 'UP':
    d=open('work/jp/S_SERIF%s.DAT'%f,'rb').read(); w=Q.walk(d); new={}
    for i,t,k in rows:
        for g,a,b in loc[i]:
            if g==f: new[a]=(b-a,X.encode(k,enc))
    b,mp=Q.rebuild(d,w,new); w2=Q.walk(b)
    print(f,'단위',len(new),'원본',len(d),'번역본',len(b),'차이',len(b)-len(d),'오류',len(w2.err),'포인터',len(w.ptrs),len(w2.ptrs),'목적지 일치',all(w2.ptrs[mp[o]]==mp[t] for o,t in w.ptrs.items()))
