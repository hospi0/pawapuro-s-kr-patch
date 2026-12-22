# -*- coding: utf-8 -*-
r"""실황 파워풀 프로야구 S 배포 묶음(쿼바디스 1 tools/make_dist.py 옮김) — dist/PawapuroS_KR_<VER>/ : 트랙 1 xdelta + xdelta.exe + readme.txt(CP949) + 한글패치_적용.bat(CP949)
  검증: 원본 트랙 → xdelta 적용 → md5 = 빌드 결과(work/T1_kr.bin) md5.   python tools/make_dist.py [--readme]"""
import hashlib, os, shutil, subprocess, sys, zipfile
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)

VER = 'v0.9'
XDELTA = r'C:\claude\utils\xdelta.exe'
ROMS = r'D:\hospi\My Documents\한글패치\SS\ss'
OUT = os.path.join(ROOT, 'work', 'T1_kr.bin')
NAME = 'PawapuroS_KR_' + VER
TITLE = '실황 파워풀 프로야구 S (Jikkyou Powerful Pro Yakyuu S, 세가 새턴 일본판) 한글 패치 ' + VER
DISCS = [(1, 3, (1,))]                           # (장, 트랙 수, 패치할 트랙)


def rom(n):
    return 'Jikkyou Powerful Pro Yakyuu S (Japan)'


def md5(p):
    h = hashlib.md5()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 22), b''):
            h.update(b)
    return h.hexdigest().upper()


HEAD = """{tracks}개의 트랙으로 이루어진 {rom} (Track {t}).bin 의
트랙 {t}번에 패치하시면 됩니다.

원본md5 : {o}
패치md5 : {d}

입니다.
"""

BODY = """

[ 적용 방법 ]

  1) 원본 트랙 파일을 이 폴더에 복사
{bins}
  2) 한글패치_적용.bat 실행 → 이름 끝에 [KR] 이 붙은 파일이 만들어집니다
  3) 만든 파일 이름을 원본 트랙 1 이름으로 바꿔 넣고, 트랙 2·3 과 cue 는 그대로 쓰세요
     (파일 크기는 원본과 같습니다)

  직접 적용:
    xdelta.exe -d -s "원본 트랙" "패치 파일" "결과 파일"
  (Delta Patcher 같은 xdelta3 GUI 도구로 적용해도 됩니다. 원본이 다르면 xdelta 가 적용을 거부합니다.)


[ 바뀌는 것 ]

  - 석세스 모드 대사 전부
  - 메뉴·제목·단추·설정 값·안내문·점수판 등 그림 글자
  - 경기 중 판정 글자(스트라이크·홈런·경기 종료 등)
  - 선수 이름 312명
  - 이름 입력판(한글, 석세스는 자음·모음 조합 입력)
  - 석세스에서 고른 자칭(나·이 몸·소인 등)이 대사에도 나옴
  - 저장·백업 안내


[ 이름 입력 ]

  - 석세스 선수 이름: «음절» 은 완성된 글자를 고르고, «조합» 은 자음과 모음을 차례로 누르면
    글자가 만들어집니다. 게임 글꼴에 든 360자만 만들 수 있습니다.
  - 리그의 이름 입력은 완성된 글자를 고르는 방식입니다.
  - 이전 판에서 저장한 선수 이름은 일부 글자가 다르게 보일 수 있습니다.


[ 알려진 점 ]

  - 패스워드 입력 글자는 원본(가나) 그대로입니다.
  - 스태프 롤의 이름·직함은 원문 그대로 두었습니다.
  - 음성은 원본(일본어) 그대로입니다.
  - 이상한 곳이 있으면 알려 주세요.
"""

BAT = r"""@echo off
chcp 949 >nul
set "XD=%~dp0xdelta.exe"
set DONE=0
{blocks}
if "%DONE%"=="0" (
  echo   [오류] 원본 트랙 파일을 이 폴더에 넣어 주세요 - readme 참고.
  pause & exit /b 1
)
echo   완료
pause
"""

BLOCK = r"""if exist "%~dp0{bin}" (
  "%XD%" -d -f -s "%~dp0{bin}" "%~dp0{patch}" "%~dp0{kbin}"
  if errorlevel 1 (
    echo   [오류] 트랙 {t} 패치 실패 - 원본이 다를 수 있습니다 - readme 의 원본md5 확인.
    pause & exit /b 1
  )
  echo   트랙 {t}: "{kbin}"
  set DONE=1
)
"""


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    d = os.path.join(ROOT, 'dist', NAME)
    only = '--readme' in sys.argv
    if not only:
        os.makedirs(d, exist_ok=True)
    heads, blocks, bins = [], [], []
    for n, tracks, pts in DISCS:
        for t in pts:
            b = '%s (Track %d).bin' % (rom(n), t)
            src = os.path.join(ROMS, rom(n), b); out = OUT
            patch = '%s_Track%d.xdelta' % (NAME, t); pp = os.path.join(d, patch)
            if not only: subprocess.run([XDELTA, '-e', '-A', '-9', '-f', '-s', src, out, pp], check=True)
            chk = os.path.join(d, '_check.bin')
            subprocess.run([XDELTA, '-d', '-f', '-s', src, pp, chk], check=True)
            o, want, got = md5(src), md5(out), md5(chk)
            os.remove(chk)
            assert got == want, ('패치 적용 결과가 빌드와 다름', n, t, got, want)
            heads.append(HEAD.format(tracks=tracks, rom=rom(n), t=t, o=o, d=want))
            kbin = '%s (Track %d) [KR].bin' % (rom(n), t)
            blocks.append(BLOCK.format(bin=b, patch=patch, kbin=kbin, n=n, t=t))
            bins.append('       "%s"' % b)
            print('%d장 트랙 %d 원본md5 %s → 패치md5 %s · %s %d B' % (n, t, o, want, patch, os.path.getsize(pp)))
    shutil.copy2(XDELTA, os.path.join(d, 'xdelta.exe'))
    readme = TITLE + '\n' + '=' * 60 + '\n\n' + '\n\n'.join(heads) + BODY.format(bins='\n'.join(bins))
    open(os.path.join(d, 'readme.txt'), 'wb').write(readme.replace('\n', '\r\n').encode('cp949'))
    open(os.path.join(d, '한글패치_적용.bat'), 'wb').write(BAT.format(blocks=''.join(blocks)).replace('\n', '\r\n').encode('cp949'))
    z = os.path.join(ROOT, 'dist', NAME + '.zip')
    with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as zf:
        for f in sorted(os.listdir(d)):
            zf.write(os.path.join(d, f), NAME + '/' + f)
    print('✅', d)
    for f in sorted(os.listdir(d)):
        print('  %-56s %12d' % (f, os.path.getsize(os.path.join(d, f))))
    print('  zip %s %d B · md5 %s' % (os.path.basename(z), os.path.getsize(z), md5(z)))


if __name__ == '__main__':
    main()
