import sys;sys.path[:0]=['tools']
import opdlib as L,time
from PIL import Image
im=Image.open(r'D:/hospi/RetroArch/screenshots/Jikkyou Powerful Pro Yakyuu S (Japan)-261222-203346.png').convert('RGB')
sx=1713/320; sy=1312/224
g=lambda x,y:im.getpixel((int(27+(x+.5)*sx),int((y+.5)*sy)))
M=[]
for y in range(174,198):
    r=''.join('#' if sum(g(x,y))<120 and g(x,y)[0]>g(x,y)[2] else 'W' if min(g(x,y))>230 else 'o' if g(x,y)[0]>150 and g(x,y)[1]<90 and g(x,y)[2]<40 else '.' for x in range(196,218)); M.append(r); print(y,r)
# タイプ 줄: 어두운 화소 무늬
rows=[r for r in M if '#' in r][-5:]; x0=min(r.index('#') for r in rows); pat=[(i,j) for j,r in enumerate(rows) for i,c in enumerate(r) if c=='#']; W=max(i for i,_ in pat)+1
pat=[(i-x0,j) for i,j in pat]; W-=x0; print(W,len(pat))
t=time.time(); 
for j in range(len(L.K)):
    if time.time()-t>50: print('여기까지',j); break
    f,i,n=L.K[j][0]; d,G=L.file(f); w=max(r[4]+r[2] for r in G[i])-min(r[4] for r in G[i]); h=max(r[5]+r[3] for r in G[i])-min(r[5] for r in G[i])
    if w>64 or h>40 or w<W: continue
    C,A=L.canvas(d,G[i])
    for y in range(h-4):
        for x in range(w-W+1):
            a=C[y+pat[0][1]][x+pat[0][0]]
            if a and all(C[y+q][x+p]==a for p,q in pat) and sum(C[y+q][x+p]==a for q in range(5) for p in range(W))<=len(pat)+3: print(j,f,i,w,h,(x,y),len(L.K[j]))
