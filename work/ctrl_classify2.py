import sys,os,json,random;sys.path.insert(0,'tools');import ctrl_probe as P
sys.stdout.reconfigure(encoding='utf-8')
at=P.FBASE+0x4000
K=json.load(open('work/ctrl_kind.json',encoding='utf-8'))
todo=[int(c) for c,k in K.items() if not k.startswith('고정') and not k.startswith('점프')]
random.seed(1)
def mk():
    a=[]
    for i in range(16): a+= [random.randrange(0x10,0xF0), random.randrange(0x01,0x40), 0x00]
    return a
sets=[mk() for _ in range(4)]
res={}
for c in todo:
    r=[P.probe(c,a) for a in sets]; advs=[x[0] for x in r]; err=[x[1] for x in r]
    kind=None
    if all(0<=a<80 for a in advs) and len(set(advs))==1: kind='고정 %d B'%advs[0]
    for k in range(0,45):
        if all(at+adv==P.FBASE+(a[k]|a[k+1]<<8|a[k+2]<<16) for adv,a in zip(advs,sets)): kind='점프 인자 %d'%k; break
    if not kind:
        if len(set(advs))==1: kind='인자 무관 이동 %s'%hex(advs[0])
        else:
            # 몇 개는 점프·몇 개는 고정(조건)
            parts=[]
            for adv,a in zip(advs,sets):
                ks=[k for k in range(45) if at+adv==P.FBASE+(a[k]|a[k+1]<<8|a[k+2]<<16)]
                parts.append(('점프%d'%ks[0]) if ks else hex(adv))
            kind='섞임 '+' / '.join(parts)
    if any(err): kind+=' 오류:'+str([e for e in err if e][0])
    res[c]=kind; print('%02X %s'%(c,kind))
json.dump(res,open('work/ctrl_kind2.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
