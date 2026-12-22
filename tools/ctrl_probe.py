# -*- coding: utf-8 -*-
"""석세스 대사 제어 코드(0x00~0x7F) 처리 함수를 SH-2 흉내기로 실행해 «인자 길이·점프» 를 잰다 (2026-12-22)
  램 = 스테이트 40. 문장 포인터 = *(0x060E3B88). 해석 함수 0x060B30E8(R4 = 코드)."""
import os, sys, struct, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import sh2sim as S

M40 = os.path.join(ROOT, 'work', 'mem40')
TP = 0x060E3B88; FBASE = 0x00261808


class Mem(S.Mem):
    def _find(self, addr):
        a = addr & 0x1FFFFFFF if (addr >> 28) == 2 else addr
        for base, buf in self.regions:
            if base <= a < base + len(buf):
                return buf, a - base
        if not hasattr(self, 'junk'): self.junk = bytearray(16)
        self.touched = getattr(self, 'touched', set()); self.touched.add(addr & 0xFFFFF000)
        self.junk[:] = bytes(16)
        return self.junk, 0


def fresh():
    m = Mem()
    m.map(0x06000000, open(os.path.join(M40, 'WorkRAMH_swap.bin'), 'rb').read())
    m.map(0x00200000, open(os.path.join(M40, 'WorkRAML_swap.bin'), 'rb').read())
    m.map(0x05C00000, open(os.path.join(M40, 'VDP1_VRAM_swap.bin'), 'rb').read())
    return m


def probe(code, args, at=FBASE + 0x4000):
    m = fresh()
    for i, b in enumerate([code] + args): m.w8(at + i, b)
    m.w32(TP, at)
    sent = 0x06000F00
    c = S.CPU(m, 0x060B30E8, {4: code}); c.pr = sent; c.r[15] = 0x060FFF00
    try:
        n = c.run(sent, 300000); err = None
    except Exception as e:
        n = None; err = str(e)[:60]
    return m.r32(TP) - at, err, n


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    res = {}
    A = [0x34, 0x12, 0x00, 0x56, 0x34, 0x00, 0x78, 0x56, 0x00, 0x11, 0x22, 0x33]
    for c in range(0x80):
        adv, err, n = probe(c, A)
        res[c] = (adv, err)
        print('%02X 이동 %s %s' % (c, hex(adv) if adv < 0x100000 else hex(adv & 0xFFFFFFFF), err or ''))
    json.dump(res, open(os.path.join(ROOT, 'work', 'ctrl_probe.json'), 'w'))
