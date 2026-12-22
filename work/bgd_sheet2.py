import sys,json,hashlib,struct;sys.path[:0]=['tools','work']
import bgd_sheet as S
from collections import defaultdict,Counter
from PIL import Image,ImageDraw,ImageFont
J=json.load(open('work/bg_own.json')); own=J['own']; cram={int(k):bytes.fromhex(v) for k,v in J['cram'].items()}
G=defaultdict(list); info={}
for f in S.F:
    d,L,r,e,sz=S.sets(f)
    for k,(n,m,b) in enumerate(r):
        if n<8: continue
        h=hashlib.md5(d[m:m+512]+d[b:b+n*sz]).hexdigest(); G[h].append(f[:-4]+'#%d'%k); info[h]=(f,k,n,m,b,sz)
if __name__=='__main__': print('묶음 전체',sum(map(len,G.values())),'고유',len(G))
by=defaultdict(list)
U=[]
for h,names in G.items():
    f,k,*_=info[h]; st=sorted({n for x in names for n in own.get(x.replace('#','.BGD#'),[])})
    wall=len(names)>20; U.append((h,names,st,wall))
    for n in st: 
        if not wall: by[n].append(names[0])
if __name__=='__main__':
    for n in range(1,44): print(n,by[n])
def pal(n):
    return [tuple(((v>>s)&31)*8 for s in(0,5,10)) for v in struct.unpack('>2048H',cram[n])]
shot={n:Counter((r>>3,g>>3,b>>3) for r,g,b in Image.open('work/user_state_1222/%d.png'%n).convert('RGB').resize((320,240),0).getdata()) for n in range(1,44)}
def best(d,m,b,sz,n,st):
    use=Counter(d[b:b+n*sz]) if sz==256 else Counter(x for c in d[b:b+n*sz] for x in(c>>4,c&15)); use.pop(0,None); bst=(-1,1,0)
    for s in (st or range(1,44)):
        P=pal(s)
        for bk in range(8 if sz==256 else 128):
            sc=sum(c for v,c in use.items() if shot[s].get(tuple(q>>3 for q in P[(bk*(256 if sz==256 else 16)+v)&2047]),0)>20)
            if len({P[(bk*(256 if sz==256 else 16)+v)&2047] for v in use})<min(6,len(use)): continue
            if sc>bst[0]: bst=(sc,s,bk)
    return bst
if __name__=='__main__':
    ft=ImageFont.truetype(r'C:/claude/utils/font/Galmuri-v2.40.3/Galmuri9.ttf',10); T=[]
    for h,names,st,wall in U:
        if wall: continue
        f,k,n,m,b,sz=info[h]; d=open('work/jp/'+f,'rb').read(); sc,s,bk=best(d,m,b,sz,n,st)
        im=S.render(d,m,b,sz,pal(s),bk if sz==256 else bk/16) if sz==256 else S.render(d,m,b,sz,pal(s)[bk*16:]+pal(s)[:bk*16],0)
        T.append((names[0]+(' 외%d'%(len(names)-1) if len(names)>1 else '')+' 화면'+(','.join(map(str,st)) or '없음'),im))
    print('시트 칸',len(T))
    for p in range(0,len(T),28):
        o=Image.new('RGB',(7*260,4*272)); dr=ImageDraw.Draw(o)
        for i,(t,im) in enumerate(T[p:p+28]): o.paste(im,(i%7*260,i//7*272+14)); dr.text((i%7*260+2,i//7*272+1),t[:44],font=ft,fill=(255,255,0))
        o.save('work/배경시트_%d.png'%(p//28))
