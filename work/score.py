import sys,os,re;sys.path[:0]=['tools','work'];sys.stdout.reconfigure(encoding='utf-8')
import dump_state as D, rzip
d=rzip.unpack('work/user_state_score/Jikkyou Powerful Pro Yakyuu S (Japan).state')[0]; Z={}
for _,n,o,s in D.find_vars(d):
    if s>=0x1000: Z.setdefault(n,[]).append(D.swap16(d[o:o+s]))
R=[(n+str(i),b) for n,L in Z.items() for i,b in enumerate(L) if n in('VRAM','CRAM','WorkRAML','WorkRAMH')]
if __name__=='__main__':
    print([(n,len(b)) for n,b in R])
    F={f:open('work/jp/'+f,'rb').read() for f in os.listdir('work/jp') if os.path.isfile('work/jp/'+f)}
    a=F['SS_AUTO.CBG'][32:]; pix=lambda y,x,w:a[y*128+x//2:y*128+(x+w)//2]
    for y in range(12,25): print(''.join('%x'%c for b in a[y*128:y*128+128] for c in(b>>4,b&15)))
    for y in(17,20):       # 회차 글자가 지나는 줄: 같은 4비트 줄을 스테이트·파일에서 찾기
        for nm,k in(('4비트 줄',pix(y,64,64)),('8비트',bytes(c for b in pix(y,64,64) for c in(b>>4,b&15)))):
            print(y,nm,[(n,hex(m.start())) for n,b in R for m in re.finditer(re.escape(k),b)][:6],[(f,hex(m.start())) for f,b in F.items() for m in re.finditer(re.escape(k),b)][:12])
