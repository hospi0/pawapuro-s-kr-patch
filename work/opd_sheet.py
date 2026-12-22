import sys,os,struct,json,hashlib;sys.path[:0]=['tools','work']
import opd
from collections import defaultdict
from PIL import Image,ImageDraw
def asm(d,g):
    n,e,p,base=opd.head(d)
    x0=min(-r[4] for r in g) if 0 else min(r[4] for r in g);y0=min(r[5] for r in g);W=max(r[4]+r[2] for r in g)-x0;H=max(r[5]+r[3] for r in g)-y0
    if W>330 or H>260: return None
    im=Image.new('RGB',(W,H),(128,128,128));px=im.load()
    for i,f,w,h,x,y,o,s in reversed(g):
        v9=f&0x1ff
        if f&0x200:
            C=[(0,0,0),(255,255,255),(20,20,20)]+[(k*16,)*3 for k in range(3,16)]
        else:
            k=(v9&15) if v9<16 else (v9>>4); k=k if k<p else 0
            t=struct.unpack_from('>256H',d,e+4+k*512) if p else [j*0x421>>3 for j in range(256)]
            C=[tuple(((c>>z)&31)*8 for z in(0,5,10)) for c in t]
        for q in range(w*h):
            v=(d[o+q//2]>>(0 if q&1 else 4))&15 if f&0x200 else d[o+q]
            if v: px[x-x0+q%w,y-y0+q//w]=C[v]
    return im
def work(f):
    r=opd.load('work/jp/'+f)
    if not r: return f,[]
    d,rec=r; out=[]
    for g in opd.groups(rec):
        a=sum(q[2]*q[3] for q in g)
        if a<192: continue
        if len(g)==1 and g[0][1]&0x200 and g[0][2]==16 and g[0][3]==16: continue
        if sum(len(set(d[q[6]:q[6]+q[7]]))>2 for q in g)==0: continue
        k=hashlib.md5(b''.join(struct.pack('>4h',q[2],q[3],q[4]-g[0][4],q[5]-g[0][5])+d[q[6]:q[6]+q[7]] for q in g)).hexdigest()
        out.append((k,g[0][0],len(g)))
    return f,out
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    fs=[f for f in sorted(os.listdir('work/jp')) if f.endswith('.OPD')]
    U={}; 
    with ProcessPoolExecutor(6) as ex:
        for f,o in ex.map(work,fs):
            for k,i,n in o: U.setdefault(k,[]).append((f,i,n))
    print('고유 묶음',len(U)); json.dump(U,open('work/opd_groups.json','w'))
    im=Image.new('RGB',(1800,1240)); dr=ImageDraw.Draw(im); x=y=mh=0; p=0; cache={}; nm={}
    items=[]
    for j,(k,l) in enumerate(U.items()):
        f,i,n=l[0]
        if f not in cache: d,rec=opd.load('work/jp/'+f); cache={f:(d,{g[0][0]:g for g in opd.groups(rec)})}
        d,G=cache[f]; q=asm(d,G[i])
        if q is None: continue
        items.append((j,f,i,q))
    items.sort(key=lambda t:(t[3].height,))
    for j,f,i,q in items:
        w=max(q.width,20)+3
        if x+w>1800: x=0;y+=mh+2;mh=0
        if y+q.height+10>1240: im.save('work/조각시트_%d.png'%p); p+=1; im=Image.new('RGB',(1800,1240)); dr=ImageDraw.Draw(im); x=y=mh=0
        dr.text((x,y-1),str(j),fill=(255,255,0)); im.paste(q,(x,y+10)); nm[j]=(f,i); x+=w; mh=max(mh,q.height+10)
    im.save('work/조각시트_%d.png'%p); print('시트',p+1,'항목',len(items))
