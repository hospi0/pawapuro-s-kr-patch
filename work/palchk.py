import sys,json,struct,os;sys.path[:0]=['tools','work']
import opd,bgset as B
R=json.load(open('work/bgset.json')); PP={}
def pals(f):
    d=open('work/jp/'+f,'rb').read(); n,e,p,b=opd.head(d); return [struct.unpack_from('>256H',d,e+4+k*512) for k in range(p)]
for f in sorted(os.listdir('work/jp')):
    if f.endswith('.OPD'):
        try: PP[f]=pals(f)
        except Exception as e: print('머리 다름',f,len(open('work/jp/'+f,'rb').read()),open('work/jp/'+f,'rb').read(24).hex(' ',4))
print({f:len(p) for f,p in PP.items()})
rgb=lambda c:[((c>>s)&31)*8 for s in(0,5,10)]
for i in (54,57,62,67,73,68,44,45,41,132,28,31,146,20,120,99):
    r=R[i]; d=open('work/jp/'+r['file'],'rb').read(); o=r['file'].replace('.BGD','.OPD')
    L=struct.unpack_from('>I',d,12)[0]
    print(i,r['names'][0],'머리',[d[0x10+k*0x30:0x40+k*0x30].hex(' ',2) for k in range(L)] if i in(54,57,62,45) else '', 'scr',r['screen'],r['bank'])
    use=[v for v in range(1,256)]
    P=r['pal']; I=None
    for f in ([o] if o in PP else list(PP)):
        for k,q in enumerate(PP[f]):
            m=sum(rgb(q[v])==list(P[v]) for v in use)
            if m>60: print('   ',f,k,m)
