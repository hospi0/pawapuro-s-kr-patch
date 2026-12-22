import sys;sys.path[:0]=['tools','work']
import build_opd as B,opdlib as L
from PIL import Image
R=B.parse() if hasattr(B,'parse') else None
im=Image.new('RGB',(1500,420),(150,130,240)); y=8
col={224:(0,0,64),225:(248,248,150),226:(248,192,0),230:(248,130,0),231:(248,170,170),253:(200,60,0),237:(200,64,0),241:(248,248,248),242:(48,0,0)}
def dr(C,x,y,s):
    for b,r in enumerate(C):
        for a,v in enumerate(r):
            if v: im.paste(col.get(v,(90,90,90)),(x+a*s,y+b*s,x+a*s+s,y+b*s+s))
for i,j in enumerate((1092,1093,1089,1090)):
    f,C,A,O,PX=B.one(j,R[j],[]); dr(C,8,y,6) if i<2 else dr(C,900+(i-2)*220,8,6); dr(O,420,y,6) if i<2 else dr(O,900+(i-2)*220,120,6); y+=110
    if j==1092: print(*(' '.join('%3d'%v for v in r[26:44]) for r in O),sep='\n')
im.save('work/o1.png')
