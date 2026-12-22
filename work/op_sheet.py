import sys,os;sys.path[:0]=['tools','work']
import bgd,bgd_sheet as G
from PIL import Image,ImageDraw
im=Image.new('RGB',(1820,1100),(0,0,60)); dr=ImageDraw.Draw(im); x=y=0
P=[(0,0,0)]+[((i*37)%200+55,(i*91)%200+55,(i*53)%200+55) for i in range(1,2048)]
GP=[(v&255,)*3 for v in range(2048)]
for f in sorted(os.listdir('work/unlz')):
    if not f.startswith('SS_O') or not f.endswith('CBG'): continue
    d,L,S,o,sz=bgd.load('work/unlz/'+f); b=((o+3)&~3)+4
    tot=sum(n for n,m in S); print(f,[n for n,_ in S],sz,'남음',len(d)-b-tot*sz)
    for k,(n,m) in enumerate(S):
        g=G.render(d,m,b,sz,GP,0).resize((180,180)); b+=n*sz
        if x+181>1820: x=0;y+=192
        if y+190>1100: break
        dr.text((x,y),f[3:-4]+'#%d'%k,fill=(255,255,0)); im.paste(g,(x,y+10)); x+=181
im.save('work/오프닝배경.png')
