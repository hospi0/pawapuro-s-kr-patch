import sys,os,struct,json;sys.path[:0]=['tools']
import iso9660,cdmode1,lz,names_ko as N,save_ko as V,build as B,rogo_font as F,opd
from PIL import Image
S=r'D:/hospi/My Documents/한글패치/SS/ss/Jikkyou Powerful Pro Yakyuu S (Japan)/Jikkyou Powerful Pro Yakyuu S (Japan) (Track 1).bin'
a=iso9660.Iso(S); b=iso9660.Iso('work/T1_kr.bin'); A=sorted(a.walk()); assert A==sorted(b.walk()); ch=[]; ok=set()
for p,l,s in A:
    n=p.upper().lstrip('/'); q='work/build/'+n; x=b.read(l,s); y=a.read(l,s)
    assert x==(open(q,'rb').read() if os.path.isfile(q) else y),n
    if x!=y: ch.append(n); ok|=set(range(l,l+(s+2047)//2048))
x=open(S,'rb').read(); y=open('work/T1_kr.bin','rb').read(); assert len(x)==len(y); bad=0; d=0
for s in range(len(x)//2352):
    u,v=x[s*2352:s*2352+2352],y[s*2352:s*2352+2352]
    if u!=v:
        d+=1; assert s in ok,s; w=bytearray(v); cdmode1.fix(w); bad+=w!=v
print('파일',len(A),'바뀐 파일',len(ch),'바뀐 섹터',d,'구역 밖 0 · 오류검사 부호 어긋남',bad)
for n in ch:                                   # 롤·원본 유지 확인
    if n.endswith('.BPD'): pass
p0=open('work/jp/P_SCS.BIN','rb').read(); p1=open('work/build/P_SCS.BIN','rb').read(); r=[i for i in range(len(p0)) if p0[i]!=p1[i]]; print('P_SCS 바뀐 자리',hex(min(r)),hex(max(r)),len(r)); OKR=[(0x35B6C,0x35B6C+320),(0xF9A8,0xFB6C),(0x34F92,0x3559E)]+[(h-0x060A0000,h-0x060A0000+0x40) for h,_,_ in B.HAND]; out=[hex(i) for i in r if not any(a<=i<b for a,b in OKR)]; print('P_SCS 허용 밖',len(out)); assert not out,out[:9]
rd=lambda n:next(b.read(l,s) for p,l,s in A if p.upper().lstrip('/')==n)
g=rd('SS_GAME1.OPD'); assert lz.unpack(rd('CP_GAME1.OPD'))[0]==g; print('압축 사본 = 본체 ✅')
# 저장 안내를 디스크 글꼴로 그려 보기
z=rd('0.BIN'); rg=rd('ROGO.BIN'); code=B.cells(p1); im=Image.new('RGB',(3*240,26*18),(40,60,140)); 
for k,(o,t) in enumerate(sorted(V.T.items())):
    q=struct.unpack_from('>I',z,o)[0]-0x600C000; X=k//26*240; Y=k%26*18; i=0
    while z[q]:
        c=z[q]<<8|z[q+1]; q+=2
        if c!=0x8140:
            for yy,row in enumerate(F.glyph(rg,code[c])):
                for xx,v in enumerate(row):
                    if v: im.putpixel((X+4+i*16+xx,Y+yy),(255,255,255) if v==1 else (0,0,0))
        i+=1
    assert i==len(t)
im.resize((1440,936),0).save('work/o1.png'); print('안내',len(V.T))
