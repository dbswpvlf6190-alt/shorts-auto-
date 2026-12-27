"""23번 '무료 점검표' 안내 화면(1920x1080)을 만들어 장면 그림 저장소에 넣는다. 먼저 _make.py, _make_web.py, _build23.py를 실행."""
import base64, hashlib, json, os, pathlib
from playwright.sync_api import sync_playwright
D = pathlib.Path(__file__).resolve().parent
OUT = pathlib.Path(os.path.expanduser('~/ShortsAutoRender/longform/23_집팔까기다릴까'))
meta = json.loads((D.parent / 'meta.json').read_text(encoding='utf-8'))
keys = [s['image_prompt'] for c in meta['chapters'] for s in c['scenes'] if s.get('image_prompt', '').startswith('checklist notice')]
uri = lambda b: 'data:image/png;base64,' + base64.b64encode(b).decode()
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    g = b.new_page(viewport={'width': 375, 'height': 760}, device_scale_factor=2)
    g.goto((OUT / '점검표_웹/index.html').as_uri())
    g.evaluate("A=['one',undefined,'high','yes','less','ok','ok'];i=7;result()"); g.wait_for_timeout(500)
    phone = uri(g.screenshot())
    font = (D.parents[3] / 'assets/fonts/BlackHanSans-Regular.ttf').as_uri()
    html = f"""<style>@font-face{{font-family:BH;src:url('{font}')}}*{{margin:0;box-sizing:border-box}}
body{{width:1920px;height:1080px;overflow:hidden;background:radial-gradient(circle at 68% 42%,#2b4470,#0d1626 62%);font-family:BH;color:#fff;position:relative}}
.t{{position:absolute;left:130px;top:255px}}h1{{font-weight:400;font-size:150px;line-height:1.12}}h1 b{{font-weight:400;color:#4bd58c}}
.p{{font-size:58px;line-height:1.35;margin-top:44px;color:#dfe7f5}}.k{{display:inline-block;background:#ffc93d;color:#1a1400;border-radius:16px;padding:12px 30px 16px;font-size:62px;margin-top:40px}}
.s{{position:absolute;left:965px;top:120px;width:560px;border-radius:10px;transform:rotate(-5deg);box-shadow:0 30px 70px #0009}}
.f{{position:absolute;left:1420px;top:105px;width:362px;border:13px solid #05080e;border-radius:52px;overflow:hidden;box-shadow:0 30px 80px #000c}}.f img{{width:100%;display:block}}</style>
<div class=t><h1>무료<br><b>점검표</b></h1><div class=p>폰에서 바로 답하고<br>종이로도 뽑으세요</div><div class=k>@@</div></div>
<img class=s src="{uri((OUT / '우리집_점검표.png').read_bytes())}"><div class=f><img src="{phone}"></div>"""
    for key in keys:  # early = 첫머리 예고, 나머지 = 마지막 안내
        early = 'early' in key
        h = html.replace('@@', '영상 끝에서 받아 가세요' if early else '설명란 맨 위 주소')
        dst = OUT / '_work/images' / ('art_' + hashlib.md5(key.encode('utf-8')).hexdigest()[:12] + '.png')
        tmp = OUT / '_work/chk/scene.html'; tmp.write_text('<!doctype html><meta charset=utf-8>' + h, encoding='utf-8')
        g = b.new_page(viewport={'width': 1920, 'height': 1080}); g.goto(tmp.as_uri()); g.wait_for_timeout(500)
        g.screenshot(path=str(dst)); print(dst.name, '첫머리' if early else '마지막')
    b.close()
