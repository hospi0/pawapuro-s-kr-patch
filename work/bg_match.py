import sys,os,struct;sys.path[:0]=['tools','work']
import opd_match as M,tkan_in_states as T,vdp1_dump as V,dump_state as D
from collections import Counter
from PIL import Image,ImageDraw
SEL=[1,5,15,16,20,36,37,38,40,11,12,8]
BG={f:open('work/jp/'+f,'rb').read() for f in os.listdir('work/jp') if f.endswith('.BGD')}
s16=lambda v:v-65536 if v>32767 else v
def v2(d):
    i=d.find(b'\x04VRAM\0\0\x08\0'); i=d.find(b'\x04VRAM\0\0\x08\0',i+9); return d[i+9:i+9+0x80000]
if __name__=='__main__':
    im=Image.new('RGB',(4*480,3*360))
    for k,n in enumerate(SEL):
        d=T.load(n); a=v2(d); b=D.swap16(a); best=[]
        for f,x in BG.items():
            ch=[x[o:o+32] for o in range(0x200,len(x)-32,997)]; ch=[c for c in ch if len(set(c))>4]
            if not ch: continue
            for nm,m in(('그대로',a),('뒤집힘',b)): best.append((sum(c in m for c in ch)/len(ch),f,nm,len(ch)))
        best.sort(reverse=True)
        s=Image.open('work/user_state_1222/%d.png'%n).convert('RGB').resize((480,360)); dr=ImageDraw.Draw(s); v=M.vram(d); cm=Counter(); lx=ly=0; W=H=0
        for c in V.walk(v):
            q=struct.unpack_from('>8h',v,c['addr']+12); cm[c['comm']]+=1
            if c['comm']==9: W,H=q[4],q[5]
            if c['comm']==10: lx,ly=q[0],q[1]
            if c['comm'] in(0,1,2) and not c['ctrl']&0x4000 and not c['end']:
                w=((c['size']>>8)&63)*8;h=c['size']&255
                x0,y0=q[0]+lx,q[1]+ly; x1,y1=(x0+w,y0+h) if c['comm']==0 else (q[4]+lx,q[5]+ly)
                X=sorted((x0*480/352,x1*480/352));Y=sorted((y0*1.5,y1*1.5)); dr.rectangle((X[0],Y[0],X[1],Y[1]),outline=(0,255,0))
        print(n,'명령',dict(cm),'화면',W,H,'원점',lx,ly,'배경',[(round(p,2),f,m,t) for p,f,m,t in best[:3]])
        im.paste(s,(k%4*480,k//4*360))
    im.save('work/그림출처_화면.png')
