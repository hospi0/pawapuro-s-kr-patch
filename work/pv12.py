# 확인용 폴더: 원본 | 지금(F: 설치판) | 고친 안(조각 합침까지 반영한, 실제로 찍힐 모습)
import sys,os;sys.path[:0]=['work','tools']
from budget import *
from PIL import Image,ImageDraw,ImageFont
OUT='미리보기/확인용_고친안/'; os.makedirs(OUT,exist_ok=True)
F=ImageFont.truetype('C:/Windows/Fonts/malgun.ttf',18)
GR=[('01_석세스',('SCS_',)),('02_선수등록_어레인지',('DAT_','SS_ARG')),('03_연습_조작설명',('SS_CMP','SS_MENU')),('04_경기중_타임',('SS_TIME','SS_TM')),('05_리그_페넌트',('SS_LEG','SS_PN','SS_JAP')),('06_경기결과_기록',('SS_BOARD','SS_REC','SS_SE')),('07_개인성적',('SS_TOP',))]
def go(name,pre):
    R=[]
    for n in sorted(Z.FIX):
        if not n.startswith(pre): continue
        f,k=n.split('#'); I,O,M=merged(n); N=cv('work/build_base/',f,int(k))
        ys=[y for y in range(256) if M[y]!=N[y]]; 
        if not ys: print('바뀐 것 없음',n); continue
        b=(0,max(0,min(ys)-10),256,min(256,max(ys)+11)); R.append((n,[pic(q,tp(n),b,2) for q in(I,N,M)]))
    pages=[[]];h=0
    for r in R:
        e=r[1][0].height+30
        if h+e>1500 and pages[-1]: pages.append([]);h=0
        pages[-1].append(r);h+=e
    c=0
    for p,L in enumerate(pages,1):
        g=Image.new('RGB',(3*516,34+sum(r[1][0].height+30 for r in L)),(40,40,40)); d=ImageDraw.Draw(g)
        for i,t in enumerate(('원본','지금','고친 안')): d.text((i*516+4,4),t,font=F,fill=(255,255,255))
        y=34
        for n,q in L:
            c+=1; d.text((4,y+2),'%d번 (%s)'%(c,n),font=F,fill=(255,230,0)); y+=26
            for i,x in enumerate(q): g.paste(x,(i*516,y))
            y+=q[0].height+4
        g.save(OUT+(name if len(pages)==1 else '%s_%d'%(name,p))+'.png')
    print(name,len(R),len(pages))
for a,b in GR:
    if len(sys.argv)<2 or a[:2] in sys.argv[1:]: go(a,b)
