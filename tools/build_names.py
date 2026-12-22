# -*- coding: utf-8 -*-
"""이름 글꼴·이름 표·이름 입력판·저장 안내 한글 → work/build
  T_KAN.BIN(경기·오더 이름) · SCS_HFNT.TFR(석세스 반각) · 석세스 OPD 8벌(16×16 이름 글자·가나판·머리 글자)
  · 리그 OPD 14벌(8×8 이름) · 0.BIN(선수 312명 + 저장 안내). build_opd.py·build.py 뒤에 돌린다."""
import os, sys, json, struct, functools
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT); sys.path[:0] = ['tools', 'work']
sys.stdout.reconfigure(encoding='utf-8')
from PIL import Image, ImageDraw, ImageFont
import opd, opdlib as L, names, names_ko as N, save_ko as V
JP, OUT = 'work/jp/', (sys.argv[1] if len(sys.argv) > 1 else 'work/build/')     # 바탕만 다시 만들 때 = work/build_base/
GF = 'C:/claude/utils/font/Galmuri-v2.40.3/'
FONT = {k: ImageFont.truetype(GF + f, s) for k, (f, s) in {'11': ('Galmuri11.ttf', 12), '11c': ('Galmuri11-Condensed.ttf', 12), '7': ('Galmuri7.ttf', 8)}.items()}
SMALL, LEG, BIG, NAMES = N.tables()
SCS = 'DAT_SEL0 SCS_MAIN SCS_SEL0 SCS_TRKU SCS_TSU0 SCS_TSU1 SCS_UBAT SCS_UPIT'.split()
LG = ['SS_LEG%d' % i for i in range(1, 8)] + 'SS_PNT6 SS_PNT61 SS_PNT62 SS_PNT63 SS_PNT64 SS_REC1 SS_SIKEK'.split()


# 된소리 홀자음은 좁은 칸에서 뭉개져 점을 직접 찍음(7×9)
TW = {'ㄲ': '###.###|..#...#|..#...#|..#...#|..#...#|..#...#|..#...#|..#...#|..#...#', 'ㄸ': '###.###|#...#..|#...#..|#...#..|#...#..|#...#..|#...#..|#...#..|###.###',
      'ㅃ': '#.#.#.#|#.#.#.#|#.#.#.#|###.###|#.#.#.#|#.#.#.#|#.#.#.#|#.#.#.#|###.###', 'ㅆ': '.#...#.|.#...#.|.#...#.|.#...#.|.#...#.|#.#.#.#|#.#.#.#|#.#.#.#|#.#.#.#',
      'ㅉ': '###.###|.#...#.|.#...#.|.#...#.|.#...#.|#.#.#.#|#.#.#.#|#.#.#.#|#.#.#.#'}


def ink(items, W, H):
    """[(글자, 글꼴, x, y)] → 0·1 채움"""
    im = Image.new('1', (W, H)); d = ImageDraw.Draw(im); d.fontmode = '1'
    for c, f, x, y in items:
        if c in TW:
            for q, r in enumerate(TW[c].split('|')):
                for p, v in enumerate(r):
                    if v == '#' and x - 1 + p < W: im.putpixel((x - 1 + p, y + 1 + q), 1)
        else: d.text((x, y), c, font=FONT[f], fill=1)
    return [[1 if im.getpixel((x, y)) else 0 for x in range(W)] for y in range(H)]
def outline(F):
    H, W = len(F), len(F[0])
    return [[1 if F[y][x] else 2 if any(F[b][a] for b in range(max(0, y - 1), min(H, y + 2)) for a in range(max(0, x - 1), min(W, x + 2))) else 0 for x in range(W)] for y in range(H)]
TOP = 1      # 갈무리11 잉크 = 글줄 위에서 1~11 → 칸 안 2~12
def narrow(c): return outline(ink([(c, '11c', 1, TOP + 1)], 8, 16))
def wide(c): return outline(ink([(c, '11', 3, TOP + 1)], 16, 16))
def tiny(c):
    """8×8: 채움 1 + 오른쪽·아래 그림자 2 (원본과 같은 방식)"""
    F = ink([(c, '7', 0, -1)], 8, 8); O = [r[:] for r in F]
    for y in range(8):
        for x in range(8):
            if not F[y][x] and ((x and F[y][x - 1]) or (y and F[y - 1][x]) or (x and y and F[y - 1][x - 1])): O[y][x] = 2
    return O
def kan(px):
    b = b''
    for r in px: b += struct.pack('<H', sum(v << (14 - 2 * x) for x, v in enumerate(r)))
    return b
def nib(px): v = [c for r in px for c in r]; return bytes(v[i] << 4 | v[i + 1] for i in range(0, len(v), 2))
def halves(px): return [r[:8] for r in px], [r[8:] for r in px]


def name_cells():
    """이름 → 번호 6개, 새로 그린 칸 {번호: 8×16}"""
    code = {c: n for n, c in BIG.items()}; low = {c: n for n, c in SMALL.items()}; new = {}; key = {}
    pool = iter([n for n in range(0x3D2, 0x4FF)])
    def cell(k, make):
        if k not in key: key[k] = next(pool); new[key[k]] = make()
        return key[k]
    out = {}; E = N.FREE
    def phase(a, b):      # 24화소 = 두 글자(12칸 간격)
        return outline(ink([(a, '11', 1, TOP + 1), (b, '11', 13, TOP + 1)], 24, 16))
    for n in sorted(set(NAMES)):
        if '.' in n:
            F = outline(ink([(c, '11', x, TOP + 1) for c, x in zip(n, (9, 21, 27))], 48, 16)); w = [cell((n, i), lambda i=i: [r[i * 8:i * 8 + 8] for r in F]) for i in range(6)]
        elif len(n) == 1: w = [E, E, code[n], code[n] + 1, E, E]
        elif len(n) == 2: w = [code[n[0]], code[n[0]] + 1, E, E, code[n[1]], code[n[1]] + 1]
        elif len(n) == 3: w = [x for c in n for x in (code[c], code[c] + 1)]
        elif len(n) == 4:
            w = []
            for a, b in (n[:2], n[2:]):
                w += [cell(('L', a), lambda: [r[:8] for r in phase(a, ' ')]), cell(('M', a, b), lambda: [r[8:16] for r in phase(a, b)]), cell(('R', b), lambda: [r[16:] for r in phase(' ', b)])]
        else:
            assert len(n) <= 6, n; w = [low[c] if c in low else cell(('S', c), lambda c=c: narrow(c)) for c in n] + [E] * (6 - len(n))
        out[n] = w
    # L·R 칸의 경계: 옆 글자 테두리가 0열로 넘어오는 것은 M 에 이미 들어 있고, L 의 7열·R 의 0열은 같은 글자 안이라 온전
    return out, new
def load(f):
    p = OUT + f if os.path.exists(OUT + f) else JP + f; return bytearray(open(p, 'rb').read())


def tkan(new):
    k = bytearray(open(JP + 'T_KAN.BIN', 'rb').read())
    def put(n, px): k[n * 32:n * 32 + 32] = kan(px)
    for n, c in SMALL.items(): put(n, narrow(c))
    for n, c in BIG.items(): a, b = halves(wide(c)); put(n, a); put(n + 1, b)
    for n, px in new.items(): put(n, px)
    open(OUT + 'T_KAN.BIN', 'wb').write(k); return k
def hfnt():
    b = bytearray(open(JP + 'SCS_HFNT.TFR', 'rb').read())
    for n, c in SMALL.items(): b[20 + n * 64:84 + n * 64] = nib(narrow(c))
    open(OUT + 'SCS_HFNT.TFR', 'wb').write(b)
def kana_board(C, A, name):
    """가나판 그림(x 0~, 5칸씩 네 덩이, 줄 16) → 한글. C 는 캔버스"""
    g = N.grids()[0]; X = [0, 8, 16, 24, 32, 48, 56, 64, 72, 80, 96, 104, 112, 120, 128, 144, 152, 160, 168, 176]; O = [r[:] for r in C]
    import name_hook as H                    # 조합판: 자모 세 줄, 아래는 안내(누르면 아무 일 없음)
    for r in O: r[:] = [0] * len(r)
    def line(cs, y):
        F = outline(ink(cs, len(C[0]), 16))
        for q in range(16):
            for x, v in enumerate(F[q]):
                if v and A[y + q][x]: O[y + q][x] = v      # 묶음 사이 틈(조각 없음)으로 넘친 테두리는 버림
    for r, row in enumerate(H.GRID): line([(c, '11c', X[k] + 1, TOP + 1) for k, c in enumerate(row) if c != ' '], r * 16)
    for y, ws in ((80, ('자음과', '모음을', '차례로', '누르면')), (96, ('', '글자가', '됩니다', ''))): line([(c, '11', 48 * g + 2 + 12 * k, TOP + 1) for g, t in enumerate(ws) for k, c in enumerate(t)], y)
    for y in range(len(O)):                     # 조각이 없는 자리는 그릴 수 없다
        for x in range(len(O[0])): assert A[y][x] or not O[y][x], ('조각 없는 자리', x, y)
    return O
def league_board(I, O):
    """SS_LEG5 배경의 입력판(채움 1·테두리 2) → 같은 자리 한글"""
    g = N.grids()[1]; X = [x + 8 * i for x in (32, 80, 136, 184) for i in range(5)]
    from collections import Counter
    bg = Counter(I[y][x] for y in range(72, 216) for x in range(32, 224)).most_common(1)[0][0]
    for r in range(9):
        cs = [(X[c], LEG[g[r * 20 + c]]) for c in range(20) if g[r * 20 + c] in LEG]; Y = 72 + 16 * r
        F = outline(ink([(c, '11c', x + 1, TOP + 1) for x, c in cs], 256, 16))
        for x, c in cs:
            for y in range(16):
                for i in range(9):
                    v = F[y][x + i]
                    if i < 8 or v and (x + 8) % 16: O[Y + y][x + i] = v or bg
    return O
CHO = 'ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ'
def scs(f):
    d = load(f + '.OPD'); j = JP + f + '.OPD'; src, rr = opd.load(j); n = struct.unpack_from('>I', src, 0x10)[0]; R = {r[0]: r for r in rr}
    q = 0x14 + 12 * n; base = q + 4 + 512 * struct.unpack_from('>I', src, q)[0] + 4; T = N.grids()[3]; C = N.grids()[2]; G = {g[0][0]: g for g in opd.groups(rr)}
    adr = lambda i: base + struct.unpack_from('>I', d, 0x14 + 12 * i + 8)[0]; org = lambda i: base + struct.unpack_from('>I', src, 0x14 + 12 * i + 8)[0]
    touched = set()
    # 한자 자리 16×16
    where = {}
    for i, t in enumerate(T):
        c = 0x100 + 2 * i
        if c in BIG: assert adr(t) == org(t), (f, t); d[adr(t):adr(t) + 128] = nib(wide(BIG[c])); touched.add(adr(t)); where[t] = BIG[c]
    assert len(touched) == 360
    # 머리 글자(あ い …) → 그 줄 첫 글자의 초성. 가나판과 그림을 같이 쓰던 것은 떼어 낸다
    gi = lambda k: next(i for ff, i, _ in L.K[k] if ff == f + '.OPD')
    board = G[gi(470)]; used = {org(r[0]) for r in board}; heads = []
    for k in range(471, 524):
        g = G[gi(k)]; h = sorted((r for r in g if r[2] == 8), key=lambda r: r[5])
        if not h: continue
        assert len(h) == 2 and h[1][5] - h[0][5] == 8; first = min((r for r in g if r[2] == 16), key=lambda r: r[4]); s = where[first[0]]
        heads.append((h[0][0], h[1][0], CHO[(ord(s) - 0xAC00) // 588]))
    slot = [(org(a), org(b)) for a, b, _ in heads if org(a) not in used and org(b) not in used]; slot = list(dict.fromkeys(slot)); place = {}
    flat = [x for s in slot for x in s]; assert len(set(flat)) == len(flat)
    for a, b, c in heads:
        if c not in place:
            place[c] = slot.pop(0); px = narrow(c)
            for o, p in zip(place[c], (px[:8], px[8:])): d[o:o + 32] = nib(p)
        for i, o in zip((a, b), place[c]): struct.pack_into('>I', d, 0x14 + 12 * i + 8, o - base)
    # 가나판
    # 맨 아랫줄 첫 칸은 원래 작은 っ 라 윗반 조각이 없다 → 끝의 8×8 두 조각을 8×16 하나로 합치고 남은 조각을 거기에 쓴다
    for r in board[2:]: assert adr(r[0]) == org(r[0])
    lo, up = board[0], board[1]; assert lo[2:4] == up[2:4] == (8, 8) and lo[4] == up[4] and lo[5] == up[5] + 8 and not any(r[4] == 0 and r[5] == 128 for r in board)
    o = next(min(s) for s in slot if abs(s[0] - s[1]) == 32); board = list(board)
    board[0] = (lo[0], lo[1], 8, 16, lo[4], up[5], o, lo[7]); board[1] = (up[0], up[1], 8, 8, 0, 128, up[6], up[7])
    for r in board[:2]: struct.pack_into('>BBhhI', d, 0x14 + 12 * r[0] + 2, r[2], r[3], r[4], r[5], r[6] - base)
    t = bytearray(src); t[o:o + 64] = src[up[6]:up[6] + 32] + src[lo[6]:lo[6] + 32]; t[up[6]:up[6] + 32] = bytes(32); d[o:o + 64] = t[o:o + 64]; d[up[6]:up[6] + 32] = bytes(32)
    I, A = L.canvas(t, board); O = kana_board(I, A, f); assert len(I) == 144 and len(I[0]) == 184
    L.store(d, A, [[-1] * len(r) for r in I], O); bk, _ = L.canvas(d, board); bad = sum(a != b for x, y in zip(bk, O) for a, b in zip(x, y))
    assert len(d) == len(src); open(OUT + f + '.OPD', 'wb').write(d); return f, len(heads), len(place), bad, bk
def league(f):
    d = load(f + '.OPD'); src = open(JP + f + '.OPD', 'rb').read(); n = struct.unpack_from('>I', src, 0x10)[0]; q = 0x14 + 12 * n
    base = q + 4 + 512 * struct.unpack_from('>I', src, q)[0] + 4
    A = {}
    for i in range(n):
        fl, w, h, x, y, o = struct.unpack_from('>HBBhhI', src, 0x14 + 12 * i)
        if fl & 0x2000: A.setdefault(o, []).append(i)
    for k, c in LEG.items():
        i = 0xD00 + k; e = struct.unpack_from('>HBBhhI', d, 0x14 + 12 * i); assert e == struct.unpack_from('>HBBhhI', src, 0x14 + 12 * i) and e[1:3] == (8, 8) and e[0] & 0x200, (f, k, e)
        assert A[e[5]] == [i], (f, i, A[e[5]]); o = base + e[5]; assert d[o:o + 32] in (src[o:o + 32], nib(tiny(c))); d[o:o + 32] = nib(tiny(c))
    open(OUT + f + '.OPD', 'wb').write(d)
def main_bin(tab):
    b = bytearray(open(JP + '0.BIN', 'rb').read()); src = bytes(b); B = 0x0600C000; import roster; R = roster.rows(); assert len(R) == 312
    # 이름 표: 투수 12팀×10 다음 야수 12팀×16 (원고 순서 그대로)
    m = {}
    for i, r in enumerate(R):
        o = 0x45350 + 36 * i; w = struct.unpack_from('>6H', src, o); assert m.setdefault(w, r[2]) == r[2], (hex(o), r); struct.pack_into('>6H', b, o, *tab[r[3]])
    # 저장 안내: 문자열 자리를 모아 다시 나눠 쓴다
    cm = json.load(open('work/charmap.json', encoding='utf-8')); import build as BD
    fx = {k2: int.from_bytes(k1.encode('cp932'), 'big') for k1, k2 in {**BD.KEEP, **BD.REDRAW}.items()}; fx[' '] = 0x8140
    u = lambda o: struct.unpack_from('>I', src, o)[0]; S = {}
    for o in V.T:
        s = u(o) - B; assert 0x23000 < s < 0x25800; e = s
        while src[e]: e += 2
        z = e + 1
        while z % 4: z += 1       # 끝 0 + 4바이트 맞춤
        S[s] = z
    for o in range(0, len(src) - 3, 4):
        if u(o) - B in S: assert o in V.T, ('원고에 없는 참조', hex(o))
    enc = {t: b''.join(struct.pack('>H', {**fx, **cm}[c]) for c in t) + b'\0\0' for t in set(V.T.values())}
    assert max(len(t) for t in enc) <= 14
    reg = []
    for a, z in sorted(S.items()):
        if reg and reg[-1][1] == a: reg[-1][1] = z
        else: reg.append([a, z])
    for a, z in reg: b[a:z] = bytes(z - a)
    pos = {}
    for t, e in sorted(enc.items(), key=lambda q: (-len(q[1]), q[0])):
        n = len(e) + 3 & ~3; r = min((r for r in reg if r[1] - r[0] >= n), key=lambda r: (r[1] - r[0], r[0]), default=None); assert r, ('자리 없음', t, reg)
        b[r[0]:r[0] + len(e)] = e; pos[t] = r[0]; r[0] += n
    for o, t in V.T.items(): struct.pack_into('>I', b, o, B + pos[t])
    assert len(b) == len(src); open(OUT + '0.BIN', 'wb').write(b)
    chg = [i for i in range(len(b)) if b[i] != src[i]]
    ok = lambda i: 0x45350 <= i < 0x45350 + 36 * 312 and (i - 0x45350) % 36 < 12 or any(s <= i < e for s, e in S.items()) or any(o <= i < o + 4 for o in V.T)
    assert all(map(ok, chg)); print('0.BIN 바뀐 바이트', len(chg), '· 안내', len(enc), '문장 / 자리', len(S), '· 범위 밖 변경 0')


if __name__ == '__main__':
    from concurrent.futures import ThreadPoolExecutor
    tab, new = name_cells(); print('이름', len(tab), '· 새 칸', len(new), '/', 0x4FF - 0x3D2)
    k = tkan(new); hfnt(); print('석세스', [scs(f)[:4] for f in SCS]); [league(f) for f in LG]; main_bin(tab)
