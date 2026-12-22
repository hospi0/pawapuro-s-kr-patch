import struct,sys;sys.path.insert(0,'tools');import sserif as Q
sys.stdout.reconfigure(encoding='utf-8')
g=open('work/mem40/WorkRAMH_swap.bin','rb').read(); r=lambda a:struct.unpack_from('>I',g,a-0x06000000)[0]
used={};
for lead in range(0x81,0xA0):
    t=r(0x060D8204+lead*4)
    if not 0x06000000<=t<0x06100000: continue
    for tr in list(range(0x40,0x7F))+list(range(0x80,0xFD)):
        a=t+tr*2-0x80
        w=struct.unpack_from('>H',g,a-0x06000000)[0]; v=(w&0x3F)|((w>>2)&0xFC0)
        if 0<v<972: used.setdefault(v,[]).append(lead<<8|tr)
print('표가 가리키는 칸',len(used),'/972  안 쓰는 칸',[v for v in range(972) if v not in used][:80])
txt=set()
for f in 'UP':
    d=open('work/jp/S_SERIF%s.DAT'%f,'rb').read(); w=Q.walk(d)
    for a,b in Q.runs(d,w): txt|=set(d[a:b].decode('cp932','replace'))
print('대사 글자 종류',len(txt),''.join(sorted(txt))[:260])
l=open('work/mem40/WorkRAML_swap.bin','rb').read()
i=0;print('저램 0 채움 4KB 이상:')
while i<len(l):
    if l[i]==0:
        j=i
        while j<len(l) and l[j]==0:j+=1
        if j-i>=4096:print('  %06X~%06X %d'%(0x200000+i,0x200000+j,j-i))
        i=j
    else:i+=1
