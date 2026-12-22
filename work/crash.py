import sys,struct,os;sys.path[:0]=['tools']
import rzip,dump_state as D
S=sys.argv[1]; OUTD=sys.argv[2]
s=rzip.unpack(S)[0]; os.makedirs(OUTD,exist_ok=True); open(OUTD+'/raw.bin','wb').write(s)
used={}
for i,n,o,z in D.find_vars(s):
    if n in('VRAM','CRAM','WorkRAML','WorkRAMH','FB','BackupRAM') : 
        k=n+(str(used.get(n,'')) if n in used else ''); used[n]=used.get(n,0)+1; b=s[o:o+z]; open(OUTD+'/'+k+'.bin','wb').write(D.swap16(b)); print(k,z)
import re
for m in re.finditer(rb'[A-Za-z0-9_\[\]\.>-]{2,30}',s):
    pass
for nm in (b'R',b'PC',b'SR',b'PR',b'GBR',b'VBR',b'MACH',b'CtrlRegs',b'SysRegs',b'EPending',b'timestamp'):
    p=0
    for _ in range(3):
        p=s.find(bytes([len(nm)])+nm,p)
        if p<0: break
        z=struct.unpack_from('<I',s,p+1+len(nm))[0]
        if 4<=z<=256 and z%4==0: print(nm.decode(),hex(p),z,[hex(v) for v in struct.unpack_from('<%dI'%(z//4),s,p+5+len(nm))][:20])
        p+=1
