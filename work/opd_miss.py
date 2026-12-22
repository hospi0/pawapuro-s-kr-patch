import sys,os;sys.path[:0]=['tools','work']
import opd_match as M,tkan_in_states as T,vdp1_dump as V
from collections import Counter,defaultdict
from concurrent.futures import ProcessPoolExecutor
from PIL import Image,ImageDraw
SEL=[1,5,15,16,20,36,37,38,40,11,12,8]
def scan(f):
    d=open('work/jp/'+f,'rb').read(); return f,{h:d.find(b) for h,b in W.items() if b in d}
def init(w): 
    global W; W=w
if __name__=='__main__':
    ix=M.index(); R=dict(map(M.st,SEL)); W={}; own=defaultdict(set)
    for n,o in R.items():
        for w,h,m,c,x,y,b in o:
            if (w,h,hash(b)) not in ix and len(set(b))>2: W[hash(b)]=b; own[hash(b)].add((n,w,h,m))
    fs=[f for f in os.listdir('work/jp') if os.path.isfile('work/jp/'+f) and not f.endswith(('.STR','.CPK','.PCM'))]
    found=defaultdict(dict)
    with ProcessPoolExecutor(6,initializer=init,initargs=(W,)) as ex:
        for f,r in ex.map(scan,fs,chunksize=8):
            for h,a in r.items(): found[h][f]=a
    for n in SEL:
        z=[h for h in W if any(t[0]==n for t in own[h])]; g=[h for h in z if h in found]
        print(n,'못찾은 고유',len(z),'파일에 있음',len(g),Counter(f for h in g for f in found[h]).most_common(3),'없음',Counter(next(t for t in own[h] if t[0]==n)[1:] for h in z if h not in found).most_common(5))
    # 화면 위 표시
    im=Image.new('RGB',(4*480,3*360))
    for k,n in enumerate(SEL):
        s=Image.open('work/user_state_1222/%d.png'%n).convert('RGB').resize((480,360)); d=ImageDraw.Draw(s)
        lx=ly=0
        v=M.vram(T.load(n))
        for c in V.walk(v):
            X=c['x']-65536 if c['x']>32767 else c['x']; Y=c['y']-65536 if c['y']>32767 else c['y']
            if c['comm']==10: lx,ly=X,Y
            if c['comm']==0 and not c['ctrl']&0x4000:
                w=((c['size']>>8)&63)*8;h=c['size']&255;m=(c['pmod']>>3)&7;q=w*h//2 if m<2 else w*h
                b=v[c['srca']*8:c['srca']*8+q]
                if not any(b): continue
                col=(0,255,0) if (w,h,hash(b)) in ix else (255,255,0) if hash(b) in found else (255,0,0)
                x=(X+lx)*480/352;y=(Y+ly)*360/240; d.rectangle((x,y,x+w*480/352-1,y+h*1.5-1),outline=col)
        d.text((3,3),str(n),fill=(255,0,0)); im.paste(s,(k%4*480,k//4*360))
    im.save('work/그림출처_화면.png')
