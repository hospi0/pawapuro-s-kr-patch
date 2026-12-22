import sys,struct;sys.path[:0]=['tools','work']
import bpd,tkan_in_states as T,dump_state as DS,bgd_sheet2 as S
D,n,TT,B0=bpd.load(); raw=struct.unpack_from('>512H',D,16+12*n+4)
def get(s,ids=(0x420,0x430,0x300)):
    st=T.load(s); a=DS.swap16(st); i=a.find(open('work/jp/P_GM.BIN','rb').read()[0x9000:0x9020])
    if i<0: return None
    m=a[i-0xA9000:i-0xA9000+0x100000]; b=struct.unpack_from('>I',m,0x768FC)[0]&0x0fffffff
    if b>>20==0x60: src=m;o=b-0x06000000
    else:
        j=st.find(b'WorkRAML'); src=max((DS.swap16(st[j+k:j+k+0x100000]) for k in(12,)),key=len); o=b&0xfffff
    return hex(b),[struct.unpack_from('>16H',src,o+k*2) for k in ids]
if __name__=='__main__':
    for s in range(1,44):
        r=get(s)
        if not r: continue
        c=struct.unpack('>2048H',S.cram[s]); f=lambda q:[y&0x7fff for y in q]
        print(s,r[0],'색묶음',[[k for k in range(32) if raw[k*16:k*16+16]==x] for x in r[1]],'0x300 이 색메모리에',[hex(k) for k in range(128) if f(c[k*16:k*16+16])==f(r[1][2]) and any(r[1][2])])
        if s in(26,): print([['%04x'%v for v in x] for x in r[1]])
