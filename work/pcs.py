import sys;sys.path[:0]=['tools','work']
import opdlib as L
from oview import rng
for j in rng(sys.argv[1]):
    f,i,n=L.K[j][0]; g=L.file(f)[1][i]; b=L.opd.head(L.file(f)[0])[3]; x0=min(r[4] for r in g); y0=min(r[5] for r in g)
    print(j,f,' '.join('%d,%d,%dx%d@%x'%(r[4]-x0,r[5]-y0,r[2],r[3],r[6]-b) for r in g)[:330])
