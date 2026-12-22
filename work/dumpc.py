import sys; sys.path[:0]=['tools']
import gfxbgd as G
def dump(nm,b):
    f,k=nm.split('#'); d,R=G.load(f); I=G.canvas(d,R[int(k)]); x0,y0,x1,y1=b
    s=sorted({I[y][x] for y in range(y0,y1) for x in range(x0,x1)}); m={c:'.abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'[i] if i<53 else '?' for i,c in enumerate(s)}
    print(nm,b,{v:k for k,v in m.items()})
    for y in range(y0,y1): print('%3d '%y+''.join(m[I[y][x]] for x in range(x0,x1)))
for a in sys.argv[1:]:
    n,b=a.split('@'); dump(n,tuple(map(int,b.split(','))))
