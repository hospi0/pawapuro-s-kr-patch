import sys,os;sys.path.insert(0,'tools')
import lz
from concurrent.futures import ProcessPoolExecutor
def go(f):
    d=open('work/jp/'+f,'rb').read()
    if len(d)<16 or d[4:6]!=b'\x81\x10' : return f,None
    try:
        o,p=lz.unpack(d); open('work/unlz/'+f,'wb').write(o); return f,len(o)
    except Exception as e: return f,str(e)
if __name__=='__main__':
    fs=[f for f in sorted(os.listdir('work/jp')) if os.path.isfile('work/jp/'+f)]
    with ProcessPoolExecutor(6) as ex: R=list(ex.map(go,fs,chunksize=4))
    print('압축',sum(r is not None for _,r in R),'실패',[(f,r) for f,r in R if isinstance(r,str)])
    from collections import Counter
    print(Counter(f.split('.')[1] for f,r in R if r)); print('안 압축',Counter(f.split('.')[-1] for f,r in R if r is None))
    print('CP_ 중 비압축',[f for f,r in R if r is None and f.startswith('CP_')])
