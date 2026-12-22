import os,sys; sys.path[:0]=['tools','work']; sys.stdout.reconfigure(encoding='utf-8')
a,b='work/base_prev2/','work/build_base/'
print('바뀐 파일',[(f,sum(p!=q for p,q in zip(open(a+f,'rb').read(),open(b+f,'rb').read()))) for f in sorted(os.listdir(b)) if os.path.isfile(b+f) and open(a+f,'rb').read()!=open(b+f,'rb').read()])
import opdlib as L,icoview as V,struct
d=open('work/jp/SCS_M_C1.BIN','rb').read(); P=[((x&31)*255//31,(x>>5&31)*255//31,(x>>10&31)*255//31) for x in struct.unpack_from('<256H',d,0xC50)]
V.render(V.get(b,470)[0],P,4).save('미리보기/확인용_고친안/23_이름입력_조합판.png')
