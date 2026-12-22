import sys,os,struct;sys.path[:0]=['tools'];sys.stdout.reconfigure(encoding='utf-8')
import iso9660,lz
b=iso9660.Iso('work/T1_kr.bin'); F={p.strip('/').upper():(l,s) for p,l,s in b.walk()}; n=bad=0
for f in os.listdir('work/build'):
    if f.upper() in F: n+=1; bad+=b.read(*F[f.upper()])!=open('work/build/'+f,'rb').read()
d=b.read(*F['SS_CHGBG.CBG']); L=[len(lz.unpack(d,q+4,q+struct.unpack_from('<I',d,q)[0])[0]) for k in range(4) for q in [0x20+(struct.unpack_from('>I',d,0xc+4*k)[0]&0x7fffffff)]]
print('디스크에서 되읽은 파일',n,'빌드와 다름',bad,'· 공수교대',L); assert not bad
