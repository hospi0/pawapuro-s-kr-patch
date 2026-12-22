import sys,os,json;sys.path[:0]=['tools','work']
import opd,opd_sheet as O
from PIL import Image,ImageDraw
U=json.load(open('work/opd_groups.json')); cache={}; it=[]
def gray(d,g):
    x0=min(r[4] for r in g);y0=min(r[5] for r in g);W=max(r[4]+r[2] for r in g)-x0;H=max(r[5]+r[3] for r in g)-y0
    im=Image.new('L',(W,H),0);px=im.load()
    vals=[v for r in g for v in d[r[6]:r[6]+r[7]] if v] if not g[0][1]&0x200 else [15]
    lo,hi=min(vals),max(vals)
    for i,f,w,h,x,y,o,s in reversed(g):
        for q in range(w*h):
            v=(d[o+q//2]>>(0 if q&1 else 4))&15 if f&0x200 else d[o+q]
            if v: px[x-x0+q%w,y-y0+q//w]=50+(v-lo)*205//max(1,hi-lo) if not f&0x200 else 50+v*13
    return im
for j,(k,l) in enumerate(U.items()):
    f,i,n=l[0]
    if f not in cache: d,rec=opd.load('work/jp/'+f); cache={f:(d,{g[0][0]:g for g in opd.groups(rec)})}
    d,G=cache[f]; q=O.asm(d,G[i])
    if q is None: print('너무 큼',j,f,i); continue
    p=[c for c in q.getdata() if c!=(128,128,128)]
    if p and sum(max(c)<30 for c in p)>.85*len(p): it.append((j,gray(d,G[i])))
print('검게 나온 묶음',len(it)); it.sort(key=lambda t:(t[1].height,t[0]))
im=Image.new('RGB',(1750,1250),(0,0,60)); dr=ImageDraw.Draw(im); x=y=mh=0;p=0
for j,g in it:
    if g.height<=50: g=g.resize((g.width*2,g.height*2),0)
    if x+g.width>1750: x=0;y+=mh+2;mh=0
    if y+g.height+10>1250: im.save('work/검은묶음_%d.png'%p);p+=1;im.paste((0,0,60),(0,0,1750,1250));x=y=mh=0
    dr.text((x,y),str(j),fill=(255,255,0)); im.paste(g,(x,y+10)); x+=max(g.width,26)+3; mh=max(mh,g.height+10)
im.save('work/검은묶음_%d.png'%p); print('장',p+1)
