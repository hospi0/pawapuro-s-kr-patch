# -*- coding: utf-8 -*-
"""CP_GAME1.OPD = SS_GAME1.OPD 의 압축본. 고친 SS_ 를 다시 압축해 넣는다(파일 크기 그대로)"""
import os, struct
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
import sys; sys.path.insert(0, 'tools')
import lz, lzpack
J, B = 'work/jp/', 'work/build/'
def stretch(q, extra):
    """압축 명령을 덜 묶어 정확히 extra 바이트 늘린다(파일 끝 = 압축 끝이 되게)"""
    out = bytearray(); p = 0
    while p < len(q):
        c = q[p]
        if 0x80 <= c < 0xC0:
            n = c & 0x3F; t = q[p + 1:p + 1 + n]; p += 1 + n; k = min(n - 1, extra); extra -= k      # 앞 k 개는 하나씩
            for i in range(k): out += bytes([0x81, t[i]])
            out += bytes([0x80 | (n - k)]) + t[k:]
        elif c < 0x80 or c < 0xE0 or c == 0xFF: out += q[p:p + 2]; p += 2
        else: out.append(c); p += 1
    assert extra == 0, extra; return bytes(out)
for f in sorted(os.listdir(J)):
    if not f.startswith('CP_') or not os.path.exists(B + 'SS_' + f[3:]): continue
    old = open(J + f, 'rb').read(); new = open(B + 'SS_' + f[3:], 'rb').read(); src = open(J + 'SS_' + f[3:], 'rb').read()
    n = struct.unpack_from('<I', old)[0]; q = lzpack.pack(new); assert n == len(old) and len(q) + 4 <= n, (len(q), n, len(old))   # 머리 = 머리 포함 압축 크기 = 파일 크기
    m = len(q) + 4; q = stretch(q, n - m); out = struct.pack('<I', len(q) + 4) + q; out += bytes(len(old) - len(out)); assert len(out) == len(old)
    open(B + f, 'wb').write(out); assert lz.unpack(out, 4, len(q) + 4)[0] == new; print(f, '압축', n, '→', m, '→ 늘려 맞춤', len(q) + 4)
