# -*- coding: utf-8 -*-
"""이름 글자 배정 원고. 입력판 자리(왼쪽 9줄 → 오른쪽 9줄) 순서로 가나다"""
import os, struct
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); JP = os.path.join(ROOT, 'work', 'jp') + '/'
# 가나 160칸(반각 폭) 자리 → 이름에 흔한 음절
SMALL = ('가강건경고곽구국권규근금기길김나남노니다대덕도동두라란람래려련로루류리린림마만명모무문미민바박방배백범변병보봉부비빈'
         '사상서석선설성세소손송수숙순스승시식신심아안양어엄연열영예오옥완왕용우욱운웅원월유윤은을의이익인일임'
         '자장재전정제조종주준중지진차찬창채천철초최추충치카코크키타태토파표피필하한해허혁현형혜호홍화환황후훈휘희')
# 한자 360칸(전각 폭)에 더 넣을 음절: 위 160 + 이름 표에 나오는 글자 + 아래(앞에서부터 필요한 만큼)
MORE = ('각간갈감갑개거검겸계곤공관광교군궁균극기끝난날내냉년녹농눈늘능단달담당던데돈돌둘드들등디딘따또뚜락랑량레력령록론롤룡루륜률릉마막말망매맥맹메면모목몽묘물므믿밀반발밤버번벌별복본북분불브빛뽀산살삼삿새색생섬셀셋소솔쇼슈슬습실쌍씨악암앙애야약억언얼에여역염옆올와외요울위으음응자작잔잠적점접좌죄즈증직짐집짱쪽참책처척청체총춘출취츠칠침캐커컵케켄켓코콘쿠쿨큰클킬킹탁탄탑택터테텐톱통투튼트티틴팀팔패퍼펀페펭평포폭풍퓨프플핀하학함합항핵향헌헤협혼홀활회획효흑흥힐힘')
FREE = 0x4FF
# 조합 입력용: 드문 음절 자리를 기본 음절로 제자리 맞바꿈(다른 글자의 번호는 그대로)
SWAP = dict(zip('갑눈늘던릉락몽쌍옆적짱쪽녹끝망통' '거검각냉롤억음삿탑탄테텐톱탁', '과누느더르료며싸워저짜쪼녀끄머퍼' '견결걸녕례엽율섭함학향효흐편'))
JAMO19 = 'ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ'


def u16(f, o, n): return struct.unpack_from('>%dH' % n, open(JP + f, 'rb').read(), o)
def grids():
    """→ 석세스 입력판 20×9 번호, 리그 입력판 20×9 번호, 한자판 11×54 번호, 한자 순번 → 그림 조각 번호"""
    b = open(JP + 'P_SEL.BIN', 'rb').read()[0x4B998:0x4B998 + 175] + b"\xa5" * 5   # 마지막 5칸 = 입력 OK 단추
    return u16('P_SCS.BIN', 0x35436, 180), list(b), u16('P_SCS.BIN', 0x34F92, 594), u16('P_SCS.BIN', 0x34CC0, 361)
def order(g, lim):
    """왼쪽 10칸 9줄 → 오른쪽 10칸 9줄 순서의 (자리, 번호)"""
    return [(r * 20 + h + c, g[r * 20 + h + c]) for h in (0, 10) for r in range(9) for c in range(10) if g[r * 20 + h + c] < lim]
def tables():
    import roster
    A, B, C, T = grids(); a = order(A, 0xA0); b = order(B, 0xA0)
    assert len(a) == len(b) == len(SMALL) == len(set(SMALL)) == 160 and [p for p, _ in a] == [p for p, _ in b], (len(a), len(b), len(SMALL), len(set(SMALL)))
    small = {n: c for (_, n), c in zip(a, SMALL)}; leg = {n: c for (_, n), c in zip(b, SMALL)}
    names = [r[3] for r in roster.rows()]
    need = set(SMALL) | {c for n in names if len(n) <= 3 and '.' not in n for c in n}
    cells = [n for n in C if n != FREE]; assert len(cells) == len(set(cells)) == 360
    big = list(dict.fromkeys(sorted(need) + list(MORE)))[:360]; assert len(big) == 360, len(big)
    big = dict(zip(cells, sorted(big))); assert set(SWAP) <= set(big.values()) - need and not set(SWAP.values()) & set(big.values()), (set(SWAP) - set(big.values()), set(SWAP.values()) & set(big.values()))
    big = {c: SWAP.get(s, s) for c, s in big.items()}
    # 가나 자리 가운데 긴 이름(5·6자)이 안 쓰는 칸 19개 = 홀자음(조합 도중 보이는 글자)
    use = {c for n in names if len(n) >= 5 and '.' not in n for c in n}; spare = [c for c, s in small.items() if s not in use][-19:]
    for c, j in zip(spare, JAMO19): small[c] = j
    return small, leg, big, names
