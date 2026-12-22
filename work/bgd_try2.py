import sys;sys.path[:0]=['tools','work']
import bgd_try as G
from PIL import Image,ImageDraw
P=G.pal(True); out=Image.new('RGB',(3*400,2*300),(40,40,40)); d=ImageDraw.Draw(out)
for i,(m,w) in enumerate(((0x78,20),(0x76,20),(0x78,21),(0x78,22),(0x78,24),(0x78,16))):
    im=G.lay(m,0x87c,0,P,w,17); out.paste(im,(i%3*400,i//3*300+14)); d.text((i%3*400,i//3*300),'%X w%d'%(m,w))
out.save('work/bgd_층1.png')
import struct
w=struct.unpack('>1024H',G.x[0x78:0x878]); 
for r in range(0,340,20): print(' '.join('%3d'%v for v in w[r:r+20]))
