"""python work/onew.py 출력 배율 번호들 → 원본/결과(빌드 파일) 나란히"""
import sys,struct;sys.path[:0]=['tools','work']
import opdlib as L
from oview import sheet,rng
from PIL import Image
FCP=[(0,0,0)]+[((v*67)%200+55,(v*151)%200+55,(v*31)%200+55) for v in range(1,256)]
s=int(sys.argv[2]); it=[]
for j in rng(sys.argv[3]):
    for at in ([int(sys.argv[5])] if len(sys.argv)>5 else [0]):
        f,i,n=L.K[j][at]; d,G=L.file(f); g=G[i]; C,A=L.canvas(d,g); nd=open('work/build/'+f,'rb').read(); nb=L.opd.head(nd)[3]
        g2=[r[:4]+struct.unpack_from('>hh',nd,24+r[0]*12)+(nb+struct.unpack_from('>I',nd,28+r[0]*12)[0],r[7]) for r in g]; N,B=L.canvas(nd,g2); P=FCP if len(sys.argv)>4 and sys.argv[4]=='x' else None
        a,b=L.image(d,C,A,s,P),L.image(d,N,B,s,P); q=Image.new('RGB',(max(a.width,b.width),a.height+b.height+2),(255,0,0)); q.paste(a,(0,0)); q.paste(b,(0,a.height+2)); it.append((str(j),q))
sheet(it,sys.argv[1])
