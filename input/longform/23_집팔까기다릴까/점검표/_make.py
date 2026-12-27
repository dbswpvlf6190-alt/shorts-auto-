"""점검표.html → PDF + 미리보기 PNG. 사용: python _make.py"""
import os, pathlib
from playwright.sync_api import sync_playwright
D = pathlib.Path(__file__).resolve().parent
OUT = pathlib.Path(os.path.expanduser('~/ShortsAutoRender/longform/23_집팔까기다릴까'))
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    pg = b.new_page(viewport={'width': 794, 'height': 1123}, device_scale_factor=2)
    pg.goto((D / '점검표.html').as_uri())
    pg.evaluate('document.fonts.ready')
    print('넘침', pg.evaluate('''() => { const m=document.querySelector("main"), k=[...m.children]; const used=k.reduce((s,e)=>s+e.getBoundingClientRect().height,0); return {main:m.clientHeight, used, bottom:document.querySelector("footer").getBoundingClientRect().bottom, wide:[...document.querySelectorAll(".q,.w,.a")].filter(e=>e.scrollWidth>e.clientWidth+1).length} }'''))
    pg.pdf(path=str(OUT / '우리집_점검표.pdf'), format='A4', print_background=True, prefer_css_page_size=True)
    pg.screenshot(path=str(OUT / '우리집_점검표.png'))
    b.close()
