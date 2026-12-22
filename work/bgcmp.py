import sys;sys.path[:0]=['tools']
import gfxbgd as G
from PIL import Image
im=Image.new('RGB',(1536,930))
for i,(f,k,b) in enumerate((('SS_ARG1',0,(0,150,256,225)),('SS_PNT5',2,(0,150,256,225)),('SS_PNT5',3,(0,150,256,225)),('SS_ARG0',1,(0,0,256,75)))):
    G.JP='work/jp/'; P=G.pals(f)
    for j,r in enumerate(('work/jp/','work/build/')):
        G.JP=r; d,R=G.load(f); I=G.canvas(d,R[k]); p=P[min(k,len(P)-1)]
        t=Image.new('RGB',(256,256)); t.putdata([p[v] for l in I for v in l]); t=t.crop(b).resize((768,225),0); im.paste(t,(j*768,i*230))
im.save('work/o1.png')
