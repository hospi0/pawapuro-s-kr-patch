import sys,os,json;sys.path.insert(0,'tools');import ctrl_probe as P, sh2sim as S
sys.stdout.reconfigure(encoding='utf-8')
RES=0x060834CC
def go(code,args,at,setup=None):
    m=P.fresh()
    for i,b in enumerate([code]+args): m.w8(at+i,b)
    m.w32(P.TP,at); m.w32(RES,0)
    if setup: setup(m)
    c=S.CPU(m,0x060B30E8,{4:code}); c.pr=0x06000F00; c.r[15]=0x060FFF00
    err=''
    try: c.run(0x06000F00,300000)
    except Exception as e: err=str(e)[:40]
    return m.r32(P.TP),m.r32(RES),err
A=[1,0,0,1,0,0,1,0,0,1,0,0,1,0,0]
at=P.FBASE+0x4000
for c in range(0x7E):
    tp,rs,err=go(c,A,at)
    f=lambda v: '0' if v==0 else ('+%d'%(v-at) if at<=v<at+64 else ('F+%05X'%(v-P.FBASE) if P.FBASE<=v<P.FBASE+0x16500 else '%08X'%v))
    print('%02X 포인터 %-9s 저장 %-9s %s'%(c,f(tp),f(rs),err))
