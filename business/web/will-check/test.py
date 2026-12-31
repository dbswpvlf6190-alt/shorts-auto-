"""페이지 검사: 답 조합 전부의 결과, 폭 320·375에서 옆 넘침, 화면 캡처. 사용: python -X utf8 test.py"""
import itertools, os, pathlib
from playwright.sync_api import sync_playwright
O = pathlib.Path(os.path.expanduser("~/ShortsAutoRender/free-will-check")); S = O / "shots"; S.mkdir(exist_ok=True)
N = ["내용", "날짜", "주소", "이름", "도장"]
def want(a):
    r = [N[k] for k in range(5) if a[k] == "r"]; y = [N[k] for k in range(5) if a[k] in "ye"]
    return "빈칸이 보여요: " + ", ".join(r) if r else "다시 볼 칸이 있어요: " + ", ".join(y) if y else "다섯 칸이 다 있어요"
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome"); errs = []
    pg = b.new_page(viewport={"width": 375, "height": 812}, device_scale_factor=2)
    pg.on("pageerror", lambda e: errs.append(str(e))); pg.on("console", lambda m: m.type == "error" and errs.append(m.text))
    over = lambda: pg.evaluate("document.documentElement.scrollWidth>innerWidth")
    pg.goto((O / "web/index.html").as_uri())
    combos = list(itertools.product("gry", "gry", "grey", "gry", "gry"))
    got = pg.evaluate("cs=>['me','fam'].map(w=>cs.map(c=>{who=w;A=c.slice();result();const x=document.body.innerText;return [app.querySelector('h2').innerText,/undefined|null|NaN/.test(x),document.documentElement.scrollWidth>innerWidth,app.querySelectorAll('.box').length]}))", [list(c) for c in combos])
    bad = [(c, g) for w in got for c, g in zip(combos, w) if g[0] != want(c) or g[1] or g[2] or g[3] != sum(x != "g" for x in c)]
    print("조합", len(combos) * 2, "틀림", len(bad), bad[:2])
    def run(name, who, ans, w=375):
        pg.set_viewport_size({"width": w, "height": 812}); pg.reload(); pg.wait_for_timeout(200)
        def snap(k): pg.wait_for_timeout(650); assert not over(), (name, k); pg.screenshot(path=str(S / f"{name}_{k}.png"), full_page=True)
        snap("0"); pg.click(f"[data-w={who}]")
        for k, v in enumerate(ans): snap(k + 1); pg.click(f"[data-v={v}]"); pg.wait_for_timeout(700)
        snap("r"); print(name, "|", pg.locator("h2").first.inner_text(), "|", pg.locator(".box h3").all_inner_texts())
    run("me", "me", "ggrgr"); run("ok", "me", "ggggg"); run("fam", "fam", "gregg", 320); run("new", "new", "", 320)
    pg.click("#re"); print("처음", pg.locator("h1").count(), "| 오류", errs); b.close()
