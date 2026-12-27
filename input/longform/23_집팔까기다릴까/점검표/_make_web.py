"""폰페이지.html → 렌더 폴더 점검표_웹/(index.html, title.ttf, checklist.pdf). 먼저 _make.py로 PDF를 만든다."""
import base64, os, pathlib, shutil
D = pathlib.Path(__file__).resolve().parent
OUT = pathlib.Path(os.path.expanduser('~/ShortsAutoRender/longform/23_집팔까기다릴까'))
W = OUT / '점검표_웹'; W.mkdir(exist_ok=True)
F = D.parents[3] / 'assets/fonts'
css = "@font-face{font-family:BH;src:url(title.ttf);font-display:swap}"
(W / 'index.html').write_text((D / '폰페이지.html').read_text(encoding='utf-8').replace('/*FONT*/', css), encoding='utf-8')
shutil.copy(F / 'BlackHanSans-Regular.ttf', W / 'title.ttf')
shutil.copy(F / 'OFL-BlackHanSans.txt', W / 'title-font-license.txt')
shutil.copy(OUT / '우리집_점검표.pdf', W / 'checklist.pdf')
# 폰에서 미리 보는 한 파일짜리(글꼴·PDF를 안에 넣음). 공개용은 위 폴더를 쓴다
b64 = lambda f: base64.b64encode((W / f).read_bytes()).decode()
one = (W / 'index.html').read_text(encoding='utf-8').replace('url(title.ttf)', 'url(data:font/ttf;base64,' + b64('title.ttf') + ')').replace('href="checklist.pdf"', 'href="data:application/pdf;base64,' + b64('checklist.pdf') + '"')
(OUT / '우리집_점검표_미리보기.html').write_text(one, encoding='utf-8')
for f in W.iterdir(): print(f.name, f.stat().st_size // 1024, 'KB')
