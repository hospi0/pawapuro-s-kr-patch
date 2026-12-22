import sys;sys.path.insert(0,'work');import tkan_in_states as T
from concurrent.futures import ProcessPoolExecutor
P=[T.sw(b''.join(T.g4(g)[i:i+4]+T.g4(g+1)[i:i+4] for i in range(0,64,4)))[16:96] for g in range(0x100,0x3C0,0x3A)]
R=T.sw(T.k[0x114*32:0x114*32+128])
def one(n):
    d=T.load(n); return n,(R in d) or (T.k[0x114*32:0x114*32+128] in d),sum(p in d for p in P)
if __name__=='__main__':
    with ProcessPoolExecutor(6) as ex: r=list(ex.map(one,range(1,44)))
    print('글꼴 원본(T_KAN)이 메모리에 있는 화면',[a for a,b,c in r if b]); print('한자 그림(16x16) 표본/',len(P),{a:c for a,b,c in r if c})
