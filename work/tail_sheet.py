import sys,os,json,hashlib;sys.path[:0]=['tools','work']
import bgd_sheet as G, bgd_sheet2 as S
from PIL import Image,ImageDraw
own=json.load(open('work/bg_own.json'))['own']
im=Image.new('RGB',(1800,1300),(120,120,120)); dr=ImageDraw.Draw(im); x=y=mh=0; seen=set(); p=0
for f in G.F:
    d,L,r,b,sz=G.sets(f); t=d[b+8:]
    if len(t)<sz: continue
    k=hashlib.md5(t).digest(); n=len(t)//sz; dup=k in seen; seen.add(k)
    print(f,'조각',n,sz,'같음' if dup else '')
    if dup: continue
    st=next((v[0] for q,v in own.items() if q.startswith(f+'#') or q.startswith(f[:-4]+'#')),1); P=S.pal(st)
    rows=(n+15)//16; g=Image.new('RGB',(256,rows*16),(60,60,60)); px=g.load()
    for i in range(n):
        for q in range(4):
            for a in range(64):
                if sz==256: v=t[i*256+q*64+a]
                else: v=t[i*128+q*32+a//2]; v=(v>>(0 if a&1 else 4))&15
                if v: px[i%16*16+(q&1)*8+a%8,i//16*16+(q>>1)*8+a//8]=P[v&2047]
    if x+260>1800: x=0;y+=mh+3;mh=0
    if y+g.height+12>1300: im.save('work/배경꼬리_%d.png'%p);p+=1;im.paste((120,120,120),(0,0,1800,1300));x=y=mh=0
    dr.text((x,y),f+'(%d)'%st,fill=(255,255,0)); im.paste(g,(x,y+11)); x+=259; mh=max(mh,g.height+11)
im.save('work/배경꼬리_%d.png'%p); print('장',p+1)
