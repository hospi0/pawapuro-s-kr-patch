import sys,os;sys.path[:0]=['tools','work']
import opd
from PIL import Image,ImageDraw
P={}; small={}
for f in sorted(x for x in os.listdir('work/jp') if x.endswith('.OPD')):
    r=opd.load('work/jp/'+f)
    if not r: continue
    d,rec=r
    for g in opd.groups(rec):
        for a,q in enumerate(g):
            hid=any(max(q[4],p[4])<min(q[4]+q[2],p[4]+p[2]) and max(q[5],p[5])<min(q[5]+q[3],p[5]+p[3]) for p in g[:a])
            b=(q[2],q[3],q[1]&0x200,d[q[6]:q[6]+q[7]])
            if len(set(b[3]))<3: continue
            if hid and q[2]*q[3]>=128: P.setdefault(b,(f,q[0]))
            if len(g)==1 and q[1]&0x200 and q[2]==q[3]==16: small.setdefault(b,(f,q[0]))
print('가려진 조각',len(P),'16x16 낱글자',len(small))
def sheet(D,name,sc):
    im=Image.new('RGB',(1700,1250),(0,0,60)); x=y=mh=0; p=0; dr=ImageDraw.Draw(im)
    for b,v in sorted(D.items(),key=lambda t:(t[0][1],t[0][0],t[1])):
        w,h=b[:2]; px=[c for q in b[3] for c in(q>>4,q&15)] if b[2] else list(b[3]); mx=max(px)
        g=Image.new('L',(w,h)); g.putdata([0 if not c else 60+c*195//mx for c in px]); g=g.resize((w*sc,h*sc),0)
        if x+g.width>1700: x=0;y+=mh+2;mh=0
        if y+g.height>1250: im.save('work/%s_%d.png'%(name,p));p+=1;im.paste((0,0,60),(0,0,1700,1250));x=y=mh=0
        im.paste(g,(x,y)); x+=g.width+2; mh=max(mh,g.height)
    im.save('work/%s_%d.png'%(name,p)); print(name,p+1)
sheet(P,'겹친조각',1); sheet(small,'낱글자16',2)
