# -*- coding: utf-8 -*-
"""석세스 글꼴 ROGO.BIN (P_SCS 0x060C2938 디스어셈블로 확정, 2026-12-22)
  글자 = 64 B = 16행 × 4 B. 행 4바이트 b0 b1 b2 b3 → (b1 b0 b3 b2) 를 32비트로 읽고 위에서부터 2비트씩 = 화소 x=0..15.
  값 0 투명 · 1 채움 · 2 테두리 (VDP1 니블로 그대로 씀)."""
import os, struct
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def row_word(b):
    return (b[1] << 24) | (b[0] << 16) | (b[3] << 8) | b[2]


def glyph(d, g):
    out = []
    for y in range(16):
        r = row_word(d[g * 64 + y * 4: g * 64 + y * 4 + 4])
        out.append([(r >> (30 - 2 * x)) & 3 for x in range(16)])
    return out


def encode(px):
    b = bytearray()
    for row in px:
        r = 0
        for x, v in enumerate(row): r |= (v & 3) << (30 - 2 * x)
        b += bytes([(r >> 16) & 0xFF, r >> 24, r & 0xFF, (r >> 8) & 0xFF])
    return bytes(b)


if __name__ == '__main__':
    from PIL import Image
    d = open(os.path.join(ROOT, 'work', 'jp', 'ROGO.BIN'), 'rb').read(); n = len(d) // 64
    assert all(encode(glyph(d, g)) == d[g * 64:(g + 1) * 64] for g in range(n)), '왕복 불일치'
    cols = 40; im = Image.new('RGB', (cols * 17, ((n + cols - 1) // cols) * 17), (30, 30, 60))
    for g in range(n):
        for y, row in enumerate(glyph(d, g)):
            for x, v in enumerate(row):
                if v: im.putpixel((g % cols * 17 + x, g // cols * 17 + y), [(0, 0, 0), (255, 255, 255), (60, 60, 60), (255, 0, 0)][v])
    im.resize((im.width * 2, im.height * 2), 0).save(os.path.join(ROOT, 'work', 'rogo_font.png'))
    print('글자', n, '왕복 ✅ -> work/rogo_font.png')
