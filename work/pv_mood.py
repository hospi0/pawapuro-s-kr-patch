# 상태·의욕 판 확인: 원본 | 고친 안(조각 합침 반영), 4배 + 판 바깥이 원본과 같은지 검산
import sys;sys.path[:0]=['work','tools']
from budget import *
from PIL import Image
R=[]
for n,b in (('SCS_MINT#1',(76,10,250,54)),('SCS_MINY#1',(76,10,250,54)),('SCS_SAVE#0',(60,92,234,132))):
    I,O,M=merged(n); R+=[pic(I,tp(n),b,6),pic(M,tp(n),b,6)]
g=Image.new('RGB',(max(r.width for r in R),sum(r.height+6 for r in R)));y=0
for r in R: g.paste(r,(0,y)); y+=r.height+6
g.save('미리보기/확인용_고친안/19_상태의욕판_확대.png'); print(g.size)
for n in('SCS_MINT#1','SCS_MINT#2','SCS_MINY#1','SCS_MINY#2','SCS_SAVE#0','SCS_SEL0#0'):
    I,O,M=merged(n); P=[(96,16),(136,16)] if 'MIN' in n else [(x,y) for y in(112,160) for x in(144,184)]
    d=sum(M[y+q][x+c]!=O[y+q][x+c] for x,y in P for q in range(16) for c in range(-1,40))
    e=sum(O[y+q][x+c]!=I[y+q][x+c] for x,y in P for q in range(16) for c in range(24,40))
    print(n,'조각 합침으로 달라진 점',d,'· 판 오른쪽 원본과 다른 점',e)
import gfxlib as X
print([(t,f,X.small(t,f)[:2]) for t in('상태','의욕','등번호','년째','세','구','속','스','태','제','수','비') for f in(7,10)])
R=[]
for n,b in (('SCS_SAVE#0',(24,88,232,218)),('SCS_MINT#1',(8,6,250,54))):
    I,O,M=merged(n); R+=[pic(I,tp(n),b,5),pic(M,tp(n),b,5)]; print(n,'화면 전체에서 조각 합침으로 달라진 점',sum(a!=c for p,q in zip(O,M) for a,c in zip(p,q)))
g=Image.new('RGB',(1210,sum(r.height+6 for r in R)));y=0
for r in R: g.paste(r,(0,y)); y+=r.height+6
g.save('미리보기/확인용_고친안/19_저장칸_칠판_확대.png')
