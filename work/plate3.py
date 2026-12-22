import sys; sys.path[:0]=['work']
from plate import *
from collections import Counter
def check3(n):
    try: I,O=fixed(n)
    except Exception as e: return n,repr(e)[:80]
    R=[]
    for y in range(0,len(I)-15,8):
        for x in range(0,len(I[0])-15,8):
            a=Counter(v for r in I[y:y+16] for v in r[x:x+16]); b=Counter(v for r in O[y:y+16] for v in r[x:x+16])
            for c,k in b.items():
                if k>=64 and k-a[c]>=45 and a[c]<k*.42 and len([1 for w in a if a[w]>=20])>0: R.append((x,y,'%02x'%c,a[c],k))
    return n,R
if __name__=='__main__':
    from multiprocessing import Pool
    L=[]
    for p in sorted(glob.glob('work/jp/*.BGD')):
        f=os.path.basename(p)[:-4]
        if f=='SCS_GEND': continue
        for i in range(12):
            try: a=cv('work/jp/',f,i); b=cv('work/build/',f,i)
            except Exception: break
            if a!=b: L.append(f'{f}#{i}')
    with Pool(8) as P:
        for n,r in P.imap(check3,L):
            if r: print(n,r)
