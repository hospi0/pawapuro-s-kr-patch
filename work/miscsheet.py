from PIL import Image
P=[(90,40,40),(255,255,255),(20,20,20)]+[((v*67)%200+55,(v*151)%200+55,(v*31)%200+55) for v in range(3,256)]
n4=lambda b:[v for c in b for v in(c>>4,c&15)]
im=Image.new('RGB',(1540,2350)); 
for i,(f,h) in enumerate((('SS_GSET0.CBG',32),('SS_GSET1.CBG',32),('SS_GSET2.CBG',32),('SS_AUTO.CBG',32),('SEL_PANE.TFR',28),('ARG_PANE.TFR',28))):
    v=n4(open('work/build/'+f,'rb').read()[h:]); H=len(v)//256; g=Image.new('RGB',(256,H)); g.putdata([P[c] for c in v[:256*H]])
    if i<4: im.paste(g.resize((768,672),0).crop((0,0,768,500)),(i%2*772,i//2*504))
    elif i==4: im.paste(g.crop((0,0,256,384)).resize((768,1152),0),(0,1010)); im.paste(g.crop((0,384,256,704)).resize((768,960),0),(772,1010))
    else: im.paste(g.crop((0,0,256,128)).resize((768,384),0).crop((0,0,768,370)),(772,1970))
im.save('work/o2.png')
