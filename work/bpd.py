import struct,sys;sys.path[:0]=['tools','work']
import lz
def load(p='work/jp/SS_BPD00.BPD'):
    d=open(p,'rb').read(); n=struct.unpack_from('>I',d,12)[0]
    T=[struct.unpack_from('>HBBII',d,16+12*k) for k in range(n)]
    offs=[t[3]&0x7fffffff for t in T if t[3]>>31]
    # 첫 항목 압축 크기(LE)로 자료 시작 찾기
    B=next(b for b in range(16+12*n,len(d)-8) if all(b+o+4<len(d) and 0<struct.unpack_from('<I',d,b+o)[0]<=(offs[i+1]-o) and (offs[i+1]-o)-struct.unpack_from('<I',d,b+o)[0]<4 for i,o in enumerate(offs[:12])))
    return d,n,T,B
if __name__=='__main__':
    import opd_match as M
    from PIL import Image,ImageDraw
    d,n,T,B=load(); print('항목',n,'자료 시작',hex(B),'그 앞 4B',d[B-4:B].hex(),'색표',(B-4-16-12*n)/512)
    print('압축 아님',[(k,hex(t[0]),t[1:]) for k,t in enumerate(T) if not t[3]>>31][:12])
    im=Image.new('L',(1500,1000),40); dr=ImageDraw.Draw(im); x=y=mh=0; bad=[];dec={}
    for k,(a,w,h,o,z) in enumerate(T):
        if o==0xffffffff or not w or not h: continue
        if o>>31:
            p=B+(o&0x7fffffff); sz=struct.unpack_from('<I',d,p)[0]
            try: r,_=lz.unpack(d,p+4,p+sz)
            except Exception as e: bad.append((k,str(e))); continue
        else: r=d[B+o:B+o+w*h]
        q=8 if a>>15 else 4
        if len(r)!=w*h*q//8: bad.append((k,w,h,q,len(r)))
        dec[k]=r
        px=[r[i]&15 for i in range(min(w*h,len(r)))] if len(r)>=w*h else [(r[i//2]>>(0 if i&1 else 4))&15 for i in range(min(w*h,2*len(r)))]
        px+= [0]*(w*h-len(px))
        g=Image.new('L',(w,h)); g.putdata([v*17 if v else 40 for v in px])
        if x+max(w,20)>1500: x=0;y+=mh+2;mh=0
        dr.text((x,y),str(k),fill=255); im.paste(g,(x,y+10)); x+=max(w,20)+3; mh=max(mh,h+10)
    im.crop((0,0,1500,min(1000,y+mh+4))).save('work/경기판정글자_BPD.png'); print('크기 어긋남',len(bad),bad[:8])
    S={b:nn for nn in range(25,33) for w,h,m,c,X,Y,b in M.st(nn)[1]}
    inv={v:k for k,v in dec.items()}; print('화면과 일치',sorted((n,inv[b]) for b,n in S.items() if b in inv))
