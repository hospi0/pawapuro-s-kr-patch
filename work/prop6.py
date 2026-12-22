# 리그 이름 입력판 «입력 OK» 고친 안(미리보기 전용)
import sys;sys.path[:0]=['tools','work']
import gfxlib as X
from prop4 import cv,S
from PIL import Image,ImageDraw,ImageFont
GL=['.##..# ####..# .##. #..#',    # 입 력 OK (8점 높이, 직접 찍음)
    '#..#.# ...#.## #..# #..#',
    '#..#.# ####..# #..# #.#.',
    '.##..# #....## #..# ##..',
    '.#...# ####..# #..# ##..',
    '.##### ....... #..# #.#.',
    '.#...# .###### #..# #..#',
    '.##### ......# .##. #..#']
def ok(I,O):
    for y in range(201,215):
        for x in range(192,224):
            d=min(x-192,223-x,y-201,214-y); O[y][x]=82 if d==0 else 84 if d==1 else 87
    Q=set()
    for y,l in enumerate(GL):
        x=195
        for k,c in enumerate(l.split(' ')): Q|={(x+i,204+y) for i,v in enumerate(c) if v=='#'}; x+=len(c)+(3 if k==1 else 1)
    R={(x+a,y+b) for x,y in Q for a,b in X.N8}|Q; assert all(194<=x<=221 and 203<=y<=212 for x,y in R)
    for x,y in R: O[y][x]=90
    for x,y in Q: O[y][x]=81
    return O
if __name__=='__main__':
    P=S['SS_LEG5#0']; I=cv('work/jp/','SS_LEG5',0);N=cv('work/build/','SS_LEG5',0); O=ok(I,[r[:] for r in N])
    ft=ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',24); im=Image.new('RGB',(1520,330),(60,60,60)); D=ImageDraw.Draw(im)
    for i,(t,Z) in enumerate((('원본',I),('지금',N),('고친 안',O))):
        m=Image.new('RGB',(256,256)); m.putdata([tuple(P[v]) for l in Z[:256] for v in l]); D.text((10+i*505,6),t,font=ft,fill=(255,255,255)); im.paste(m.crop((184,196,232,220)).resize((490,245),0),(10+i*505,44))
    im.save('미리보기/입력OK_고친안.png')
