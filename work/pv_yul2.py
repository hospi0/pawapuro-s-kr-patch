# 타율 그림(227·235) 확인: 빌드된 BPD 바이트를 받은 화면(work/n3.png)에 그대로 얹음
import sys;sys.path[:0]=['work','tools']
import bpd; from bpsheet import dec
from PIL import Image,ImageDraw,ImageFont
J,P,N=bpd.load(),bpd.load('work/bpd_before_yul.bin'),bpd.load('work/build/SS_BPD00.BPD')
print('바뀐 그림',[k for k in range(N[1]) if dec(N,k)!=dec(P,k)])
a=Image.open('work/n3.png').convert('RGB')
w,h,v=dec(P,227)[:3]; best=min((sum((min(a.getpixel((x+i%w,y+i//w)))<200) if c==1 else (max(a.getpixel((x+i%w,y+i//w)))>70) for i,c in enumerate(v) if c in(1,2)),x,y) for y in range(140,190) for x in range(20,120)); print('화면 속 227 자리(어긋난 점,x,y)',best,'/',sum(c in(1,2) for c in v))
_,x0,y0=best; m=a.copy()
hr=dec(N,116)[2]
V=dec(N,227)[2]
for i,c in enumerate(v):
    if c and i%w<17: m.putpixel((x0+i%w,y0+i//w),a.getpixel((x0-1,y0+i//w)))
for i,c in enumerate(V):
    if c: m.putpixel((x0+i%w,y0+i//w),(248,248,248) if c==1 else (8,8,24))
F=ImageFont.truetype('C:/Windows/Fonts/malgun.ttf',18); g=Image.new('RGB',(1430,520),(40,40,40)); d=ImageDraw.Draw(g)
for i,(t,q) in enumerate((('예전 화면',a),('고친 안(빌드된 «타율.» 그림 그대로, HR 은 예전 화면이라 «홈»)',m))): d.text((i*715+5,4),t,font=F); g.paste(q.crop((32,142,120,180)).resize((704,304),0),(i*715,30))
C=[(0,130,90),(255,255,255),(16,16,16)]+[(200,60,0)]*253
for k,x1,s1 in((227,5,150),(235,480,300)):
    for i,s in enumerate((J,P,N)): w,h,v=dec(s,k)[:3]; q=Image.new('RGB',(w,h)); q.putdata([C[c] for c in v]); g.paste(q.resize((w*5,h*5),0),(x1+i*s1,350))
    d.text((x1,440),'%d번: 원본 / 지금 / 고친 안'%k,font=F)
g.save('미리보기/확인용_고친안/20_타율_소수점그림.png')
