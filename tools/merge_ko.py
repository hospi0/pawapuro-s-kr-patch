# -*- coding: utf-8 -*-
"""work/ko/b*.txt(짧은 표기 번역) → 검사 → work/tsv/success.tsv 번역 칸 채움. 오류가 하나라도 있으면 쓰지 않음"""
import os, re, sys, glob, json, unicodedata
from collections import Counter
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import compact as C, extract as X
sys.stdout.reconfigure(encoding='utf-8')
WIDTH = 15
PUNCT = r',.!?:;)\]}\'"~、。，．！？：；）］｝」』】〉》”’…‥・·～〜♪♥'

# 자칭 + 조사: &는(은/는) &가(이/가) &의 &를(을/를) 는 말끝 코드 17·0F·18·1F 를 자칭 표로 돌려 씀(tools/build.py jaching)
JOSA = {'&는': '{어미:です}', '&가': '{어미:か}', '&의': '{어미:だ}', '&를': '{어미:ぞ}'}

def squeeze(t):
    # [n] 은 명령 표시라 부호로 치지 않는다 (잠시 사설 글자로 바꿈)
    t = re.sub(r'\[(\d+)\]', lambda m: chr(0xE000 + int(m[1])), t)
    t = re.sub('([' + PUNCT + '])[ 　](?![ 　])', r'\1', t)
    return re.sub('[\ue000-\ue0ff]', lambda m: '[%d]' % (ord(m[0]) - 0xE000), t)

def expand(s, tk):
    s = re.sub(r'\.{2,}', lambda m: '‥' * len(m[0]), s)
    s = squeeze(s)
    s = s.replace('‥', '{111e}・')
    for a, b in JOSA.items(): s = s.replace(a, b)
    for a, b in C.SHORT.items(): s = s.replace(b, '{%s}' % a)
    return re.sub(r'\[(\d+)\]', lambda m: tk[int(m[1]) - 1], s)

def sig(s): return re.findall(r'\[\d+\]|[｜¶]', s)

def lines(page):
    """15칸 낱말 단위 줄바꿈 → 줄 목록 (이름 4칸, 끼우는 낱말 3칸 어림)"""
    out = []
    for seg in re.split('[＼／]', page):
        cur = ''
        seg = re.sub(r'\[\d+\]', '', seg).replace('@', '이름이름'); seg = re.sub('&[는가의를]', '자칭자칭은', seg).replace('&', '자칭자칭')
        for wd in re.findall(r'[^ ' + PUNCT + r']*[' + PUNCT + r']+| +|[^ ' + PUNCT + r']+', seg):
            if len(cur) + len(wd) <= WIDTH: cur += wd
            else:
                if wd.strip(): out.append(cur.rstrip()); cur = wd
        out.append(cur)
    return out

def main():
    ko = {}
    for f in sorted(glob.glob(os.path.join(ROOT, 'work', 'ko', 'b*.txt'))):
        for l in open(f, encoding='utf-8'):
            i, s = l.rstrip('\n').split(' ', 1); assert i not in ko, i; ko[i] = s
    err = []; warn = []; rows = []; chars = Counter()
    for i, t in C.load():
        k = i[1:]; src, tk = C.comp(t); s = ko.get(k)
        if s is None: err.append((k, '번역 없음')); continue
        if s == '∅': s = ''
        if sig(src) != sig(s): err.append((k, '토큰 다름', src, s))
        if src.count('@') != s.count('@'): err.append((k, '이름 수', src.count('@'), s.count('@')))
        if src.endswith('／') != s.endswith('／'): err.append((k, '끝 ／'))
        if re.search('[ぁ-んァ-ヶ一-龥々~]', s): err.append((k, '남은 원문', s))
        if re.search(r'@(은|는|이|가|을|를|과|와|야|아|로|이라|라)(?![가-힣])', s): warn.append((k, '이름 조사', re.search(r'.{0,8}@.{0,6}', s)[0]))
        for p in re.split('[｜¶]', squeeze(s)):
            for w in lines(p):
                if len(w) > WIDTH: warn.append((k, '한 낱말 15칸 넘음', w))
        full = expand(s, tk); chars.update(re.sub(r'\{[^}]*\}', '', full))
        rows.append((i, t, full))
    print('줄', len(rows), '오류', len(err), '경고', len(warn))
    for e in err[:40]: print(' !', *e)
    for e in warn[:40]: print(' ?', *e)
    han = [c for c in chars if '가' <= c <= '힣']; etc = [c for c in chars if not '가' <= c <= '힣']
    print('한글', len(han), '그 밖', len(etc), ''.join(sorted(etc)))
    a = max((len(lines(p)) for _, s in ko.items() for p in re.split('[｜¶]', s)), default=0); print('한 쪽 최대 줄', a)
    if err: sys.exit(1)
    with open(os.path.join(ROOT, 'work', 'tsv', 'success.tsv'), 'w', encoding='utf-8', newline='\n') as o:
        o.write('id\t원문\t번역\n'); [o.write('\t'.join(r) + '\n') for r in rows]
if __name__ == '__main__': main()
