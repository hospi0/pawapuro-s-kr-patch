import sys;sys.path[:0]=['tools','work']
from prop4 import cv,S
from PIL import Image,ImageDraw,ImageFont
F=ImageFont.truetype('C:/Windows/Fonts/malgun.ttf',15)
L=[('SS_LEG3',0,(6,8,50,86),'리그 팀 엔트리'),('SS_ARG2',1,(136,12,176,56),'어레인지 데이터 저장'),('SS_CMP3',0,(4,54,92,100),'타격 연습 배구'),('SS_CMP3',0,(100,60,252,100),'타격 연습 능력 띠'),
('SS_CMP4',0,(116,140,252,176),'투구 연습 스태·제구'),('SCS_TSU0',2,(4,168,246,210),'투구 폼 칠판'),('SCS_MINT',1,(4,8,250,56),'석세스 투수 상태판'),('SCS_MINY',1,(4,8,250,56),'석세스 야수 상태판'),
('SCS_SAVE',0,(20,86,232,122),'석세스 저장 칸'),('SCS_SAVE',0,(20,184,232,216),'석세스 처음부터'),('SCS_MINT',6,(140,140,246,240),'능력 필요 안내'),('SCS_MINT',5,(10,4,250,64),'능력 상승'),
('SCS_LTSU',1,(98,116,250,140),'구종 포인트'),('SS_BOARD',0,(0,8,70,46),'경기 결과'),('SS_MENU7',0,(4,4,130,120),'조작 설명 A'),('SS_MENU7',1,(4,4,130,130),'조작 설명 B'),
('SS_PNEND',4,(50,24,204,160),'페넌트 끝'),('SS_MENU0',0,(170,180,230,204),'메인 메뉴 작은 로고'),('SS_PNT64',2,(56,40,130,92),'대전표 무승부'),('SS_PNT6',2,(56,204,250,220),'대전표 맨 아랫줄'),
('SS_PNT5',0,(4,4,60,100),'오늘 경기'),('SS_PNT9',0,(4,20,60,110),'일본 시리즈'),('SS_PNT3',0,(4,56,240,82),'센트럴 팀 이름'),('SS_SEHAI',0,(4,8,236,86),'배구 기록'),
('SS_SEHAI',0,(4,96,130,146),'배구 구종'),('SS_TOP2',5,(78,36,256,54),'투수 성적 머리'),('SS_TOP3',6,(0,36,176,54),'타격 성적 머리'),('SS_TOP3',5,(78,36,256,54),'타격 성적 머리 앞'),
('SS_TIME5',0,(118,140,250,206),'오늘 성적'),('SS_JAP_1',0,(10,4,250,120),'일본 제일'),('SS_PNT10',0,(80,8,170,40),'개인 타이틀'),('SCS_SEB',1,(14,24,240,112),'등번호 정하기'),('SS_TOP1',0,(50,2,250,38),'개인 성적 타격 편'),('SS_TIME6',4,(0,2,250,40),'오늘 성적(경기 중)'),('SS_PNT7',0,(20,120,220,205),'페넌트 이어하기')]
def pic(M,p,b,z): m=Image.new('RGB',(len(M[0]),len(M))); m.putdata([tuple(p[v]) for l in M for v in l]); c=m.crop(b); return c.resize((c.width*z,c.height*z),0)
T=[]
for n,k,b,t in L:
    p=S[f'{n}#{k}']; z=3 if b[2]-b[0]<=130 else 2; a,c=(pic(cv(r,n,k),p,b,z) for r in('work/jp/','work/build/')); T.append((t,a,c))
W=1560; pg=0; im=Image.new('RGB',(W,1500),(40,40,40)); D=ImageDraw.Draw(im); x=y=mh=0
for i,(t,a,c) in enumerate(T):
    side=a.width<=390; w=a.width*2+8 if side else a.width; h=a.height if side else a.height*2+4
    if x+w>W: x=0;y+=mh+26;mh=0
    if y+h+22>1500: im.save(f'work/more_{pg}.png'); pg+=1; im.paste((40,40,40),(0,0,W,1500)); x=y=mh=0
    D.text((x+2,y),f'{i+1}. {t}',font=F,fill=(255,255,0)); im.paste(a,(x,y+20)); im.paste(c,(x+a.width+6,y+20) if side else (x,y+24+a.height)); x+=w+14; mh=max(mh,h)
im.save(f'work/more_{pg}.png'); print(pg+1)
