"""유언장 무료 체크리스트 페이지 만들기: page.html → ~/ShortsAutoRender/free-will-check/(web/, 미리보기.html)
사용: python -X utf8 business/web/will-check/make.py
인터넷에 올리는 것은 사장님 허락 뒤에 web 폴더의 파일로만 한다. 미리보기.html은 검색에 안 잡히게 표시한다."""
import base64, os, pathlib, re, shutil, sys, urllib.parse, urllib.request
D = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(D.parents[2]))
from business.biz import core, store
p = core.product("free-will-checklist")
assert core.stage(p) == "승인됨", "체크리스트가 승인된 상태가 아니다"
O = pathlib.Path(os.path.expanduser("~/ShortsAutoRender/free-will-check")); W = O / "web"; W.mkdir(parents=True, exist_ok=True)
src = (D / "page.html").read_text(encoding="utf-8")
# 제목에 쓰는 글자만 담은 본명조(Noto Serif KR, OFL). 방문자가 구글에 접속하지 않게 파일로 함께 둔다
chars = "".join(sorted(set(re.findall(r"[가-힣]", src)))) + "印 ,.:?!0123456789"
u = "https://fonts.googleapis.com/css2?family=Noto+Serif+KR:wght@700&text=" + urllib.parse.quote(chars)
get = lambda x: urllib.request.urlopen(urllib.request.Request(x, headers={"User-Agent": "Mozilla/5.0 Chrome/120"}), timeout=30).read()
(W / "title.woff2").write_bytes(get(re.search(r"url\((https:[^)]+)\)", get(u).decode())[1]))
(W / "title-font-license.txt").write_text("Noto Serif KR - Copyright Google LLC / Adobe. SIL Open Font License 1.1 - https://openfontlicense.org\n", encoding="utf-8")
shutil.copy(store.private_dir() / "PDF" / "free-will-checklist.pdf", W / "checklist.pdf")
html = src.replace("/*FONT*/", "@font-face{font-family:S;src:url(title.woff2);font-display:swap}")
(W / "index.html").write_text(html.replace("<!--ROBOTS-->", ""), encoding="utf-8")
b = lambda f: base64.b64encode((W / f).read_bytes()).decode()
one = html.replace("<!--ROBOTS-->", '<meta name="robots" content="noindex">').replace("url(title.woff2)", f"url(data:font/woff2;base64,{b('title.woff2')})").replace('href="checklist.pdf"', f'href="data:application/pdf;base64,{b("checklist.pdf")}"')
(O / "유언장_다섯칸_미리보기.html").write_text(one, encoding="utf-8")
for f in [*W.iterdir(), *O.glob("*.html")]: print(f.name, f.stat().st_size // 1024, "KB")
