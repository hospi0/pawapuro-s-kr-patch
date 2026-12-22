"""빌드 결과에서 원본과 똑같은(안 고친) 묶음만 시트로 → work/ol_*.png"""
import sys,struct,os,re;sys.path[:0]=['tools','work']
import opdlib as L
from oview import sheet
import glob
for p in glob.glob('work/ol_*.png'): os.remove(p)
SK=set(range(1788,1805))|set(range(2364,2375))|{2394}|set(range(2396,2412))|set(range(471,524))
it=[];n=0
for j in range(len(L.K)):
    if j in SK: continue
    f,i,_=L.K[j][0]; d,G=L.file(f); g=G[i]; C,A=L.canvas(d,g); same=True
    if os.path.exists('work/build/'+f):
        nd=open('work/build/'+f,'rb').read(); nb=L.opd.head(nd)[3]
        g2=[r[:4]+struct.unpack_from('>hh',nd,24+r[0]*12)+(nb+struct.unpack_from('>I',nd,28+r[0]*12)[0],r[7]) for r in g]; N,B=L.canvas(nd,g2); same=N==C
    if not same: continue
    n+=1; im=L.image(d,C,A,1)
    if im.height>300: im=im.crop((0,0,im.width,300))
    it.append((str(j),im))
it.sort(key=lambda t:(t[1].height//4,int(t[0]))); print('안 고친 묶음',n)
p=0;cur=[];x=y=mh=0
for t,q in it:
    w=max(q.width,len(t)*6)+5
    if x+w>1000: x=0;y+=mh+3;mh=0
    if y+q.height>1000: sheet(cur,'work/ol_%02d.png'%p,W=1000); p+=1;cur=[];x=y=mh=0
    cur.append((t,q)); x+=w; mh=max(mh,q.height+10)
sheet(cur,'work/ol_%02d.png'%p,W=1000); print(p+1)
