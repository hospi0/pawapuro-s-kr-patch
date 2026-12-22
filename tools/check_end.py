# -*- coding: utf-8 -*-
"""자료 파일(OPD·BGD·BPD)의 «종류+크기» 사슬이 원본과 같은 자리에서 끝 표시(3)로 끝나는지 검사.
 게임 읽기 함수 0.BIN 0x06024B3C 와 같은 걸음. 끝 표시가 없으면 램을 덮어쓰며 폭주한다(12-22 경기 진입 크래시 = SS_BPD00.BPD).
   python tools/check_end.py [폴더]      — 디스크 만들기 전에 반드시"""
import os,struct,sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0,'tools')
import lz
u=lambda d,o:struct.unpack_from('>I',d,o)[0]
def walk(d):
    p=8; T=[]
    while u(d,p)!=3:
        t=u(d,p); T.append(t)
        if t==1: p+=12+12*u(d,p+8); p+=4+512*u(d,p); p+=4+u(d,p)
        elif t==7: p+=8+12*u(d,p+4); p+=4+u(d,p); p+=4+u(d,p)
        elif t==2: p+=8+0x30*u(d,p+4); p+=4+u(d,p); p+=4+u(d,p)
        else: raise ValueError('모르는 종류 %d @%x'%(t,p))
        if p+4>len(d) or len(T)>40: raise ValueError('끝 넘김 %x'%p)
    return T,p
if __name__=='__main__':
    B=(sys.argv[1] if len(sys.argv)>1 else 'work/build').rstrip('/')+'/'; ok=bad=0
    for f in sorted(os.listdir(B)):
        if f[-4:] not in('.OPD','.BGD','.BPD'): continue
        o,b=(open(p+f,'rb').read() for p in('work/jp/',B))
        if f.startswith('CP_'): o,b=lz.unpack(o)[0],lz.unpack(b)[0]
        w=walk(o)
        try: v=walk(b)
        except Exception as e: v=str(e)
        if w==v: ok+=1
        else: bad+=1; print('★',f,w,v)
    print('끝 표시 정상',ok,'이상',bad); sys.exit(bad>0)
