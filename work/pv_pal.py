import sys,struct;sys.path[:0]=['tools','work']
import bpd,lz,bgd_sheet2 as S
from PIL import Image,ImageDraw
D,n,T,B0=bpd.load(); raw=struct.unpack_from('>512H',D,16+12*n+4); rgb=lambda c:tuple(((c>>s)&31)*255//31 for s in(0,5,10))
def dec(k):
    a,w,h,o,z=T[k]; p=B0+(o&0x7fffffff); x=lz.unpack(D,p+4,p+struct.unpack_from('<I',D,p)[0])[0]; return w,h,[q for c in x for q in(c>>4,c&15)]
w,h,v=dec(273); 
print('행별 값',[max(set(r),key=r.count) for r in ([c for c in v[y*w:y*w+w] if c] or [0] for y in range(h))]); print('쓰는 값',sorted(set(v)))
C=[('BPD%d'%b,[rgb(c) for c in raw[b*16:b*16+16]]) for b in range(32)]
seen=set()
for s in (25,26,27,28,29,30,31,32,43):
    P=S.pal(s)
    for b in range(128):
        q=tuple(P[b*16:b*16+16])
        if q in seen or len(set(q))<6: continue
        seen.add(q); C.append(('화%d#%x'%(s,b),list(q)))
def smooth(q):
    u=[c for c in sorted(set(v)) if c]; return sum(sum(abs(a-b) for a,b in zip(q[u[i]],q[u[i+1]])) for i in range(len(u)-2))/len(u)
def lum(q): return len({q[c] for c in set(v) if c})
G=C[:32]+sorted([c for c in C[32:] if lum(c[1])>5],key=lambda c:smooth(c[1]))[:38]
im=Image.new('RGB',(7*232,10*84),(40,120,60)); d=ImageDraw.Draw(im)
for i,(nm,q) in enumerate(G):
    g=Image.new('RGB',(w,h),(40,120,60)); g.putdata([q[c] if c else (40,120,60) for c in v]); x=i%7*232;y=i//7*84; im.paste(g,(x,y+12)); d.text((x,y),'%s %.0f'%(nm,smooth(q)),fill=(255,255,255))
im.save('work/홈런색_후보.png'); print(len(C))
