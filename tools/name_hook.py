# -*- coding: utf-8 -*-
"""석세스 이름 입력 «조합» 판 = 자모 조합 (2026-12-22 하스피 «이름입력판 조합형 ㄱ»). 규칙 = snatcher/coder jamo.py 와 같음
 원래 글자 넣기 함수 0x060AF9A8(0x1C4 B)를 새로 쓰고, 음절판 표(0x060D4F92~)·가나판 표(~0x060D559E)는 줄 표로 줄여 그 자리에 조합 코드·표를 둔다.
 이름 = u16 6칸(0x06091A50). 음절 = 두 칸(번호, 번호+1) · 홀자음 = 좁은 글자 한 칸 + 빈칸 04FF.
 이름 글꼴에 없는 음절은 «그 꼴로 시작하는 음절이 있으면» 화면은 그대로 두고 속으로만 기억했다가 받침이 오면 완성한다(벼→변).
 python tools/name_hook.py → 흉내 시험"""
import os, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path[:0] = [HERE, os.path.join(ROOT, 'work')]
import sh2asm, names_ko as N
B0 = 0x060A0000; FN = 0x060AF9A8; FNE = 0x060AFB6C; TB = 0x060D4F94; TBE = 0x060D559E
CHO = 'ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ'; JUNG = 'ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ'; JONG = ' ㄱㄲㄳㄴㄵㄶㄷㄹㄺㄻㄼㄽㄾㄿㅀㅁㅂㅄㅅㅆㅇㅈㅊㅋㅌㅍㅎ'
JAMO = CHO + JUNG
GRID = ['ㄱㄴㄷㄹㅁㅂㅅㅇㅈㅊㅏㅑㅓㅕㅗㅛㅜㅠㅡㅣ', 'ㅋ ㅌ ㅍㅎ    ㅐ ㅔ ㅒㅖ ㅢ  ', 'ㄲ ㄸ ㅃㅆ ㅉ  ㅘ ㅙ ㅚㅝㅞ ㅟ ']
JOC = [JONG.find(c) if c in JONG else 0 for c in CHO]
COMP = [(JONG.index(a), CHO.index(b), JONG.index(c)) for a, b, c in ('ㄱㅅㄳ', 'ㄴㅈㄵ', 'ㄴㅎㄶ', 'ㄹㄱㄺ', 'ㄹㅁㄻ', 'ㄹㅂㄼ', 'ㄹㅅㄽ', 'ㄹㅌㄾ', 'ㄹㅍㄿ', 'ㄹㅎㅀ', 'ㅂㅅㅄ')]
VCOMP = [(JUNG.index(a), JUNG.index(b), JUNG.index(c)) for a, b, c in ('ㅗㅏㅘ', 'ㅗㅐㅙ', 'ㅗㅣㅚ', 'ㅜㅓㅝ', 'ㅜㅔㅞ', 'ㅜㅣㅟ', 'ㅡㅣㅢ')]
SPLIT = [(0, 0)] + [next(((a, b) for a, b, c in COMP if c == t), (0, CHO.index(JONG[t]) if JONG[t] in CHO else 0)) for t in range(1, 28)]


def data():
    """→ (바이트, 이름표) : 표 전부"""
    _, _, big, _ = N.tables(); C = N.grids()[2]; at = {}; o = bytearray()
    def add(n, b, al=1):
        while (TB + len(o)) % al: o.append(0)
        at[n] = TB + len(o); o.extend(b)
    key = [0xFFFF] * 361
    for c, s in big.items(): k = ord(s) - 0xAC00; key[(c - 0x100) // 2] = (k // 588) << 10 | (k // 28 % 21) << 5 | k % 28
    add('KEY', struct.pack('>361H', *key), 2)
    rows = []; exc = []
    for r in range(54):
        w = C[r * 11:r * 11 + 11]; n = sum(v != N.FREE for v in w); assert all(v != N.FREE for v in w[:n]); st = w[0] if n else 0x100; rows.append(n << 12 | st)
        exc += [(r, c, w[c]) for c in range(n) if w[c] != st + 2 * c]
    add('ROW', struct.pack('>54H', *rows), 2); add('EXC', b''.join(struct.pack('>BBH', *e) for e in exc) + b'\xff\xff\xff\xff', 2)
    add('GRID', bytes(JAMO.index(c) if c != ' ' else 0xFF for r in GRID for c in r)); assert len(GRID) * 20 == 60 and all(len(r) == 20 for r in GRID)
    small = N.tables()[0]; rv = {s: c for c, s in small.items()}
    add('JCODE', bytes(rv[c] for c in CHO)); add('JOC', bytes(JOC)); add('COMP', b''.join(map(bytes, COMP)) + b'\xff'); add('VCOMP', b''.join(map(bytes, VCOMP)) + b'\xff')
    add('SPLIT', b''.join(map(bytes, SPLIT)))
    add('LCODE', b'\0\0', 2); add('LKEY', b'\0\0'); add('LPOS', b'\xff')
    return bytes(o), at


# r8 = 이름 칸, r9 = &칸 위치(u16), r10 = 화면 상태, r11 = 칸 위치
MAIN = '''
  mov.l r8,@-r15
  mov.l r9,@-r15
  mov.l r10,@-r15
  mov.l r11,@-r15
  mov.l r12,@-r15
  mov.l r13,@-r15
  mov.l r14,@-r15
  sts.l pr,@-r15
  mov.l #0x0601C020,r1
  jsr @r1
  nop
  mov.l #0x06091A50,r8
  mov.l #0x06083F02,r9
  mov.l #0x0608CCC0,r10
  mov.w @r9,r11
  extu.w r11,r11
  mov #0x54,r0
  mov.w @(r0,r10),r1
  tst r1,r1
  bf kana
  mov #4,r1
  cmp/hi r1,r11
  bt out
  mov #0x4E,r0
  mov.w @(r0,r10),r2
  mov #0x56,r0
  mov.w @(r0,r10),r1
  add r1,r2
  add #-1,r2
  extu.w r2,r2
  mov #53,r1
  cmp/hi r1,r2
  bf rok
  add #-54,r2
  extu.w r2,r2
rok:
  mov #0x4C,r0
  mov.w @(r0,r10),r3
  extu.w r3,r3
  mov.l #%(ROW)d,r1
  mov r2,r0
  add r0,r0
  mov.w @(r0,r1),r5
  extu.w r5,r5
  mov r5,r6
  shlr8 r6
  shlr2 r6
  shlr2 r6
  mov.l #0x4FF,r4
  cmp/hs r6,r3
  bt put
  mov.l #0xFFF,r4
  and r5,r4
  add r3,r4
  add r3,r4
  shll8 r2
  or r3,r2
  mov.l #%(EXC)d,r5
exl:
  mov.w @r5+,r6
  mov.w @r5+,r7
  cmp/pz r6
  bf put
  cmp/eq r2,r6
  bf exl
  mov r7,r4
put:
  mov r11,r5
  bsr putw
  nop
  mov.l #%(LPOS)d,r1
  mov #-1,r2
  mov.b r2,@r1
  add #2,r11
  mov #5,r1
  cmp/hi r1,r11
  bf setp
  mov #4,r11
  mov.w r11,@r9
  mov #1,r1
  mov.l #0x06083F00,r2
  mov.w r1,@r2
  mov.l #0x060BA094,r1
  jsr @r1
  nop
  bra out
  nop
setp:
  mov.w r11,@r9
  bra out
  nop
kana:
  mov #0x4E,r0
  mov.w @(r0,r10),r2
  extu.w r2,r2
  mov #2,r1
  cmp/hi r1,r2
  bt out
  mov #0x4C,r0
  mov.w @(r0,r10),r3
  extu.w r3,r3
  shll2 r2
  mov r2,r0
  shll2 r0
  add r2,r0
  add r3,r0
  mov.l #%(GRID)d,r1
  mov.b @(r0,r1),r12
  cmp/pz r12
  bf out
  mov.l #kcomb,r1
  jsr @r1
  nop
out:
  lds.l @r15+,pr
  mov.l @r15+,r14
  mov.l @r15+,r13
  mov.l @r15+,r12
  mov.l @r15+,r11
  mov.l @r15+,r10
  mov.l @r15+,r9
  rts
  mov.l @r15+,r8
putw:
  mov r5,r1
  add r1,r1
  add r8,r1
  mov r1,r0
  mov.w @(2,r0),r0
  extu.w r0,r2
  mov.w r4,@r1
  mov r2,r3
  shlr8 r3
  tst r3,r3
  bt pw1
  mov r2,r0
  and #1,r0
  tst r0,r0
  bf pw1
  mov.l #0x4FF,r0
  mov.w r0,@(4,r1)
pw1:
  mov.l #0x4FF,r0
  mov r4,r3
  shlr8 r3
  tst r3,r3
  bt pw2
  cmp/eq r0,r4
  bt pw2
  mov r4,r0
  add #1,r0
pw2:
  rts
  mov.w r0,@(2,r1)
find:
  mov r4,r2
  shll2 r2
  shll2 r2
  shll r2
  add r5,r2
  shll2 r2
  shll2 r2
  shll r2
  add r6,r2
  mov.l #%(KEY)d,r3
  mov.l #0x100,r1
  mov #0,r7
fl:
  mov.w @r3+,r0
  extu.w r0,r0
  cmp/eq r2,r0
  bt fhit
  xor r2,r0
  shlr2 r0
  shlr2 r0
  shlr r0
  tst r0,r0
  bf fn
  mov #1,r7
fn:
  add #2,r1
  mov.l #0x3D2,r0
  cmp/hs r0,r1
  bf fl
  rts
  mov r7,r0
fhit:
  rts
  mov r1,r0
'''
# putw(r4 번호, r5 칸) · find(r4 c, r5 v, r6 t) → r0 번호 / 1 = 그 꼴로 시작하는 음절만 있음 / 0 없음  (r7·r1·r2·r3 씀)
COMB = '''
kcomb:
  sts.l pr,@-r15
  mov.l #find,r14
  mov.l #%(LPOS)d,r10
  mov.b @r10,r13
  mov #31,r5
  cmp/pz r13
  bf fresh
  mov r13,r0
  add r0,r0
  mov.w @(r0,r8),r1
  mov.l #%(LCODE)d,r2
  mov.w @r2,r3
  cmp/eq r1,r3
  bf fresh
  mov r13,r1
  add #2,r1
  cmp/eq r1,r11
  bt act
  mov #4,r1
  cmp/eq r1,r11
  bf fresh
  cmp/eq r1,r13
  bf fresh
act:
  mov.l #%(LKEY)d,r1
  mov.w @r1,r3
  extu.w r3,r3
  mov r3,r6
  mov #31,r1
  and r1,r6
  shlr2 r3
  shlr2 r3
  shlr r3
  mov r3,r5
  and r1,r5
  shlr2 r3
  shlr2 r3
  shlr r3
  mov r3,r4
  mov #19,r1
  cmp/hs r1,r12
  bt vow
  mov #31,r1
  cmp/eq r1,r5
  bt nsyl
  tst r6,r6
  bf cc
  mov.l #%(JOC)d,r1
  mov r12,r0
  mov.b @(r0,r1),r6
  tst r6,r6
  bt pend
  bra ccf
  nop
cc:
  mov.l #%(COMP)d,r1
  bsr look
  mov r6,r2
  tst r0,r0
  bt nsyl
  mov r0,r6
ccf:
  jsr @r14
  nop
  mov #1,r1
  cmp/hi r1,r0
  bt show
pend:
  mov.l #%(LCODE)d,r1
  mov.w @r1,r1
  extu.w r1,r1
  mov.l #0xFF,r2
  cmp/hi r2,r1
  bf kout
nsyl:
  mov #4,r1
  cmp/eq r1,r13
  bt kout
fresh:
  mov #19,r1
  cmp/hs r1,r12
  bt kout
  mov #4,r1
  cmp/hi r1,r11
  bt kout
  mov r11,r13
  mov r12,r4
  mov #31,r5
  mov #0,r6
  mov.l #%(JCODE)d,r1
  mov r12,r0
  mov.b @(r0,r1),r0
  extu.b r0,r0
  bra show
  nop
vow:
  add #-19,r12
  mov #31,r1
  cmp/eq r1,r5
  bf v2
  mov r12,r5
  bra try
  nop
v2:
  tst r6,r6
  bf split
  mov.l #%(VCOMP)d,r1
  bsr look
  mov r5,r2
  tst r0,r0
  bt kout
  mov r0,r5
try:
  jsr @r14
  nop
  tst r0,r0
  bt kout
  mov #1,r1
  cmp/hi r1,r0
  bt show
  mov.l #%(LCODE)d,r1
  mov.w @r1,r0
  extu.w r0,r0
  bra show
  nop
split:
  mov #2,r1
  cmp/gt r1,r13
  bt kout
  mov.l #%(SPLIT)d,r1
  mov r6,r0
  add r0,r0
  add r0,r1
  mov.b @r1+,r6
  mov.b @r1,r9
  jsr @r14
  nop
  mov #1,r1
  cmp/hi r1,r0
  bf kout
  mov.l r0,@-r15
  mov r9,r4
  mov r12,r5
  jsr @r14
  mov #0,r6
  mov.l @r15+,r2
  tst r0,r0
  bt kout
  mov #1,r1
  cmp/hi r1,r0
  bt sp1
  mov.l #%(JCODE)d,r1
  mov r9,r0
  mov.b @(r0,r1),r0
  extu.b r0,r0
sp1:
  mov r4,r9
  mov.l r5,@-r15
  mov.l r0,@-r15
  mov r2,r4
  mov.l #putw,r1
  jsr @r1
  mov r13,r5
  mov.l @r15+,r0
  mov.l @r15+,r5
  mov r9,r4
  add #2,r13
show:
  mov r4,r3
  shll2 r3
  shll2 r3
  shll r3
  add r5,r3
  shll2 r3
  shll2 r3
  shll r3
  add r6,r3
  mov.l #%(LKEY)d,r1
  mov.w r3,@r1
  mov.l #%(LCODE)d,r1
  mov.w r0,@r1
  mov.b r13,@r10
  mov r0,r4
  mov.l #putw,r1
  jsr @r1
  mov r13,r5
  add #2,r13
  mov #5,r1
  cmp/hi r1,r13
  bf sh2
  mov #4,r13
sh2:
  mov.l #0x06083F02,r1
  mov.w r13,@r1
kout:
  lds.l @r15+,pr
  rts
  nop
look:
  mov.b @r1+,r0
  cmp/pz r0
  bf lno
  cmp/eq r2,r0
  mov.b @r1+,r3
  bf lnx
  cmp/eq r12,r3
  bf lnx
  rts
  mov.b @r1,r0
lnx:
  bra look
  add #1,r1
lno:
  rts
  mov #0,r0
'''


def asm(text, base, sym):
    import re
    # @(disp,rN) 워드 저장은 r0 만 되므로 위 코드가 그 꼴을 지킨다. 다른 조각의 이름표는 숫자로
    for k, v in sym.items(): text = re.sub(r'#' + k + r'\b', '#%d' % v, text)
    return sh2asm.assemble(text, base)


def labels(text, base):
    out = {}; pc = base
    for l in text.split('\n'):
        l = l.strip()
        if not l: continue
        if l.endswith(':'): out[l[:-1]] = pc
        else: pc += 2
    return out


def patch(p):
    """p = P_SCS.BIN bytearray"""
    d, at = data(); cb = (TB + len(d) + 3) & ~3; c = COMB % at; lab = labels(c, cb); mt = MAIN % at; ml = labels(mt, FN); a = asm(c, cb, {k: ml[k] for k in ('putw', 'find')}); m = asm(mt, FN, {'kcomb': lab['kcomb']})
    print('이름 조합: 표', len(d), '· 조합 코드', len(a), '/', TBE - cb, '· 넣기 함수', len(m), '/', FNE - FN)
    assert len(m) <= FNE - FN and cb + len(a) <= TBE, '자리 넘침'
    p[0x34F92:0x3559E] = bytes(0x3559E - 0x34F92); p[TB - B0:TB - B0 + len(d)] = d; p[cb - B0:cb - B0 + len(a)] = a
    p[FN - B0:FNE - B0] = bytes(m).ljust(FNE - FN, b'\0')
    return at, lab


if __name__ == '__main__':
    # 흉내: 실제 바이트로 칸마다 눌러 보고 파이썬 기준 조합기와 비교
    import sh2sim as S, random; sys.stdout.reconfigure(encoding='utf-8')
    p = bytearray(open(os.path.join(ROOT, 'work', 'build_base', 'P_SCS.BIN'), 'rb').read())
    if p[0x34F92:0x34F96] == b'\x01\0\x01\x02': at, lab = patch(p)
    small, _, big, _ = N.tables(); rb = {s: c for c, s in big.items()}; C = N.grids()[2]; J = {c: small_c for small_c, c in small.items()}
    pre = {(ord(s) - 0xAC00) // 28 for s in rb}
    def syl(c, v, t): return chr(0xAC00 + (c * 21 + v) * 28 + t)
    class Pad:
        def __init__(s):
            s.m = S.Mem(); r = bytearray(0x100000); r[0xA0000:0xA0000 + len(p)] = p; s.m.map(0x06000000, r)
            for a in (0x0601C020, 0x060BA094): s.m.w16(a, 0x000B); s.m.w16(a + 2, 0x0009)
            for i in range(6): s.m.w16(0x06091A50 + 2 * i, 0x4FF)
            s.m.w16(0x06083F02, 0); s.steps = 0
        def press(s, kana, row, col, scroll=1):
            for o, v in ((0x54, kana), (0x4E, row), (0x4C, col), (0x56, scroll)): s.m.w16(0x0608CCC0 + o, v)
            c = S.CPU(s.m, FN, stack_top=0x0607F000); keep = {i: 0x11110000 + i for i in range(8, 15)}
            for i, v in keep.items(): c.r[i] = v
            c.pr = 0x0607FF00; c.run(0x0607FF00, 200000); assert all(c.r[i] & 0xFFFFFFFF == v for i, v in keep.items()) and c.r[15] == 0x0607F000, '레지스터'
        def jamo(s, j):
            for r, g in enumerate(GRID):
                if j in g: return s.press(1, r, g.index(j))
        def slots(s): return [s.m.r16(0x06091A50 + 2 * i) for i in range(6)]
        def text(s):
            o = ''; w = s.slots(); i = 0; bg = {c: x for c, x in big.items()}
            while i < 6:
                if w[i] in bg: assert i < 5 and w[i + 1] == w[i] + 1, [hex(x) for x in w]; o += bg[w[i]]; i += 2
                elif w[i] in small: o += small[w[i]]; i += 1
                else: assert w[i] == 0x4FF, [hex(x) for x in w]; i += 1
            return o
    def dec(name):
        o = ''
        cv = {c: a + b for a, b, c in ('ㅗㅏㅘ', 'ㅗㅐㅙ', 'ㅗㅣㅚ', 'ㅜㅓㅝ', 'ㅜㅔㅞ', 'ㅜㅣㅟ', 'ㅡㅣㅢ')}; ct = {c: a + b for a, b, c in ('ㄱㅅㄳ', 'ㄴㅈㄵ', 'ㄴㅎㄶ', 'ㄹㄱㄺ', 'ㄹㅁㄻ', 'ㄹㅂㄼ', 'ㄹㅅㄽ', 'ㅂㅅㅄ')}
        for s in name: k = ord(s) - 0xAC00; j = JONG[k % 28].strip(); o += CHO[k // 588] + (JUNG[k // 28 % 21]) + ct.get(j, j)
        return o, ''.join(cv.get(x, x) for x in o)
    want = sys.argv[1] if len(sys.argv) > 1 else '1234'
    # 1) 음절판 594칸 = 원래 표
    bad = 0
    for r in range(54 if '1' in want else 0):
        for c in range(11):
            q = Pad(); q.press(0, 0, c, r + 1); bad += q.slots()[0] != C[r * 11 + c]
    q = Pad(); q.press(0, 6, 3, 50); assert q.slots()[0] == C[(55 - 54) * 11 + 3]; print('음절판 594칸 어긋남', bad)
    # 2) 넣을 수 있는 모든 글자 하나씩 (이중모음 따로 누르기 포함)
    miss = [s for s in (rb if '2' in want else ()) if any((q := Pad(), [q.jamo(j) for j in keys]) and q.text() != s for keys in dec(s))]; print('360자 한 글자씩 어긋남', len(miss), ''.join(miss))
    # 3) 세 글자 이름: 받침 넘김·연속 조합
    random.seed(1); L = list(rb); n = bad = 0; ex = []
    names = ['하스피', '이종범', '선동열', '박찬호', '김민수', '정우성', '이승엽'] + [''.join(random.choice(L) for _ in range(random.choice((2, 3)))) for _ in range(1500)]
    if '3' not in want: names = []
    for nm in names:
        if any(s not in rb for s in nm): print('글꼴에 없음', nm, [s for s in nm if s not in rb]); continue
        q = Pad(); [q.jamo(j) for j in dec(nm)[0]]; n += 1
        if q.text() != nm: bad += 1; ex.append((nm, q.text()))
    print('이름', n, '어긋남', bad, ex[:25])
    # 4) 아무렇게나 눌러도 6칸 밖·다른 메모리를 안 건드림
    lo, hi = 0xA0000 + 0x34F94, 0xA0000 + 0x3559E
    for t in range(150 if '4' in want else 0):
        q = Pad(); b0 = bytes(q.m.regions[0][1])
        for _ in range(14):
            q.press(random.randrange(2), random.randrange(9), random.randrange(20 if random.random() < .7 else 11), random.randrange(1, 50))
            if random.random() < .2: q.m.w16(0x06083F02, random.randrange(6))
        b1 = q.m.regions[0][1]; ch = [i for i in range(0x100000) if b0[i] != b1[i]] if t < 25 else []
        ok = lambda i: 0x91A50 <= i < 0x91A5C or 0x83F00 <= i < 0x83F04 or 0x8CD0C <= i < 0x8CD18 or lo <= i < hi or 0x7E000 <= i < 0x7F000
        assert all(map(ok, ch)), [hex(i) for i in ch if not ok(i)]; assert q.m.r16(0x06083F02) <= 5
    print('마구 누르기 통과')
