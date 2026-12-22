import sys,struct;sys.path[:0]=['tools','work']
import tkan_in_states as T,dump_state as D
from PIL import Image
d=T.load(1); i=d.find(b'\x04CRAM\0\x10\0\0'); cr=d[i+9:i+9+4096]
x=open('work/jp/SS_MENU0.BGD','rb').read()
def pal(sw):
    c=D.swap16(cr) if sw else cr
    return [tuple(((v>>s)&31)*8 for s in(0,5,10)) for v in struct.unpack('>2048H',c)]
def lay(mp,cb,bank,P,wide=32,rows=32):
    im=Image.new('RGB',(wide*16,rows*16),(255,0,255)); px=im.load()
    for k in range(wide*rows):
        n=struct.unpack_from('>H',x,mp+k*2)[0]&0x3FF
        for q in range(4):
            for y in range(8):
                for z in range(8):
                    o=cb+n*256+q*64+y*8+z
                    if o<len(x) and x[o]: px[k%wide*16+(q&1)*8+z,k//wide*16+(q>>1)*8+y]=P[(bank*256+x[o])&2047]
    return im
if __name__=='__main__':
    out=Image.new('RGB',(512*4,512*2))
    P=pal(True); 
    for b in range(8): out.paste(lay(0x78,0x87c,b,P),(b%4*512,b//4*512))
    out.save('work/bgd_층1.png')
