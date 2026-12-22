# 테두리 줄이 원본과 달라진 그림 비교표(왼쪽 원본, 오른쪽 지금): python work/edge_sheet.py 출력폴더 [빌드폴더]
import sys;sys.path[:0]=['tools','work'];sys.stdout.reconfigure(encoding='utf-8')
import icoview as V,opdlib as L
from PIL import Image,ImageDraw
out=sys.argv[1]; B=sys.argv[2] if len(sys.argv)>2 else 'work/build/'; items=[]
for k in range(len(L.K)):
    if not L.K[k]: continue
    try: a,_,d,g=V.get('work/jp/',k); b=V.get(B,k)[0]
    except Exception: continue
    if a==b or len(a)!=len(b) or len(a[0])!=len(b[0]): continue
    H,W=len(a),len(a[0])
    if H<8 or W<8: continue
    n=0
    for E in ([(0,x) for x in range(W)],[(H-1,x) for x in range(W)],[(y,0) for y in range(H)],[(y,W-1) for y in range(H)]):
        c=[a[y][x] for y,x in E]
        if len(set(c))<=3 and 0 not in c: n+=sum(a[y][x]!=b[y][x] for y,x in E)
    if n:
        # 색은 구분용: 밝기 = 번호 순서(붙은 번호는 비슷한 회색), 1·241·247 류는 흰색
        items.append((k,a,b,n))
def ren(c,vals,z):
    im=Image.new('RGB',(len(c[0]),len(c))); q={v:i for i,v in enumerate(vals)}; m=max(1,len(vals)-1)
    im.putdata([(255,255,255) if v in(1,241,2,242) else tuple(int(255*((q[v]*s)%m)/m) for s in(1,3,5)) if v in q else (255,0,255) for r in c for v in r]); return im.resize((im.width*z,im.height*z),0)
def sheet(I,fn,z,cw,ch,col):
    im=Image.new('RGB',(cw*col,ch*((len(I)+col-1)//col)),(60,60,60)); D=ImageDraw.Draw(im)
    for n,(k,a,b,e) in enumerate(I):
        x,y=n%col*cw,n//col*ch; vals=sorted({v for r in a for v in r}); D.text((x,y),'%d (%d)'%(k,e),fill=(255,255,0)); w=len(a[0])*z
        im.paste(ren(a,vals,z),(x,y+12)); im.paste(ren(b,vals,z),(x+w+4,y+12) if 2*w+4<cw else (x,y+14+len(a)*z))
    im.save(fn); print(fn,len(I),im.size)
s=[t for t in items if len(t[1][0])<=24 and len(t[1])<=24]; m=[t for t in items if t not in s and len(t[1][0])<=56 and len(t[1])<=40]; l=[t for t in items if t not in s and t not in m]
sheet(s,out+'/e1.png',4,150,84,10); sheet(m[:48],out+'/e2.png',3,350,64,5); sheet(m[48:],out+'/e3.png',3,350,134,5); sheet(l,out+'/e4.png',2,720,180,2)
