# 배경 그림의 진짜 색표: 석세스 = SCS_M_C1.BIN 0xC50(LE), 나머지 = 같은 이름 OPD 안 색표(BE). 스테이트로 확인된 화면은 그대로
import sys,struct,os,json;sys.path[:0]=['tools','work']
from collections import Counter
import opd,bgd_sheet2 as G
rgb=lambda v:tuple(((v>>s)&31)*8 for s in(0,5,10))
J=json.load(open('work/bgset.json')); E={n:e for e in J for n in e['names']}
OWN={}
for h,names,st,wall in G.U:
    for n in names: OWN[n]=bool(st)
_s=open('work/jp/SCS_M_C1.BIN','rb').read(); SC=[rgb(v) for v in struct.unpack_from('<256H',_s,0xC50)]
def opal(f):
    p='work/jp/'+f+'.OPD'
    if not os.path.exists(p): return []
    d=open(p,'rb').read(); n,e,q,b=opd.head(d); return [[rgb(v) for v in struct.unpack_from('>256H',d,e+4+k*512)] for k in range(q)]
def used(M): return Counter(v for l in M for v in l if v)
E_=E
