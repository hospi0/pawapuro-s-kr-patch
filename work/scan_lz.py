# 파일 안에 든 압축 묶음 찾기(머리 u32 LE = 압축 크기): 안 열어 본 파일 점검
import sys,os,struct;sys.path[:0]=['tools','work'];sys.stdout.reconfigure(encoding='utf-8')
import lz
from concurrent.futures import ProcessPoolExecutor
def scan(f):
    d=open('work/jp/'+f,'rb').read(); out=[]; p=0
    while p<len(d)-8:
        z=struct.unpack_from('<I',d,p)[0]
        if 60<z<=len(d)-p:
            try:
                u,e=lz.unpack(d,p+4,p+z)
                if e==p+z and len(u)>z*1.3 and len(u)%32==0 and len(u)>=1500: out.append((hex(p),z,len(u))); p+=z; continue
            except Exception: pass
        p+=1
    return f,out
if __name__=='__main__':
    fs=[f for f in sorted(os.listdir('work/jp')) if os.path.isfile('work/jp/'+f) and not f.startswith('CP_') and os.path.getsize('work/jp/'+f)<900000]
    with ProcessPoolExecutor(8) as ex:
        for f,o in ex.map(scan,fs):
            if o: print(f,os.path.getsize('work/jp/'+f),'고침' if os.path.exists('work/build/'+f) else '안 고침',len(o),o[:5])
