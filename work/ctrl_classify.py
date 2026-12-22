import sys,os,json;sys.path.insert(0,'tools');import ctrl_probe as P
sys.stdout.reconfigure(encoding='utf-8')
at=P.FBASE+0x4000
sets=[[0x34,0x12,0x00,0x56,0x34,0x00,0x78,0x56,0x00,0x11,0x22,0x33],
      [0x48,0x13,0x00,0x6a,0x35,0x00,0x8c,0x57,0x00,0x21,0x32,0x43],
      [0x00,0x05,0x00,0x00,0x06,0x00,0x00,0x07,0x00,0x01,0x02,0x03]]
out={}
for c in range(0x80):
    r=[P.probe(c,a) for a in sets]
    advs=[x[0] for x in r]; errs=[x[1] for x in r]
    kind=None
    if any(errs): kind='오류 '+str(errs[0] or errs[1] or errs[2])
    elif advs[0]==advs[1]==advs[2] and 0<=advs[0]<64: kind='고정 %d B'%advs[0]
    else:
        for k in range(0,10):
            ok=all(at+adv == P.FBASE+(a[k]|a[k+1]<<8|a[k+2]<<16) for adv,a in zip(advs,sets))
            if ok: kind='점프: 인자 %d 번째 LE24'%k; break
        if not kind:
            same=len(set(advs))==1
            kind=('상태 의존(인자 무관) 이동 %s'%hex(advs[0])) if same else '인자 따라 바뀜 %s'%[hex(a) for a in advs]
    out[c]=kind; print('%02X %s'%(c,kind))
json.dump(out,open('work/ctrl_kind.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
