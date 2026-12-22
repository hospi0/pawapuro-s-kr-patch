import sys;sys.path[:0]=['tools']
from PIL import Image
import gfxbgd as G
G.JP='work/build/'; d,R=G.load('SS_LEG5'); I=G.canvas(d,R[0])
P=[(90,40,40),(255,255,255),(20,20,20)]+[((v*67)%200+55,(v*151)%200+55,(v*31)%200+55) for v in range(3,256)]
t=Image.new('RGB',(256,256)); t.putdata([P[v] for r in I for v in r]); t=t.crop((0,0,256,230)).resize((768,690),0)
a=Image.open('work/o2.png').crop((0,0,376,300)).resize((752,600),0); b=Image.open('work/o3.png')
im=Image.new('RGB',(1540,980)); im.paste(t,(0,0)); im.paste(a,(780,0)); im.paste(b,(0,696)); im.save('work/o4.png')
