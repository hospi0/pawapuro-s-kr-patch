import os,struct,re
K=("あいうえおかきくけこさしすせそたちつてとなにぬねのはひふへほまみむめもやゆよらりるれろわをんがぎぐげござじずぜぞだぢづでどばびぶべぼぱぴぷぺぽぁぃぅぇぉゃゅょっアイウエオカキクケコサシスセソタチツテトナニヌネノハヒフヘホマミムメモヤユヨラリルレロワヲンガギグゲゴザジズゼゾダヂヅデドバビブベボパピプペポァィゥェォャュョッ。？！ー")
p=open('work/jp/P_SCS.BIN','rb').read(); T=0x060D4CC0-0x060A0000
def dec(ws):
    s='';i=0
    while i<len(ws):
        w=ws[i]
        if w<len(K): s+=K[w];i+=1
        elif 0x100<=w<0x500 and w%2==0 and i+1<len(ws) and ws[i+1]==w+1:
            c=p[T+w-0x100:T+w-0xFE]
            try: s+=c.decode('cp932') if c[0]>=0x81 else '<%03X>'%w
            except Exception: s+='<%03X>'%w
            i+=2
        elif 0x100<=w<0x500: s+='<%03X>'%w;i+=1
        elif w==0x4FF: s+='·';i+=1
        else: return None
    return s
if __name__=='__main__':
    print('번호→SJIS 표',p[T:T+64].decode('cp932','replace'))
    print('표 뒤',p[T+0x2c0:T+0x3f0].decode('cp932','replace'))
    import sys
    for f in sorted(os.listdir('work/jp')):
        q='work/jp/'+f
        if not os.path.isfile(q): continue
        d=open(q,'rb').read(); hits=[]
        for m in re.finditer(rb'(?s)(?:[\x01-\x04][\x00-\xff]){2,8}(?=\x04\xff)',d):
            if m.start()%2: continue
            ws=struct.unpack('>%dH'%(len(m[0])//2),m[0])
            pr=sum(1 for i in range(0,len(ws)-1) if ws[i]%2==0 and ws[i+1]==ws[i]+1)
            if pr>=2: hits.append((m.start(),dec(ws)))
        if len(hits)>3: print(f,len(d),len(hits),[(hex(a),s) for a,s in hits[:6]],[(hex(a),s) for a,s in hits[-3:]])
