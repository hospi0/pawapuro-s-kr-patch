import sys,os,json,hashlib;sys.path[:0]=['tools','work']
import opd,opd_sheet as O
from collections import Counter
from PIL import Image,ImageDraw
U=json.load(open('work/opd_groups.json')); shown=set(); allp={}; drop=Counter()
for f in sorted(x for x in os.listdir('work/jp') if x.endswith('.OPD')):
    r=opd.load('work/jp/'+f)
    if not r: continue
    d,rec=r; G=opd.groups(rec); okset={i for l in U.values() for (ff,i,n) in l if ff==f}
    for g in G:
        inn=g[0][0] in okset and O.asm(d,g) is not None if g[0][0] in okset else False
        for q in g:
            b=(q[2],q[3],q[1]&0x200,d[q[6]:q[6]+q[7]])
            if inn: shown.add(b)
            else: allp.setdefault(b,(f,g[0][0],q[0],q[1]))
m={b:v for b,v in allp.items() if b not in shown and len(set(b[3]))>2}
print('시트에 없는 조각',len(m),Counter((b[0],b[1],'4b' if b[2] else '8b') for b in m).most_common(15))
print(Counter(v[0] for v in m.values()).most_common(12))
im=Image.new('RGB',(1700,1200),(0,0,60)); dr=ImageDraw.Draw(im); x=y=mh=0;k=0
for b,v in sorted(m.items(),key=lambda t:(t[0][2]!=0,t[0][1],t[0][0])):
    w,h=b[:2]
    if b[2] and (w,h)==(16,16): continue
    if w*h<=64: continue
    px=[c for q in b[3] for c in(q>>4,q&15)] if b[2] else list(b[3]); mx=max(px)
    g=Image.new('L',(w,h)); g.putdata([0 if not c else 60+c*195//mx for c in px]); g=g.resize((w*2,h*2),0) if len(m)<900 else g; s=g.size
    if x+s[0]>1700: x=0;y+=mh+2;mh=0
    if y+s[1]>1200: print('넘침');break
    im.paste(g,(x,y)); x+=s[0]+2; mh=max(mh,s[1]);k+=1
im.crop((0,0,1700,min(1200,y+mh+4))).save('work/조각시트_빠진것.png'); print(k)
