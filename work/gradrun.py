import sys; sys.path[:0]=['work']
from plate import *
import gradfix as GF
def one(n):
    I,O=fixed(n); return n,GF.fix(I,O)[1]
def names():
    L=[]
    for p in sorted(glob.glob('work/jp/*.BGD')):
        f=os.path.basename(p)[:-4]
        if f=='SCS_GEND': continue
        for i in range(12):
            try: a=cv('work/jp/',f,i); b=cv('work/build/',f,i)
            except Exception: break
            if a!=b: L.append(f'{f}#{i}')
    return L
if __name__=='__main__':
    from multiprocessing import Pool
    with Pool(8) as P:
        for n,r in P.imap(one,names()):
            if r: print(n,len(r),r[:6])
