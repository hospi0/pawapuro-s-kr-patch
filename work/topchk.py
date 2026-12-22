import sys,struct;sys.path[:0]=['tools']
import bgd,bgset as B,opd
from PIL import Image
rgb=lambda c:tuple(((c>>s)&31)*255//31 for s in(0,5,10))
im=Image.new('RGB',(5*258,4*258))
for r,f in enumerate(('SS_TOP1','SS_TOP2','SS_TOP3','SS_TOP4')):
    d,L,S,o,sz=bgd.load('work/jp/%s.BGD'%f); b=((o+3)&~3)+4; q=open('work/jp/%s.OPD'%f,'rb').read(); n,e,p,_=opd.head(q); P=[rgb(c) for c in struct.unpack_from('>256H',q,e+4+(1 if p>1 else 0)*512)]; j=0
    for k,(n,m) in enumerate(S):
        z=128 if 1<=k<=4 else 256
        if z==256 and n>1:
            print(f,k,n,hex(b),'0번 빈칸',not any(d[b:b+256])); I=B.canvas(d,m,b,256); g=Image.new('RGB',(256,256)); g.putdata([P[v] if v else (90,90,90) for y in I for v in y]); im.paste(g,(j*258,r*258)); j+=1
        b+=n*z
    print(f,'끝 여분',len(d)-b)
im.save('work/top.png')
# 다른 파일도 크기 맞는지
import os
for f in sorted(os.listdir('work/jp')):
    if f.endswith('.BGD'):
        d,L,S,o,sz=bgd.load('work/jp/'+f); b=((o+3)&~3)+4
        x=len(d)-b-sum(n for n,m in S)*sz
        if x!=8 and x!=10: print(f,'여분',x,[hex(l[0]) for l in L],[n for n,m in S],sz)
