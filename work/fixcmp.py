import sys,json;sys.path[:0]=['tools','work']
import build_bgd as B,gfxbgd as G,opdlib as L,gfx_opd_sp as Q
from PIL import Image
S={n:e['pal'] for e in json.load(open('work/bgset.json',encoding='utf-8')) for n in e['names']}
def cv(root,f,k): G.JP=root; d,R=G.load(f); return G.canvas(d,R[k])
def pic(I,P,b,s): t=Image.new('RGB',(256,256)); t.putdata([tuple(P[v]) for l in I for v in l]); t=t.crop(b); return t.resize((t.width*s,t.height*s),0)
im=Image.new('RGB',(1640,1100),(60,60,60)); y=0
for f,k,b,s in (('SS_ARG0',1,(174,36,244,76),7),('SS_ARG1',0,(20,155,250,200),2),('SS_CMP2',0,(44,60,212,164),3)):
    G.JP='work/jp/'; r=B.one(f); open(f'work/build/{f}.BGD','wb').write(r[1]); print(f,[x for x in r[3] if '합침' in map(str,x) or '되읽기' in str(x)])
    for i,root in enumerate(('work/jp/','work/before_half/','work/build/')):
        t=pic(cv(root,f,k),S.get(f'{f}#{k}') or G.pals(f)[k],b,s); im.paste(t,(i*545,y))
    o=cv('work/before_half/',f,k); v=cv('work/build/',f,k); D=[(x,q) for q in range(256) for x in range(256) if o[q][x]!=v[q][x]]; print(len(D),min(x for x,_ in D),min(q for _,q in D),max(x for x,_ in D),max(q for _,q in D)); y+=b[3]*s-b[1]*s+10
for i,j in enumerate((102,2539)):
    f,a,n=L.K[j][0]; d,g=L.file(f); C,A=L.canvas(d,g[a]); O=Q.plate(C)
    im.paste(L.image(d,C,A,8),(i*545,y)); im.paste(L.image(d,O,A,8),(i*545+265,y))
for i,j in enumerate((1089,1090)):
    f,a,n=L.K[j][0]; d,g=L.file(f); C,A=L.canvas(d,g[a]); O=Q.typ(C); _,A=L.canvas(d,g[a]); A2=[[q or (0,None,g[a][0][1]) for q in r] for r in A]
    im.paste(L.image(d,C,A2,8),(1100+i*270,y)); im.paste(L.image(d,O,A2,8),(1100+i*270+134,y))
im.save('work/o1.png')
