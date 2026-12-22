import sys,struct,re,json;sys.path.insert(0,'tools');import iso9660,cdmode1,sserif as Q,build as B,rogo_font as F
sys.stdout.reconfigure(encoding='utf-8')
i=iso9660.Iso('work/out/track1.bin'); fs={p.upper().lstrip('/'):(l,s) for p,l,s in i.walk()}
import os
diff=[f for f in fs if os.path.isfile("work/jp/"+f) and i.read(*fs[f])!=open('work/jp/'+f,'rb').read()]; print('달라진 파일',diff)
p=i.read(*fs['P_SCS.BIN']); r=i.read(*fs['ROGO.BIN']); code=B.cells(p)
cm=json.load(open('work/charmap.json',encoding='utf-8')); inv={v:c for c,v in cm.items()}
for a,b in {**B.KEEP,**B.REDRAW}.items(): inv[int.from_bytes(a.encode('cp932'),'big')]=b
inv[0x8140]=' '; bad=0; w0=json.load(open('work/wrapped.json',encoding='utf-8')); n=0
for f in 'UP':
    d=i.read(*fs['S_SERIF%s.DAT'%f]); w=Q.walk(d.rstrip(b'\0')+b'\0'); assert not w.err
    t=''
    for q in range(len(w.d)):
        if w.kind[q]==4:
            c=d[q]<<8|d[q+1]; n+=1
            if c not in inv or (c!=0x8140 and c not in code): bad+=1
            else: t+=inv[c]
    e=''.join(re.sub(r'\{111e\}','',v) and re.sub(r'\{[^}]*\}','',v) for k,v in w0.items() if k[0]==f)
    print(f,'글자',len(t),'원고와 글자 구성 같음',sorted(t)==sorted(e))
g=sum(F.encode(B.draw(c))==r[code[v]*64:code[v]*64+64] for c,v in cm.items() if c not in B.KEEP.values()); print('못 읽는 글자',bad,'/',n,'글꼴 칸 일치',g,'/',len(cm))
