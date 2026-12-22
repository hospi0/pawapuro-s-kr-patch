import sys,os,json,struct;sys.path.insert(0,'tools');import ctrl_probe as P, sh2sim as S
sys.stdout.reconfigure(encoding='utf-8')
def run(code,at,args):
    m=P.fresh()
    for i,b in enumerate([code]+args): m.w8(at+i,b)
    m.w32(P.TP,at)
    H0=bytes(m.regions[0][1]); L0=bytes(m.regions[1][1])
    c=S.CPU(m,0x060B30E8,{4:code}); c.pr=0x06000F00; c.r[15]=0x060FFF00
    try: c.run(0x06000F00,300000)
    except Exception as e: return None,None
    H1=m.regions[0][1]; L1=m.regions[1][1]
    found=[]
    for base,a0,a1 in ((0x06000000,H0,H1),(0x00200000,L0,L1)):
        for i in range(0,len(a1)-3,2):
            if a0[i:i+4]!=a1[i:i+4]:
                v=struct.unpack_from('>I',a1,i)[0]
                if at<=v<at+16: found.append((hex(base+i),v-at))
    return m.r32(P.TP),found
A=[0x34,0x12,0x00,0x56,0x34,0x00,0x78,0x56,0x00,0x11,0x22,0x33]+[0]*20
for c in (0x0F,0x14,0x15,0x16,0x17,0x18,0x1C,0x1E,0x1F,0x31,0x32,0x3B,0x3C,0x45,0x46,0x47,0x4C,0x6C,0x6D):
    r1=run(c,P.FBASE+0x4000,A); r2=run(c,P.FBASE+0x6000,A)
    t1=r1[0]-P.FBASE if r1[0] else None; t2=r2[0]-P.FBASE if r2[0] else None
    print('%02X 목적지 %s / %s 저장된 복귀 %s'%(c,hex(t1) if t1 is not None else '-',hex(t2) if t2 is not None else '-',r1[1]))
