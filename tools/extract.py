# -*- coding: utf-8 -*-
"""석세스 대사 추출 → work/tsv/success.tsv (id·원문·번역). 같은 원문은 한 줄, 위치는 work/tsv/success_loc.json
  토큰: {줄}=01 {이름}=13 {나}=16 {어미:です}=17 {어미:だ}=18 {어미:ぞ}=1F {어미:か}=0F, 그 밖 {16진}
  포인터 든 명령·점프표·목적지·끝 명령에서 끊는다 → 번역이 포인터를 건드릴 수 없다."""
import os, sys, json, re
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import sserif as Q
NAME = {'01': '줄', '13': '이름', '16': '나', '17': '어미:です', '18': '어미:だ', '1f': '어미:ぞ', '0f': '어미:か'}
REV = {v: k for k, v in NAME.items()}


def units(d, w):
    out = []; p = 0; cur = []
    def flush():
        a, b = 0, len(cur)
        while a < b and not cur[a][2]: a += 1
        while b > a and not cur[b - 1][2]: b -= 1
        if a < b: out.append((cur[a][0], cur[b - 1][1], ''.join(x[3] for x in cur[a:b])))
        cur.clear()
    while p < len(d):
        k = w.kind[p]
        if p in w.targets: flush()
        if k == 1: flush(); p += 3; continue
        if k == 4: cur.append((p, p + 2, True, d[p:p + 2].decode('cp932'))); p += 2; continue
        c = d[p]; n = Q.L[c] if c != 0x6B else 3; h = d[p:p + n].hex()
        if c in Q.PTR or c in Q.END or c == 0x6B: flush()
        else: cur.append((p, p + n, c in (0x13, 0x16, 0x17, 0x18, 0x1F, 0x0F), '{%s}' % NAME.get(h, h)))
        p += n
    flush(); return out


def encode(t, enc=lambda c: c.encode('cp932')):
    r = b''
    for m in re.finditer(r'\{([^}]*)\}|(.)', t, re.S):
        r += bytes.fromhex(REV.get(m[1], m[1])) if m[1] is not None else enc(m[2])
    return r


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    os.makedirs(os.path.join(ROOT, 'work', 'tsv'), exist_ok=True); loc = {}; order = []
    for f in 'UP':
        d = open(os.path.join(ROOT, 'work', 'jp', 'S_SERIF%s.DAT' % f), 'rb').read(); w = Q.walk(d); us = units(d, w)
        cov = sum(sum(1 for q in range(a, b) if w.kind[q] == 4) for a, b, _ in us)
        assert cov == w.kind.count(4), '빠진 글자'
        assert all(encode(t) == d[a:b] for a, b, t in us)
        assert Q.rebuild(d, w, {a: (b - a, encode(t)) for a, b, t in us})[0] == d
        print(f, '단위', len(us), '글자', cov, '왕복 같음')
        for a, b, t in us:
            if t not in loc: loc[t] = []; order.append(t)
            loc[t].append([f, a, b])
    rows = [(i, t) for i, t in enumerate(order, 1)]
    with open(os.path.join(ROOT, 'work', 'tsv', 'success.tsv'), 'w', encoding='utf-8', newline='\n') as o:
        o.write('id\t원문\t번역\n'); [o.write('S%04d\t%s\t\n' % r) for r in rows]
    json.dump({'S%04d' % i: loc[t] for i, t in rows}, open(os.path.join(ROOT, 'work', 'tsv', 'success_loc.json'), 'w'))
    print('고유', len(rows), '줄 · 글자', sum(len(re.sub(r'\{[^}]*\}', '', t)) for t in order), '· 바이트', os.path.getsize(os.path.join(ROOT, 'work', 'tsv', 'success.tsv')))
