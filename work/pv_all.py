# 미리보기/이번에_고친것/ : 원본 · 고치기 전(직전 설치판) · 고친 뒤
import sys,os,struct,glob,re;sys.path[:0]=['tools','work'];sys.stdout.reconfigure(encoding='utf-8')
import icoview as V,plates as P,opdlib as L,realpal as RP,iso9660,success_icons as IC
from PIL import Image,ImageDraw,ImageFont
OUT='미리보기/이번에_고친것/'; os.makedirs(OUT,exist_ok=True); PV='work/prev_build/'; os.makedirs(PV,exist_ok=True)
if not os.listdir(PV):
    b=iso9660.Iso('work/T1_prev.bin')
    for p,l,s in b.walk():
        n=p.strip('/')
        if n.upper().endswith('.OPD') or n.upper() in('SS_BPD00.BPD',): open(PV+n,'wb').write(b.read(l,s))
F=ImageFont.truetype('C:/Windows/Fonts/malgun.ttf',18); FS=ImageFont.truetype('C:/Windows/Fonts/malgun.ttf',14)
sc=open('work/jp/SCS_M_C1.BIN','rb').read(); SP=RP.bank(sc[0xC50:0xC50+512],0,False)
CR={f.replace('\\','/').split('/')[-1]:c for f,c in RP.load().items() if '1222' in f and c}; AP=RP.bank(CR['10.state'],1)
def tmp(c):      # 실제 색표를 못 찾은 판: 임시 색(파란 띠)
    p=[(90,90,90)]*256; r=P.plate(c); a=c[1][1]
    for i in range(8): p[(a+i)&255]=(150-i*9,185-i*11,245-i*10)
    for v,q in((1,(255,255,255)),(17,(255,255,255)),(97,(255,255,255)),(241,(255,255,255)),(33,(20,20,70)),(23,(20,20,70)),(18,(20,20,70)),(20,(70,85,150)),(28,(70,85,150)),(29,(225,235,255)),(30,(60,80,150)),(31,(120,155,225)),(16,(40,60,160))): p[v]=q
    return p
def sheet(fn,title,ks,pal,z,col,new=None,ori='work/jp/'):
    T=[]
    for k in ks:
        a=V.get('work/jp/',k)[0]; b=V.get(PV,k)[0]; n=new(k,a) if new else V.get('work/build/',k)[0]; T.append((k,a,b,n))
    cw=max(len(t[1][0]) for t in T)*z+14; h=max(len(t[1]) for t in T)*z+6; ch=3*h+16; X0=92; im=Image.new('RGB',(X0+cw*col,44+ch*((len(T)+col-1)//col)),(48,48,52)); D=ImageDraw.Draw(im); D.text((8,8),title,font=F,fill=(255,255,255))
    for i,(k,*q) in enumerate(T):
        x,y=X0+i%col*cw,44+i//col*ch; p=pal(q[0]) if callable(pal) else pal
        if i%col==0:
            for j,s in enumerate(('원본','고치기 전','고친 뒤')): D.text((8,y+j*h+h//2-12),s,font=F,fill=((190,190,190),(255,140,140),(140,255,160))[j])
        for j,c in enumerate(q): im.paste(V.render(c,p,z),(x,y+j*h))
    im.save(OUT+fn); print(fn,im.size)
if __name__=='__main__':
    sheet('1_포지션_스타팅오더.png','스타팅 오더 포지션 칸 (DH 는 손대지 않음)',[*range(1282,1291),1302,1303],AP,8,6,P.new)
    sheet('2_포지션_선수등록.png','선수 등록 쪽 포지션 칸 두 벌 (아래 벌은 세로로 눌린 그림)',[*range(5,12),*range(181,188)],SP,8,7,P.new)
    sheet('3_특수능력_이름표.png','특수능력 이름표',P.TAG[:12],SP,5,5,P.new)
    sheet('3_특수능력_아래단추.png','특수능력 화면 아래 단추',[419,420],SP,6,1,P.new)
    sheet('4_설정값.png','설정 값 (색은 임시, 모양만 봐 주세요)',list(P.SHD)+[*range(2047,2054),*range(2075,2087),2509,2510],tmp,5,6,P.new)
    sheet('5_구단이름표.png','구단·어레인지 이름표 (색은 임시, 모양만 봐 주세요)',list(P.TEAM)+list(P.ARR),tmp,5,7,P.new)
    sheet('6_석세스_아이콘.png','석세스 아이콘',[532,533,534,536,537,538],SP,8,6)
    sheet('7_석세스_자칭단추.png','자칭 고르기 단추',list(IC.JA),SP,5,6)
    import plates2 as Q
    def tm2(c):
        p=[((v*3)%256,)*3 for v in range(256)]
        for v,q in {1:(255,255,255),241:(255,255,255),81:(255,255,255),118:(255,255,255),17:(255,255,255),2:(16,16,48),23:(16,16,48),82:(16,16,48),126:(16,16,48),33:(16,16,48),8:(60,85,150),9:(225,235,255),10:(60,80,150),11:(120,155,225),95:(120,155,225),94:(60,80,150),93:(225,235,255),92:(80,105,180),90:(30,40,90),124:(120,155,225),187:(120,155,225),184:(90,115,190),185:(225,235,255),186:(60,80,150),203:(235,150,140),200:(200,110,105),201:(255,225,220),202:(150,70,70),20:(75,95,165),21:(225,235,255),22:(60,80,150),242:(16,16,48),25:(255,210,90),91:(48,48,52),88:(90,90,110),211:(60,80,150),213:(235,240,255)}.items(): p[v]=q
        for i in range(8): p[176+i]=(150-i*9,190-i*11,245-i*10)
        if any(v in(23,) for v in c[7]) and any(v==21 for r in c for v in r): p[23]=(120,155,225)
        return p
    two=lambda k,a:Q.new(k,a,V.get(PV,k)[0])
    sheet('12_리그제목.png','리그 제목 (색은 임시)',[1616,1617],tm2,8,1,two)
    sheet('12_기록표머리글.png','기록표 머리글 (색은 임시)',[2467,2468],tm2,4,1,two)
    sheet('12_작은판.png','타임 메뉴 단추 · 엔트리 번호 · 월일 칸 · 대 · 무 · 팀 지우기 (색은 임시)',[1298,1663,1664,1684,1687,1688,2430,49],tm2,6,4,two)
    import shutil
    for a,b in(('20_타율_소수점그림.png','8_타율.png'),('23_이름입력_조합판.png','9_이름입력_조합판.png')): shutil.copy('미리보기/확인용_고친안/'+a,OUT+b)
    rd=lambda d:{l[:4]:l.rstrip('\n')[5:] for f in sorted(glob.glob(d+'/b*.txt')) for l in open(f,encoding='utf-8') if ' ' in l}
    a,b=rd('work/ko_before_jaching'),rd('work/ko'); cl=lambda s:re.sub(r'\[\d+\]','',s); n=0
    J={'&는':'나는/이 몸은','&가':'내가/이 몸이','&의':'내/이 몸의','&를':'나를/이 몸을'}
    with open(OUT+'10_자칭_대사_바뀐줄.txt','w',encoding='utf-8-sig',newline='\r\n') as f:
        f.write('자칭이 들어가는 대사 (& 자리에 고른 자칭이 조사까지 맞춰 나옵니다)\n\n')
        for k in b:
            if a[k]!=b[k]: n+=1; f.write('%s\n  전: %s\n  후: %s\n\n'%(k,cl(a[k]),cl(b[k])))
    print('바뀐 대사',n)
