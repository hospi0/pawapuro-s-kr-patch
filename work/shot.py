import sys
from PIL import Image
def native(p):
    s=Image.open(p).convert('RGB'); W,H=s.size; o=Image.new('RGB',(320,224)); L=27*W/1767; k=(1740-27)*W/1767/320
    for y in range(224):
        for x in range(320): o.putpixel((x,y),s.getpixel((min(W-1,int(L+(x+.5)*k)),min(H-1,int((y+.5)*H/224)))))
    return o
if __name__=='__main__': native(sys.argv[1]).save(sys.argv[2])
