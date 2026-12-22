# 자칭 치환 흉내: 처리 함수(실제 바이트)를 돌려 목록 번호·칸 번호로 고른 글을 읽는다
import sys,struct,json;sys.path[:0]=['tools','work'];sys.stdout.reconfigure(encoding='utf-8')
import sh2sim as S, sserif as Q, build as B
p=open('work/build/P_SCS.BIN','rb').read(); old=open('work/base_prev/P_SCS.BIN','rb').read()
d0=[i for i in range(len(p)) if p[i]!=old[i]]; ok=lambda i:any(a<=0x060A0000+i<a+0x40 for a,_,_ in B.HAND); print('P_SCS 바뀐 바이트',len(d0),'함수 네 곳 밖',[hex(0x060A0000+i) for i in d0 if not ok(i)][:20])
cm=json.load(open('work/charmap.json',encoding='utf-8')); rev={v:c for c,v in cm.items()}; rev[0x8140]=' '
print([m for m in dir(S) if not m.startswith('_')]); 
L=lambda a:struct.unpack_from('>I',p,a-0x060A0000)[0]
PF=L(0x060B1C7C); CUR=0x060E3370; IDX=0x06091A61; bad=0; n=0
from unittest import mock
for f in 'UP':
    dat=open('work/build/S_SERIF%s.DAT'%f,'rb').read()
    for h,li,k in [(0x060B3DC4,4,0)]+B.HAND:
        for i,fm in enumerate(B.FORMS):
            m=S.Mem(); ram=bytearray(0x100000); ram[0xA0000:0xA0000+len(p)]=p; ram=ram[:0x100000]; m.map(0x06000000,ram); m.map(0x00200000,dat)
            m.w32(PF,0x00200000); m.w8(IDX,i); m.w32(CUR,0x00201234)
            c=S.CPU(m,h,stack_top=0x0607F000); 
            c.pr=0x0607FF00; c.run(0x0607FF00)
            a=m.r32(L(0x060B1C84))-0x00200000; t=''
            while dat[a]!=2:
                v=dat[a]<<8|dat[a+1]; t+=rev.get(v,'<%04X>'%v); a+=2
                if len(t)>12: break
            n+=1
            if t!=fm[k]: bad+=1; print('어긋남',f,hex(h),i,repr(t),fm[k])
print('자칭 꼴 시험',n,'어긋남',bad)
