# -*- coding: utf-8 -*-
"""석세스 한글 빌드 → work/build/{ROGO.BIN,P_SCS.BIN,S_SERIFU.DAT,S_SERIFP.DAT} (원본과 같은 크기)
  글자 배정은 work/charmap.json 에 얼린다(있으면 새 글자만 뒤에)."""
import os, re, sys, json, struct
from collections import Counter, deque
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import sserif as Q, extract as X, rogo_font as F, merge_ko as M, names_ko as N, save_ko as V
from PIL import Image, ImageDraw, ImageFont
sys.stdout.reconfigure(encoding='utf-8')
JP = os.path.join(ROOT, 'work', 'jp'); OUT = os.path.join(ROOT, 'work', 'build')
BASE = 0x060A0000; ARR = 0x060D8204 - BASE; ENDT = 0x060D8204 + 0x81 * 4; KANA = 0x35B6C; NKANA = 172
FONT = r'C:/claude/utils/font/Galmuri-v2.40.3/Galmuri11.ttf'
W = 15
# 원본 코드·원본 그림 그대로 두는 부호
KEEP = {'！': '!', '？': '?', '（': '(', '）': ')', '「': '「', '」': '」', '・': '・', '♪': '♪', '▼': '▼', 'ー': '-', '／': '／'}
# 원본 코드는 두고 그림만 새로(줄 처음에서 생략되는 특수 코드)
REDRAW = {'、': ',', '。': '.'}


def cells(p):
    r = lambda o: struct.unpack_from('>I', p, o)[0]; code = {}
    for lead in range(0x81, 0xA0):
        t = r(ARR + lead * 4)
        if not BASE <= t < ENDT: continue
        for tr in list(range(0x40, 0x7F)) + list(range(0x80, 0xFD)):
            if t + tr * 2 - 0x80 >= ENDT: break          # 뒤는 포인터 배열
            w = struct.unpack_from('>H', p, t - BASE + tr * 2 - 0x80)[0]; v = (w & 0x3F) | ((w >> 2) & 0xFC0)
            if 0 < v < 972: code[lead << 8 | tr] = v
    return code


def charmap(rows, p):
    code = cells(p); path = os.path.join(ROOT, 'work', 'charmap.json')
    cm = json.load(open(path, encoding='utf-8')) if os.path.exists(path) else {}
    sj = lambda c: int.from_bytes(c.encode('cp932'), 'big')
    fixed = {ko: sj(jp) for jp, ko in {**KEEP, **REDRAW}.items()}; fixed[' '] = 0x8140
    for c, v in fixed.items(): assert c == ' ' or v in code, c
    need = Counter(c for _, _, k in rows for c in re.sub(r'\{[^}]*\}', '', k)); need.update(c for c in N.tables()[0].values()); need.update(c for t in V.T.values() for c in t)
    new = [c for c, _ in sorted(need.items(), key=lambda x: (-x[1], x[0])) if c not in fixed and c not in cm]
    busy = {code[v] for v in fixed.values() if v in code} | {code[v] for v in cm.values()}
    free = {}
    for c in sorted(code, key=lambda c: (c < 0x8800, c)):      # 한자 코드부터
        if code[c] not in busy and c not in (0x8140, 0x8141, 0x8142, 0x8149, 0x815E): free.setdefault(code[c], c)
    free = list(free.values())
    if len(new) > len(free): sys.exit('글꼴 칸 모자람: 필요 %d 여유 %d' % (len(new), len(free)))
    for c, v in zip(new, free): cm[c] = v
    json.dump(cm, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('글자 %d종 배정 (새 %d) · 남은 칸 %d' % (len(cm), len(new), len(free) - len(new)))
    return {**fixed, **cm}, code


_f = ImageFont.truetype(FONT, 12)
def draw(ch):
    """갈무리11(보통) 11x11 + 1칸 테두리 → 16x16 (0·1·2). 세로는 글꼴 기준선 고정, 한글은 가로도 고정"""
    im = Image.new('1', (24, 24)); d = ImageDraw.Draw(im); d.fontmode = '1'; d.text((4, 4), ch, font=_f, fill=1)
    bb = im.getbbox(); px = [[0] * 16 for _ in range(16)]
    if '가' <= ch <= '힣': ox = 2 - HX
    elif ch in ',.': ox = 2 - bb[0]
    else: ox = (16 - (bb[2] - bb[0])) // 2 - bb[0]
    pts = [(x + ox, y + 2 - HY) for y in range(24) for x in range(24) if im.getpixel((x, y))]
    for x, y in pts:
        assert 1 <= x < 15 and 0 <= y < 16, (ch, bb)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if 0 <= y + dy < 16: px[y + dy][x + dx] = 2
    for x, y in pts: px[y][x] = 1
    return px


def _origin():
    """한글 잉크 상자의 왼쪽 위(24x24 임시판 기준)"""
    bs = []
    for c in range(0xAC00, 0xD7A4, 7):
        im = Image.new('1', (24, 24)); d = ImageDraw.Draw(im); d.fontmode = '1'; d.text((4, 4), chr(c), font=_f, fill=1); bs.append(im.getbbox())
    return min(b[0] for b in bs), min(b[1] for b in bs)
HX, HY = _origin()


# ---- 줄바꿈 ----
CALLW = {0x16: 4, 0x17: 5, 0x0F: 5, 0x18: 5, 0x1F: 5, 0x13: 4, 0x14: 4, 0x15: 4, 0x31: 3, 0x32: 4, 0x3B: 3, 0x3C: 3, 0x45: 4, 0x46: 3, 0x47: 3, 0x1C: 4, 0x1E: 4, 0x4C: 4, 0x6C: 3, 0x6D: 3, 0x4E: 3}
TOK = re.compile(r'\{([^}]*)\}|(.)', re.S)
BRK = set(',.!?)」・♪')


def wrap(t, col):
    """토큰 든 글에 줄바꿈(／) 넣기 → (글, 끝 칸)"""
    items = []                                        # (글자열, 폭, 종류)  종류 t 글자 · s 공백 · n 줄 · 0 폭없음
    for m in TOK.finditer(t):
        if m[1] is not None:
            b = bytes.fromhex(X.REV.get(m[1], m[1])); c = b[0]
            items.append((m[0], CALLW.get(c, 0), 'n' if c in (1, 9, 0x1A) else 't' if c in CALLW else '0'))
        else: items.append((m[2], 1, 's' if m[2] == ' ' else 'n' if m[2] == '／' else 't'))
    out = []; i = 0
    while i < len(items):
        s, w, k = items[i]
        if k == 'n': out.append(s); col = 0; i += 1; continue
        if k == '0': out.append(s); i += 1; continue
        if k == 's':
            if col >= W: out.append('／'); col = 0; i += 1; continue  # 15칸 꽉 참 → 이미 꺾임. ／ 는 줄 처음이면 무시됨(공백은 그려짐)
            j = i + 1; nw = word(items, j)
            if col + 1 + nw > W and nw and col: out.append('／'); col = 0
            else: out.append(s); col += (1 if col else 0)
            i += 1; continue
        nw = word(items, i)
        if col and col < W and col + nw > W and nw <= W: out.append('／'); col = 0
        if col >= W: col = 0
        while True:                                    # 낱말 통째로
            s, w, k = items[i]; out.append(s); col += w; i += 1
            if col > W: col -= W
            if i >= len(items) or items[i][2] in 'sn': break
            if s in BRK and not (items[i][0] in BRK) and items[i][2] == 't': break
    return ''.join(out), col


def word(items, i):
    n = 0
    while i < len(items) and items[i][2] not in 'sn':
        n += items[i][1]
        if items[i][0] in BRK:
            j = i + 1
            while j < len(items) and items[j][2] == '0': j += 1
            if j >= len(items) or items[j][0] not in BRK: break
        i += 1
    return n


def start_cols(d, w, ko):
    """대본을 앞에서부터 따라가며 조각이 시작되는 칸(앞 조각에 이어지는 경우)을 구함"""
    col = {}; q = deque((e, 0) for e in sorted(w.entries) if e in w.lead)
    seen = set()
    def go(q):
        while q:
            p, c = q.popleft()
            while p < len(d) and p not in seen:
                seen.add(p)
                if p in ko:
                    col[p] = c; n, t = ko[p]; c = wrap(t, c)[1]; p += n; continue
                if w.kind[p] not in (2, 4): break
                op = d[p]
                if op >= 0x80: p += 2; c += 1; continue
                n = Q.L[op]
                if op == 0x6B:
                    x = p + 3
                    while x in w.ptrs: q.append((w.ptrs[x], c)); x += 3
                    break
                if op in Q.PTR: q.append((w.ptrs[p + Q.PTR[op]], c))
                if op in (1, 9, 0x1A): c = 0
                if op in CALLW: c = (c + CALLW[op]) % W
                if op in Q.END: break
                p += n
    go(q)
    for e in sorted(w.entries): go(deque([(e, 0)]))
    return col


# ---- 자칭 + 조사 ----
#  코드 16 = 자칭 표(구역 8 목록 4, 12칸). 안 쓰는 말끝 코드 17·0F·18·1F 의 처리 함수 자리에 16 의 함수(0x40 B)를 그대로 옮기고
#  목록 번호만 5·7·6·8 로 → 그 목록들을 파일 끝에 붙인 새 12칸 표로 바꾼다
FORMS = [('나', '나는', '내가', '내', '나를'), ('나', '나는', '내가', '내', '나를')] + [(n, n + a, n + b, n + '의', n + c) for n, a, b, c in
         (('이 몸', '은', '이', '을'), ('본인', '은', '이', '을'))] + [('내', '내는', '내가', '내', '내를'), ('이 사람', '이 사람은', '이 사람이', '이 사람의', '이 사람을'),
         ('지', '지는', '지가', '지', '지를'), ('이놈', '이놈은', '이놈이', '이놈의', '이놈을'), ('미', '미는', '미가', '미의', '미를'), ('저', '저는', '제가', '제', '저를'),
         ('소인', '소인은', '소인이', '소인의', '소인을'), ('짐', '짐은', '짐이', '짐의', '짐을')]
HAND = [(0x060B3E04, 5, 1), (0x060B3F90, 7, 2), (0x060B3EE0, 6, 3), (0x060B3F38, 8, 4)]   # (처리 함수, 목록 번호, FORMS 칸)


def jaching_code(p):
    f = lambda a: a - 0x060A0000
    src = bytes(p[f(0x060B3DC4):f(0x060B3E04)]); assert src[0x1E:0x20] == b'\xE5\x04' and src[-4:] == b'\x06\x0B\x1B\x88'
    for a, li, _ in HAND: assert a % 4 == 0; b = bytearray(src); b[0x1F] = li; p[f(a):f(a) + 0x40] = b


def jaching_data(b, w, mp, enc):
    """파일 끝에 12칸 표 + 글(끝 02)을 붙이고 구역 8 의 목록 포인터를 그리로"""
    b = bytearray(b); le = lambda v: bytes((v & 255, v >> 8 & 255, v >> 16)); at = {}
    top = Q.le24(w.d, 3 * 8)
    for _, li, k in HAND:
        cell = []
        for fm in FORMS:
            t = fm[k]
            if t not in at: at[t] = len(b); b += X.encode(t, enc) + b'\x02'
            cell.append(at[t])
        o = mp[top + 3 * li]; assert Q.le24(b, o) == mp[w.ptrs[top + 3 * li]]; b[o:o + 3] = le(len(b)); b += b''.join(map(le, cell))
    return bytes(b)


def main():
    os.makedirs(OUT, exist_ok=True)
    rows = [l.rstrip('\n').split('\t') for l in open(os.path.join(ROOT, 'work', 'tsv', 'success.tsv'), encoding='utf-8')][1:]
    loc = json.load(open(os.path.join(ROOT, 'work', 'tsv', 'success_loc.json')))
    p = bytearray(open(os.path.join(JP, 'P_SCS.BIN'), 'rb').read()); cm, code = charmap(rows, p)
    enc = lambda c: struct.pack('>H', cm[c])
    # 글꼴
    r = bytearray(open(os.path.join(JP, 'ROGO.BIN'), 'rb').read()); keep = set(KEEP.values()) | {' '}
    for c, v in cm.items():
        if c in keep: continue
        r[code[v] * 64:code[v] * 64 + 64] = F.encode(draw(c))
    # 이름 가나 표: 입력판에 새로 놓은 음절과 같은 번호로
    for n, c in N.tables()[0].items():
        assert p[KANA + n * 2] in (0x82, 0x83); p[KANA + n * 2:KANA + n * 2 + 2] = enc(c)
    jaching_code(p); import name_hook as H; H.patch(p)
    open(os.path.join(OUT, 'ROGO.BIN'), 'wb').write(r); open(os.path.join(OUT, 'P_SCS.BIN'), 'wb').write(p)
    prev = {}
    for f in 'UP':
        d = open(os.path.join(JP, 'S_SERIF%s.DAT' % f), 'rb').read(); w = Q.walk(d)
        ko = {a: (b - a, k) for i, t, k in rows for g, a, b in loc[i] if g == f}
        w.lead = {t for o, t in w.ptrs.items() if w.kind[o] == 1}; sc = start_cols(d, w, ko)
        new = {}; cont = 0
        for a, (n, k) in ko.items():
            t, _ = wrap(k, sc.get(a, 0)); cont += bool(sc.get(a, 0))
            assert t.replace('／', '').replace(' ', '') == k.replace('／', '').replace(' ', '')
            new[a] = (n, X.encode(t, enc)); prev[f, a] = t
        b, mp = Q.rebuild(d, w, new); w2 = Q.walk(b)
        assert not w2.err and all(w2.ptrs[mp[o]] == mp[t] for o, t in w.ptrs.items())
        b = jaching_data(b, w, mp, enc)
        assert len(b) <= len(d), '크기 넘침'
        print('S_SERIF%s' % f, len(d), '→', len(b), '(0 채움 %d)' % (len(d) - len(b)), '이어지는 조각', cont)
        open(os.path.join(OUT, 'S_SERIF%s.DAT' % f), 'wb').write(b.ljust(len(d), b'\0'))
    json.dump({'%s%05X' % k: v for k, v in prev.items()}, open(os.path.join(ROOT, 'work', 'wrapped.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)


if __name__ == '__main__': main()
