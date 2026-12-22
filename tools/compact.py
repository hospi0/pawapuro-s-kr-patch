# -*- coding: utf-8 -*-
"""번역 작업용 짧은 표기 — ｜=09 ¶=1A ＼=줄 @=이름 …=«{111e}・»묶음 하나당 ‥ · &=나 ~=어미(번역에서는 뺌) [n]=그 밖 명령 묶음"""
import re, os, csv, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHORT = {'09': '｜', '1a': '¶', '줄': '＼', '이름': '@', '나': '&'}
def load():
    return [l.rstrip('\n').split('\t')[:2] for l in open(os.path.join(ROOT, 'work', 'tsv', 'success.tsv'), encoding='utf-8')][1:]
def comp(t):
    """→ (짧은 글, [n] 목록)"""
    t = t.replace('{111e}・', '‥'); tk = []
    def f(m):
        ks = re.findall(r'\{([^}]*)\}', m[0]); out = ''; buf = ''
        def fl():
            nonlocal buf, out
            if buf: tk.append(buf); out += '[%d]' % len(tk); buf = ''
        for k in ks:
            if k in SHORT: fl(); out += SHORT[k]
            elif k.startswith('어미'): fl(); out += '~'
            else: buf += '{%s}' % k
        fl(); return out
    return re.sub(r'(?:\{[^}]*\})+', f, t), tk
if __name__ == '__main__':
    n = 0
    with open(os.path.join(ROOT, 'work', 'tsv', 'compact.txt'), 'w', encoding='utf-8', newline='\n') as o:
        for i, t in load(): o.write('%s %s\n' % (i[1:], comp(t)[0]))
