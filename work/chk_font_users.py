import struct,re,sys
sys.stdout.reconfigure(encoding='utf-8')
g=open('work/mem40/WorkRAMH_swap.bin','rb').read(); r=lambda a:struct.unpack_from('>I',g,a-0x06000000)[0]; h=lambda a:struct.unpack_from('>H',g,a-0x06000000)[0]
p=open('work/jp/P_SCS.BIN','rb').read()
print('상수',hex(r(0x060B30D8)),hex(r(0x060B30DC)),hex(r(0x060B30E0)),hex(r(0x060B30E4)))
i=g.find(p[0x10000:0x10040]); base=0x06000000+i-0x10000; print('P_SCS 적재',hex(base), '일치 바이트',sum(a==b for a,b in zip(p,g[base-0x06000000:])),len(p))
print('표 파일 위치',hex(0x060D8204-base))
def refs(v): return [hex(0x06000000+k) for k in range(0,len(g)-3,2) if g[k:k+4]==struct.pack('>I',v)]
for n,v in (('SJIS 표 배열',0x060D8204),('글꼴 포인터',0x0607445C),('글자 그리기',0x060C2938),('글자 번호',0x060C2A94),('넣기 2600',0x060C2600),('줄바꿈',r(0x060B30DC)),('넣기',r(0x060B30E4)),('이름 버퍼',0x06091A50)): print(n,hex(v),refs(v))
for a in (0x24DBC,0x24D80,0x35B6C): 
    print(hex(a),hex(base+a),refs(base+a), p[a:a+0x120].decode('cp932','replace').replace('\0','·')[:150])
