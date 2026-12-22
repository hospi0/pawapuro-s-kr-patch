import sys,json,struct,re;sys.path.insert(0,'tools');import sh2dis as D
sys.stdout.reconfigure(encoding='utf-8')
g=open('work/mem40/WorkRAMH_swap.bin','rb').read()
T=json.load(open('work/ctrl_table.json'))
def flow(a0,lim=400):
    seen={};st=[a0]
    while st:
        a=st.pop()
        while a not in seen and len(seen)<lim:
            l=D.dis(g,0x06000000,a,1)[0]; w=int(l[10:14],16); t=l[16:]; seen[a]=(w,t)
            if w==0x000B or (w&0xF0FF)==0x402B: 
                l=D.dis(g,0x06000000,a+2,1)[0]; seen[a+2]=(int(l[10:14],16),l[16:]); break
            m=re.match(r'(BRA|BT/S|BF/S|BT|BF) (0x[0-9A-Fa-f]+)',t)
            if m:
                tg=int(m[2],16)
                if m[1] in('BRA','BT/S','BF/S'):
                    l=D.dis(g,0x06000000,a+2,1)[0]; seen[a+2]=(int(l[10:14],16),l[16:])
                if m[1]=='BRA': a=tg; continue
                st.append(tg)
                a+= 4 if m[1].endswith('/S') else 2; continue
            a+=2
    return seen
for h,cs in sorted(T.items(),key=lambda x:x[1][0]):
    if int(h,16)<0x06000000: continue
    f=flow(int(h,16)); ks=sorted(f)
    lit=[]
    for a in ks:
        m=re.search(r'@0x([0-9A-F]{8})',f[a][1])
        if m and 'MOV.L' in f[a][1]:
            v=struct.unpack_from('>I',g,int(m[1],16)-0x06000000)[0]; lit.append('%X'%v)
    s16=sum(1 for a in ks if f[a][0]&0xF0FF==0x4028)
    adds=[f[a][0]&0xFF for a in ks if f[a][0]>>12==7]
    print(' '.join('%02X'%c for c in cs[:4]),h,'명령%d'%len(ks),'LE24×%d'%s16 if s16 else '-','더하기',adds,'상수',lit)
