import sys,struct;sys.path[:0]=['tools','work'];sys.stdout.reconfigure(encoding='utf-8')
import build_misc as M,lz,realpal as RP
from score import R
from PIL import Image,ImageDraw,ImageFont
c=dict(R)['CRAM0']; o=[0x80,0x90]; pal=[((x&31)*255//31,(x>>5&31)*255//31,(x>>10&31)*255//31) for x in struct.unpack_from('>2048H',c)]
new=M.chg(); d=open('work/jp/SS_CHGBG.CBG','rb').read(); F=ImageFont.truetype('C:/Windows/Fonts/malgun.ttf',18)
def im(u,b): g=Image.new('RGB',(256,224)); g.putdata([(0,150,60) if v==0 else pal[b+v] for t in u for v in(t>>4,t&15)]); return g.resize((768,672),0)
def old(k): q=0x20+(struct.unpack_from('>I',d,0xc+4*k)[0]&0x7fffffff); return lz.unpack(d,q+4,q+struct.unpack_from('<I',d,q)[0])[0]
B=int(sys.argv[1],16) if len(sys.argv)>1 else 0x750
g=Image.new('RGB',(1550,1410),(48,48,52)); D=ImageDraw.Draw(g)
for j,k in enumerate((0,3)):
    for i,(t,u) in enumerate((('원본',old(k)),('고친 뒤',new[k]))): D.text((i*778+6,j*705+3),t+(' (보통 회)' if k==0 else ' (7회)'),font=F); g.paste(im(u,B),(i*778,j*705+30))
g.save('미리보기/이번에_고친것/11_공수교대_점수판.png')
