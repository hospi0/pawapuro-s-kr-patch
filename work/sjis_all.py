import os,re,sys
sys.stdout.reconfigure(encoding='utf-8')
pat=re.compile(rb'(?:[\x81\x82\x83\x88-\x9f\xe0-\xea][\x40-\x7e\x80-\xfc]){3,}')
kana=re.compile('[ぁ-んァ-ヶー]')
for f in sorted(os.listdir('work/jp')):
    p='work/jp/'+f
    if not os.path.isfile(p) or f.startswith('S_SERIF'): continue
    d=open(p,'rb').read(); hit=[]
    for m in pat.finditer(d):
        try: t=m[0].decode('cp932')
        except: continue
        k=len(kana.findall(t))
        if k*2>=len(t) and len(set(t))>=3: hit.append((m.start(),t))
    if len(hit)>=2: print(f,len(d),'조각',len(hit),'글자',sum(len(t) for _,t in hit),' | '.join('%X:%s'%(o,t[:16]) for o,t in hit[:9]))
