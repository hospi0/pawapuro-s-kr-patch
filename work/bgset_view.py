import sys,json;sys.path[:0]=['tools','work']
import bgset as B
from PIL import Image,ImageDraw,ImageFont
R=json.load(open('work/bgset.json')); f=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',11)
for p in range(0,len(R),9):
    im=Image.new('RGB',(3*520,3*526)); dr=ImageDraw.Draw(im)
    for i,r in enumerate(R[p:p+9]):
        d,L,s,b,sz=B.S.sets(r['file']); n,m,bb=s[r['k']]; I=B.canvas(d,m,bb,sz); g=Image.new('RGB',(256,256)); g.putdata([tuple(r['pal'][v]) if v else (120,120,120) for q in I for v in q]); g=g.resize((512,512),0); X=i%3*520;Y=i//3*526
        im.paste(g,(X,Y+13)); dr.text((X,Y),'[%d] %s +%d scr%s n%d %dbit'%(p+i,r['names'][0],len(r['names'])-1,r['screen'],r['n'],8 if sz==256 else 4),font=f,fill=(255,255,0))
        for q,(x0,y0,x1,y1) in enumerate(r['boxes']):
            dr.rectangle((X+x0*2-1,Y+13+y0*2-1,X+x1*2,Y+13+y1*2),outline=(255,0,0)); dr.text((X+x0*2,Y+13+y0*2-6),str(q),font=f,fill=(255,0,0),stroke_width=1,stroke_fill=(255,255,255))
    im.save('work/bv_%d.png'%(p//9))
print((len(R)+8)//9)
