import sys,struct,os;sys.path[:0]=['tools']
import dump_state as D, rzip
sys.stdout.reconfigure(encoding='utf-8')
def ram(n):
    d=rzip.unpack('work/user_state_1222/%d.state'%n)[0]; V={}
    for _,nm,o,s in D.find_vars(d): V.setdefault(nm,(o,s))
    return [D.swap16(d[V[k][0]:sum(V[k])]) for k in('WorkRAMH','WorkRAML')]
if __name__=='__main__':
    H,Lo=ram(34); open('work/name34_H.bin','wb').write(H); open('work/name34_L.bin','wb').write(Lo); print(hex(len(H)),hex(len(Lo)))
    p=open('work/jp/P_SCS.BIN','rb').read(); r=H[0xA0000:0xA0000+len(p)]
    df=[i for i in range(len(p)) if p[i]!=r[i]]; print('실행 중 바뀐 바이트',len(df),hex(0x060A0000+df[0]) if df else '',hex(0x060A0000+df[-1]) if df else '')
    print('파일 끝 뒤 RAM',hex(0x060A0000+len(p)),H[0xA0000+len(p):0xA0000+len(p)+0x40].hex(' '))
    for f in sorted(os.listdir('work/jp')):
        q='work/jp/'+f
        if not os.path.isfile(q): continue
        x=open(q,'rb').read()
        for off in (0x40,len(x)//2&~3):
            k=x[off:off+48]
            if len(set(k))<8: continue
            hit=[(nm,hex(b+R.find(k)-off)) for nm,R,b in(('H',H,0x06000000),('L',Lo,0x00200000)) if R.find(k)>=0]
            if hit: print(f,hex(len(x)),hit); break
    for a,n in((0x06091A50,12),(0x06083EF0,24),(0x0608CD0C,12)): print(hex(a),H[a-0x06000000:a-0x06000000+n].hex(' '))
    import re
    S=[ram(n)[0] for n in(35,39,40,41,42,43)]+[H]
    for m in re.finditer(rb'\0{1500,}',H):
        a,b=m.span()
        if all(not any(s[a:b]) for s in S): print('늘 0',hex(0x06000000+a),b-a)
