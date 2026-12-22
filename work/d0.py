import sys,struct;sys.path[:0]=['tools']
import sh2dis as D
SEG={"s":("P_SCS",0x060A0000),"e":("P_SEL",0x060A0000),"g":("P_GM",0x060A0000)}; F,B=SEG[sys.argv[3]] if len(sys.argv)>3 else ("0",0x0600C000); d=open("work/jp/%s.BIN"%F,"rb").read()
def lit(l):
    if ';@0x' in l:
        a=int(l.split(';@')[1],16)-B
        if 0<=a<len(d)-3:
            v=struct.unpack_from('>I',d,a)[0] if 'MOV.L' in l else struct.unpack_from('>H',d,a)[0]
            return l+' =%X'%v
    return l
for l in D.dis(d,B,int(sys.argv[1],16),int(sys.argv[2])): print(lit(l)[10:] if 0 else lit(l))
