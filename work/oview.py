"""python work/oview.py 출력 배율 번호들(1-5,7…) [폭]  → 원본 묶음 확대"""
import sys;sys.path[:0]=['tools','work']
import opdlib as L
from PIL import Image,ImageDraw
def rng(s): return [k for q in s.split(',') for k in (range(int(q.split('-')[0]),int(q.split('-')[1])+1) if '-' in q else [int(q)])]
def sheet(items,out,W=1500,Hmax=1500):
    im=Image.new('RGB',(W,4000),(0,60,0)); d=ImageDraw.Draw(im); x=y=mh=0
    for t,q in items:
        if x+q.width>W: x=0;y+=mh+3;mh=0
        d.text((x,y-1),t,fill=(255,255,0)); im.paste(q,(x,y+10)); x+=max(q.width,len(t)*6)+5; mh=max(mh,q.height+10)
    im.crop((0,0,W,min(4000,y+mh+2))).save(out)
if __name__=='__main__':
    s=int(sys.argv[2]); it=[]
    for j in rng(sys.argv[3]):
        f,C,A=L.cv(j); it.append((f'{j} {f[:-4]}x{len(L.K[j])} {len(C[0])}x{len(C)}',L.image(L.file(f)[0],C,A,s,[(0,0,0)]+[((v*67)%200+55,(v*151)%200+55,(v*31)%200+55) for v in range(1,256)] if len(sys.argv)>4 else None)))
    sheet(it,sys.argv[1])
