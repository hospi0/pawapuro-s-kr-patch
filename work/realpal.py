import sys,struct,os,glob,pickle;sys.path[:0]=['tools','work'];sys.stdout.reconfigure(encoding='utf-8')
import dump_state as D, rzip
def cram(f):
    d=rzip.unpack(f)[0]
    for _,n,o,s in D.find_vars(d):
        if n=='CRAM' and s==4096: return D.swap16(d[o:o+s])
def load():
    p='work/crams.pkl'
    if os.path.exists(p): return pickle.load(open(p,'rb'))
    from concurrent.futures import ThreadPoolExecutor
    fs=glob.glob('work/user_state*/*.state*'); r=dict(zip(fs,ThreadPoolExecutor(6).map(cram,fs))); pickle.dump(r,open(p,'wb')); return r
def bank(c,b,be=True): return [((x&31)*255//31,(x>>5&31)*255//31,(x>>10&31)*255//31) for x in struct.unpack_from('>256H' if be else '<256H',c,b*512)]
def best(run,extra):
    """run = 이어지는 색 띠 번호들, extra = 글자·테두리 번호. 띠가 매끈하고 색이 서로 다른 색표를 고른다"""
    out=[]
    for f,c in load().items():
        if not c: continue
        for b in range(8):
            for be in(True,False):
                p=bank(c,b,be); q=[p[i] for i in run]; df=[sum(abs(x-y) for x,y in zip(q[i],q[i+1])) for i in range(len(q)-1)]
                if len(set(q))<len(q)*.7 or max(df)>150: continue
                if any(sum(abs(x-y) for x,y in zip(p[e],q[len(q)//2]))<120 for e in extra): continue
                out.append((sum(df),os.path.basename(f),b,be,f))
    return sorted(out)[:4]
if __name__=='__main__':
    for n,r,e in(('1282',range(96,103),(241,)),('1287',range(104,111),(1,)),('1289',range(112,119),(241,)),('1302',range(88,95),(241,23)),('1608',range(144,151),(17,33)),('1612',range(128,135),(97,33)),('1610',range(168,175),(17,33)),('2047',range(128,135),(17,23)),('2075',range(80,87),(17,23)),('2440',(29,31,30),(17,)),('2510',range(88,95),(241,33))): print(n,[x[:4] for x in best(list(r),e)])
