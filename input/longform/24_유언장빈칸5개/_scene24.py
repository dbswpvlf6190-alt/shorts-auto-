"""24번 '무료 체크리스트' 안내 화면(1920x1080)을 만들어 장면 그림 저장소에 넣는다(AI 그림 아님).
글은 사장님이 승인한 자료(business/content/free-will-checklist.md)의 항목 그대로. 먼저 _build24.py를 실행."""
import hashlib, json, os, pathlib, re, html
from playwright.sync_api import sync_playwright
D = pathlib.Path(__file__).resolve().parent
R = D.parents[2]
OUT = pathlib.Path(os.path.expanduser('~/ShortsAutoRender/longform/24_유언장빈칸5개'))
meta = json.loads((D / 'meta.json').read_text(encoding='utf-8'))
keys = [s['image_prompt'] for c in meta['chapters'] for s in c['scenes'] if s.get('image_prompt', '').startswith('will checklist notice')]
md = (R / 'business/content/free-will-checklist.md').read_text(encoding='utf-8')
rich = lambda t: re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', html.escape(t))
part = lambda h: ''.join(f'<li><i></i><span>{rich(x)}</span></li>' for x in re.findall(r'^- \[ \] (.+)$', md[md.index(h):].split('\n## ')[0], re.M))
font = (R / 'assets/fonts/BlackHanSans-Regular.ttf').as_uri()
sans = (R / 'assets/fonts/NotoSansKR-VF.ttf').as_uri()
page = f"""<!doctype html><meta charset=utf-8><style>@font-face{{font-family:BH;src:url('{font}')}}@font-face{{font-family:NS;src:url('{sans}');font-weight:100 900}}*{{margin:0;box-sizing:border-box}}
body{{width:1920px;height:1080px;overflow:hidden;background:radial-gradient(circle at 68% 42%,#4a3322,#140e0a 64%);font-family:BH;color:#fff;position:relative}}
.t{{position:absolute;left:130px;top:255px}}h1{{font-weight:400;font-size:140px;line-height:1.12}}h1 b{{font-weight:400;color:#ffc93d}}
.p{{font-size:56px;line-height:1.35;margin-top:44px;color:#f3e8d8}}.k{{display:inline-block;background:#ffc93d;color:#1a1400;border-radius:16px;padding:12px 30px 16px;font-size:60px;margin-top:40px}}
.s{{position:absolute;left:1010px;top:96px;width:740px;height:900px;background:#fbf6ea;color:#2a2622;border-radius:10px;transform:rotate(-3deg);box-shadow:0 30px 70px #000a;padding:46px 50px;font-family:NS;overflow:hidden}}
.s h2{{font:400 46px BH;margin-bottom:20px}}.s h3{{font:800 27px NS;color:#a3312a;margin:20px 0 10px}}li{{list-style:none;display:flex;gap:16px;font-size:24px;line-height:1.42;margin-bottom:11px}}li i{{flex:0 0 28px;height:28px;border:3px solid #a3312a;border-radius:6px;margin-top:3px}}</style>
<div class=t><h1>무료<br><b>체크리스트</b></h1><div class=p>유언장 쓰기 전에<br>한 장으로 맞춰 보세요</div><div class=k>@@</div></div>
<div class=s><h2>유언장 작성 전 체크리스트</h2><h3>다섯 칸 확인</h3><ul>{part('## 다섯 칸 확인')}</ul><h3>다 쓴 뒤에 볼 것</h3><ul>{part('## 다 쓴 뒤에 볼 것')}</ul></div>"""
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    tmp = OUT / '_work/scene24.html'
    for key in keys:
        dst = OUT / '_work/images' / ('art_' + hashlib.md5(key.encode('utf-8')).hexdigest()[:12] + '.png')
        tmp.write_text(page.replace('@@', '영상 끝에서 받아 가세요' if 'early' in key else '설명란 맨 위 주소'), encoding='utf-8')
        g = b.new_page(viewport={'width': 1920, 'height': 1080}); g.goto(tmp.as_uri()); g.wait_for_timeout(500)
        g.screenshot(path=str(dst)); print(dst)
    b.close()
