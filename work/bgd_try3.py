import sys;sys.path[:0]=['tools','work']
import bgd_try as G
from PIL import Image,ImageDraw
P=G.pal(True); out=Image.new('RGB',(3*270,2*290),(40,40,40)); d=ImageDraw.Draw(out)
x=G.x
for i,cb in enumerate((0x278,0x27c,0x378,0x37c,0x478,0x47c)):
    im=G.lay(0x78,cb,0,P,16,17); out.paste(im,(i%3*270,i//3*290+12)); d.text((i%3*270,i//3*290),hex(cb)); print(hex(cb),'0번 조각 빈칸?',not any(x[cb:cb+256]))
out.resize((1620,1160),0).save('work/bgd_층1.png')
