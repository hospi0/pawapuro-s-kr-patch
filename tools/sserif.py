# -*- coding: utf-8 -*-
"""S_SERIFP/U.DAT(석세스 대사 = 이벤트 스크립트) 걷기 도구
  머리 LE24 9개(구역) → 목록 → 하위 목록 → 본문. 본문 명령 길이·포인터 자리는 P_SCS 처리 함수
  (표 0x060D5D14)에서 확정 — docs/survey.md. 포인터는 전부 «파일 시작 기준 LE24»."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)

L = {c: 1 for c in range(0x7E)}
for c in range(0x50, 0x7E): L[c] = 3
for c in (0x68, 0x69, 0x6C, 0x6D, 0x6E, 0x6F): L[c] = 1
for c in (0x0A, 0x11, 0x20, 0x26, 0x33, 0x34, 0x49, 0x6A): L[c] = 2
for c in (0x03, 0x04, 0x1C, 0x1E, 0x35, 0x4C): L[c] = 3
for c in (0x05, 0x08, 0x28, 0x37): L[c] = 4
for c in (0x29, 0x2B, 0x2D, 0x3F, 0x41, 0x42): L[c] = 5
for c in (0x0B, 0x0D, 0x2E, 0x43): L[c] = 7
for c in (0x0C, 0x0E, 0x2F, 0x40, 0x44): L[c] = 8
PTR = {0x05: 1, 0x08: 1, 0x37: 1, 0x3F: 2, 0x0B: 4, 0x0D: 4, 0x2E: 4, 0x43: 4,
       0x0C: 5, 0x0E: 5, 0x2F: 5, 0x40: 5, 0x44: 5}
END = {0x00, 0x02, 0x05, 0x06, 0x07, 0x19, 0x1B, 0x1D}   # 뒤로 이어지지 않음
BAD = {0x2A, 0x2C, 0x30, 0x4F, 0x7E, 0x7F}


def le24(d, o): return d[o] | d[o + 1] << 8 | d[o + 2] << 16


class Walk:
    def __init__(s, d):
        s.d = d; n = len(d)
        s.kind = bytearray(n)      # 0 안 덮임 · 1 표 · 2 명령 시작 · 3 명령 속 · 4 글자 앞 · 5 글자 뒤
        s.ptrs = {}                # 포인터 자리 -> 목적지
        s.err = []; s.entries = set(); s.src = {}

    def table(s, a, b):
        out = []
        for o in range(a, b, 3):
            s.kind[o:o + 3] = b'\1\1\1'; s.ptrs[o] = le24(s.d, o); out.append(s.ptrs[o])
        return out

    def body(s, a, frm):
        st = [(a, frm)]; s.entries.add(a)
        while st:
            p, frm = st.pop()
            while True:
                if p >= len(s.d): s.err.append((p, '파일 끝 넘음', frm)); break
                k = s.kind[p]
                if k in (2, 4): break
                if k: s.err.append((p, '겹침 %d' % k, frm)); break
                s.src[p] = frm
                c = s.d[p]
                if c >= 0x80:
                    s.kind[p] = 4; s.kind[p + 1] = 5; p += 2; continue
                if c in BAD: s.err.append((p, '못 쓰는 코드 %02X' % c, frm)); break
                n = L[c]
                if c == 0x6B:                    # 점프표: 칸 수 = 첫 목적지·다음 덮인 자리로 결정
                    s.kind[p] = 2; s.kind[p + 1] = s.kind[p + 2] = 3; q = p + 3
                    lo = 1 << 30
                    while q + 3 <= len(s.d) and q < lo and not s.kind[q]:
                        t = le24(s.d, q)
                        if t >= len(s.d): break
                        if t > p: lo = min(lo, t)
                        s.kind[q:q + 3] = b'\1\1\1'; s.ptrs[q] = t; st.append((t, p)); q += 3
                    break
                s.kind[p] = 2
                for i in range(1, n): s.kind[p + i] = 3
                if c in PTR:
                    o = p + PTR[c]; t = le24(s.d, o); s.ptrs[o] = t
                    if t < len(s.d): st.append((t, p)); s.entries.add(t)
                    else: s.err.append((p, '포인터 밖 %06X' % t, frm))
                if c in END: break
                p += n


def gaps(k):
    out = []; i = 0
    while i < len(k):
        if k[i]: i += 1; continue
        j = i
        while j < len(k) and not k[j]: j += 1
        out.append((i, j)); i = j
    return out


def walk(d):
    w = Walk(d); secs = w.table(0, le24(d, 0))
    w.secs = secs; w.lists = {}; bodies = []
    for si, a in enumerate(secs):
        end = secs[si + 1] if si + 1 < len(secs) else len(d)
        top = w.table(a, le24(d, a)); w.lists[si] = (a, top)
        sub = sorted(set(top)); first = None
        for i, x in enumerate(sub):       # 하위 목록: 다음 목록 또는 지금까지 본 가장 앞 본문까지
            lim = sub[i + 1] if i + 1 < len(sub) else end
            lo = lim; o = x; ents = []
            while o + 3 <= min(lo, lim):
                t = le24(d, o)
                if not (a <= t < end): break
                ents.append(t); lo = min(lo, t if t > x else lo); o += 3
            w.table(x, o); bodies += [(t, x) for t in ents]
    for t, x in bodies:
        w.body(t, x)
    w.orphans = []
    while True:                            # 아무도 안 가리키는 죽은 대본도 풀어 포인터를 같이 옮긴다
        g = gaps(w.kind)
        if not g: break
        w.orphans.append(g[0]); w.body(g[0][0], -1 & 0xFFFFF)
        if not w.kind[g[0][0]]: w.kind[g[0][0]] = 9
    w.targets = set(w.ptrs.values())
    return w


def rebuild(d, w, new):
    """new = {글 조각 시작: (원래 길이, 새 바이트)} — 조각은 명령 경계여야 함. 포인터 전부 다시 계산"""
    mp = {}; out = bytearray(); p = 0; ps = []
    while p < len(d):
        mp[p] = len(out)
        if p in new:
            n, b = new[p]
            for q in range(p + 1, p + n):
                assert q not in w.ptrs and q not in w.targets, '조각 속 포인터·목적지 %05X' % q
            out += b; p += n; continue
        if p in w.ptrs:
            ps.append((len(out), w.ptrs[p])); out += b'\0\0\0'; p += 3; continue
        out.append(d[p]); p += 1
    mp[len(d)] = len(out)
    for o, t in ps:
        v = mp[t]; out[o:o + 3] = bytes((v & 255, v >> 8 & 255, v >> 16))
    return bytes(out), mp


def runs(d, w):
    """이어진 글자(0x80 이상) 조각 목록 — 목적지에서 끊음"""
    out = []; p = 0
    while p < len(d):
        if w.kind[p] != 4: p += 1; continue
        q = p + 2
        while q < len(d) and w.kind[q] == 4 and q not in w.targets: q += 2
        out.append((p, q)); p = q
    return out


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    for f in ('S_SERIFU.DAT', 'S_SERIFP.DAT'):
        d = open(os.path.join(ROOT, 'work', 'jp', f), 'rb').read(); w = walk(d); g = w.orphans
        print(f, len(d), '포인터', len(w.ptrs), '본문 입구', len(w.entries), '오류', len(w.err), '죽은 대본', len(g), sum(b - a for a, b in g))
        for si, (a, top) in w.lists.items(): print('  구역', si, '%05X' % a, ['%05X' % x for x in top][:12], len(top))
        for e in w.err[:15]: print('   ! %05X %s ← %05X' % e)
        for a, b in g[:25]: print('   빈틈 %05X~%05X %s | %s' % (a, b, d[a:b][:16].hex(' '), d[a:b][:40].decode('cp932', 'replace').replace('\n', '')))
