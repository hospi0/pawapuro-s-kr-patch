from PIL import Image
def ren(c,vals,z):
    im=Image.new('RGB',(len(c[0]),len(c))); q={v:i for i,v in enumerate(vals)}; m=max(1,len(vals)-1)
    im.putdata([(255,255,255) if v in(1,241,2,242) else tuple(int(255*((q[v]*s)%m)/m) for s in(1,3,5)) if v in q else (255,0,255) for r in c for v in r]); return im.resize((im.width*z,im.height*z),0)
