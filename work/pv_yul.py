import sys;sys.path[:0]=['tools','work']
from PIL import Image,ImageDraw,ImageFont
import gfxlib as X
F=ImageFont.truetype('C:/Windows/Fonts/malgun.ttf',20)
TA='###.#.|#...#.|#...##|#...#.|###.#.|#...#.|#...#.|#...#.|###.#.|....#.|....#.|....#.'
Y={'가':'..##..|.#..#.|..##..|......|######|.#..#.|......|######|.....#|######|#.....|######',
   '나':'..##..|.#..#.|.#..#.|..##..|######|.#..#.|......|######|.....#|######|#.....|######'}
HR=['#.#','#.#','#.#','#.#','#.#','###','#.#','#.#','#.#','#.#','#.#'],['##.','#.#','#.#','#.#','#.#','##.','#.#','#.#','#.#','#.#','#.#']
a=Image.open('work/n3.png').convert('RGB'); box=(32,142,120,198)
def ink(r,x,y): return {(x+p,y+q) for q,l in enumerate(r) for p,c in enumerate(l) if c=='#'}
def draw(y):
    m=a.copy()
    for x0,x1,s in((40,54,39),(104,113,103)):
        for yy in range(161,175):
            for x in range(x0,x1): m.putpixel((x,yy),a.getpixel((s,yy)) if x!=53 or yy<172 else a.getpixel((x,yy)))
    for Q in (ink(TA.split('|'),41,162)|ink(Y[y].split('|'),47,162), ink(HR[0],105,162)|ink(HR[1],109,162)):
        for p,q in {(p+i,q+j) for p,q in Q for i,j in X.N8}: m.putpixel((p,q),(8,8,24))
        for p,q in Q: m.putpixel((p,q),(248,248,248))
    return m.crop(box)
rows=[('지금',a.crop(box))]+[(f'{k} 안',draw(k)) for k in Y]
s=Image.new('RGB',(900,3*595+260),(32,32,32)); D=ImageDraw.Draw(s); y=4
for t,i in rows: D.text((10,y),t,font=F,fill=(255,255,255)); s.paste(i.resize((880,560),0),(10,y+28)); y+=595
D.text((10,y),'화면에 보이는 크기에 가깝게(3배): 지금 / 가 / 나',font=F,fill=(255,255,255))
for n,(t,i) in enumerate(rows): s.paste(i.resize((264,168),0),(10+n*290,y+34))
s.save('미리보기/타율_HR_고친안2.png')
