import sys;sys.path[:0]=['work','tools']
from smallopd import *
from PIL import Image,ImageDraw,ImageFont
F=ImageFont.truetype('C:/Windows/Fonts/malgun.ttf',15); OUT='미리보기/확인용_고친안/'
im=Image.new('RGB',(10*154,34+(len(ALL)+9)//10*92),(40,40,40)); d_=ImageDraw.Draw(im); d_.text((4,6),'칸마다 왼쪽 = 원본(지금도 이대로 나옴), 오른쪽 = 고친 안',font=F,fill='white')
for n,i in enumerate(ALL):
    d,C,Ad=piece(i); O=new(i); x,y=n%10*154,34+n//10*92; d_.text((x+4,y),'%d번'%(n+1),font=F,fill=(255,230,0)); im.paste(L.image(d,C,Ad,4),(x+4,y+22)); im.paste(L.image(d,O,Ad,4),(x+76,y+22))
im.save(OUT+'08_작은글자조각.png')
KY=['#'*22]*4+['.'*17+'#####']*3+['#'*22]*4+['.'*17+'#####']*2+['.'*22]*2+['...#####......#####....']*6+['#'*22]*5   # 쿄: ㅋ 다리와 ㅛ 두 기둥을 떼어 놓음
k=2211; f,i,_=L.K[k][0]; A3=[]
for s in('work/jp/','work/build/'):
    L.SRC=s; L.file.cache_clear(); d,G=L.file(f); C,Ad=L.canvas(d,G[i]); A3.append(L.image(d,C,Ad,4))
N=[r[:] for r in C]
for y in range(44,73): N[y]=[0]*len(N[y])
Q={(x+5,y+45) for y,r in enumerate(KY) for x,c in enumerate(r) if c=='#'}
for dx in(1,0):
    for x,y in N8(Q): N[y+dx][x+dx]=5
for x,y in Q: N[y][x]=1
A3.append(L.image(d,N,Ad,4))
g=Image.new('RGB',(470,34+max(a.height for a in A3)),(40,40,40)); q=ImageDraw.Draw(g)
for n,(a,t) in enumerate(zip(A3,('원본','지금','고친 안'))): q.text((n*156+4,6),t,font=F,fill='white'); g.paste(a,(n*156+4,34))
g.save(OUT+'09_오프닝_도쿄돔.png')
