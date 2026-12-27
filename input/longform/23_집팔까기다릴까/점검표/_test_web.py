"""폰페이지 검사: 모든 답 조합의 결과, 화면 폭 320·375에서 옆으로 넘침, 화면 캡처. 사용: python _test_web.py"""
import itertools, os, pathlib
from playwright.sync_api import sync_playwright
W = pathlib.Path(os.path.expanduser('~/ShortsAutoRender/longform/23_집팔까기다릴까/점검표_웹'))
S = W.parent / '_work/chk'
def want(a):
    many, q2, q3, q4, q5, q6, q7 = a[0] == 'many', a[1], a[2], a[3], a[4], a[5], a[6]
    r2 = many and q2 in ('move', 'reg'); y2 = many and q2 == 'idk'
    g5 = q5 == 'ten' or q3 == 'low'; y5 = not g5 and 'idk' in (q3, q5); r5 = not g5 and not y5
    t = []
    if q4 == 'no': t.append('wait')
    if r2 or r5: t.append('clock')
    if y2 or q4 == 'idk' or y5: t.append('check')
    if q6 == 'edge' or q7 == 'no': t.append('order')
    if many and not r2: t.append('which')
    if not many and q4 == 'yes' and g5: t.append('calm')
    return t
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome'); errs = []
    pg = b.new_page(viewport={'width': 375, 'height': 812}, device_scale_factor=2)
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: m.type == 'error' and errs.append(m.text))
    pg.goto((W / 'index.html').as_uri())
    combos = [list(c) for c in itertools.product(['one', 'many'], ['move', 'reg', 'none', 'idk'], ['low', 'high', 'idk'], ['yes', 'no', 'idk'], ['ten', 'less', 'idk'], ['edge', 'ok', 'idk'], ['ok', 'no']) if c[0] == 'many' or c[1] == 'none']
    got = pg.evaluate("cs=>cs.map(c=>{const a=c.slice();if(a[0]==='one')a[1]=undefined;A=a;i=7;result();const x=document.body.innerText;return [types(a),/undefined|null|NaN/.test(x),document.documentElement.scrollWidth>innerWidth]})", combos)
    print('조합', len(combos), '틀림', sum(g[0] != want(c) for g, c in zip(got, combos)), '빈 결과', sum(not g[0] for g in got), '이상한 글자', sum(g[1] for g in got), '옆 넘침', sum(g[2] for g in got))
    def run(ans, name, date=None, w=375):
        pg.set_viewport_size({'width': w, 'height': 812}); pg.reload(); shots = []
        def snap(k): 
            pg.wait_for_timeout(260); assert not pg.evaluate('document.documentElement.scrollWidth>innerWidth'), (name, k)
            pg.screenshot(path=str(S / f'web_{name}_{k}.png'), full_page=True)
        snap('0'); pg.click('#s')
        for k, v in enumerate(ans):
            if v is None: continue
            if k == 3 and date: pg.fill('#d', date)
            snap(str(k + 1)); pg.click(f'[data-v={v}]'); pg.wait_for_timeout(330)
        snap('r'); print(name, pg.locator('h2').first.inner_text(), '|', pg.locator('.card h3').all_inner_texts())
    run(['one', None, 'low', 'no', 'less', 'ok', 'ok'], '신혼', '2025-04-20')
    run(['one', None, 'high', 'yes', 'less', 'idk', 'no'], '서울15억')
    run(['many', 'move', 'idk', 'idk', 'idk', 'edge', 'no'], '복잡', w=320)
    pg.click('#b'); pg.wait_for_timeout(300); print('뒤로', pg.locator('.num').inner_text(), pg.locator('.opt.on').count())
    print('오류', errs); b.close()
