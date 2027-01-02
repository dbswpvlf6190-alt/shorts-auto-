"""썸네일 작업대 (2027-01-02). HTML 시안(.thumb 상자마다 id) → 1280×720 PNG + 품질 확인판.

  python scripts/thumb_studio.py --html input/longform/<편>/썸네일/시안.html --out <폴더> [--only A B] [--title "영상 제목"]

나오는 것: <id>.png(완성), <id>_글자없음.png, 확인판.jpg(원본·휴대폰 336/168/120px·흑백·글자 가림·흐림 1초 시험).
디자인 규칙은 docs/thumbnail/, 공통 모양은 assets/thumb/brand.css. 기존 thumb.png는 건드리지 않는다."""
import argparse, os, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont
if (sys.stdout.encoding or "").lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = os.path.join(BASE, "assets", "fonts", "NotoSansKR-VF.ttf")


def render(html, out, only):
    from playwright.sync_api import sync_playwright
    res, bad = [], []
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1280, "height": 720})
        pg.on("requestfailed", lambda r: bad.append(r.url[:120]))
        pg.goto("file:///" + os.path.abspath(html).replace("\\", "/"))
        pg.evaluate("document.fonts.ready")
        pg.wait_for_timeout(300)
        for i in pg.eval_on_selector_all(".thumb", "e=>e.map(x=>x.id)"):
            if only and i not in only:
                continue
            el = pg.locator("#" + i)
            # 글자가 화면 밖이나 재생 시간 표시 자리(오른쪽 아래 190×70)에 걸리는지 확인
            hit = el.evaluate("""e=>{const R=e.getBoundingClientRect();const o=[];e.querySelectorAll('.t').forEach(t=>{const r=t.getBoundingClientRect();
              const x=r.left-R.left,y=r.top-R.top,x2=r.right-R.left,y2=r.bottom-R.top;
              if(x<16||y<4||x2>1264||y2>716)o.push('가장자리: '+t.innerText.slice(0,14)+' '+[x,y,x2,y2].map(Math.round));
              if(x2>1090&&y2>650)o.push('재생시간 자리: '+t.innerText.slice(0,14)+' '+[x2,y2].map(Math.round))});return o}""")
            f = os.path.join(out, i + ".png"); el.screenshot(path=f)
            pg.evaluate("document.body.classList.add('notext')"); el.screenshot(path=os.path.join(out, i + "_글자없음.png")); pg.evaluate("document.body.classList.remove('notext')")
            print(i, Image.open(f).size, f"{os.path.getsize(f) // 1024}KB", hit or "자리 이상 없음"); res.append(i)
        b.close()
    if bad:
        print("못 불러온 파일:", bad)
    return res


def board(ids, out, title):
    f, g = ImageFont.truetype(FONT, 20), ImageFont.truetype(FONT, 15)
    rh = 250; im = Image.new("RGB", (1660, 40 + rh * len(ids)), (255, 255, 255)); d = ImageDraw.Draw(im)
    for x, t in ((10, "완성(축소)"), (420, "휴대폰 큰 칸 336"), (770, "옆 목록 168"), (950, "120"), (1085, "흑백"), (1275, "글자 가림"), (1465, "1초 시험(흐림)")):
        d.text((x, 8), t, font=f, fill=(0, 0, 0))
    for k, i in enumerate(ids):
        y = 40 + k * rh; a = Image.open(os.path.join(out, i + ".png")).convert("RGB"); n = Image.open(os.path.join(out, i + "_글자없음.png")).convert("RGB")
        sm = lambda q, w: q.resize((w, w * 9 // 16), Image.LANCZOS)
        im.paste(sm(a, 400), (10, y)); im.paste(sm(a, 336), (420, y)); im.paste(sm(a, 168), (770, y)); im.paste(sm(a, 120), (950, y))
        im.paste(sm(a, 180).convert("L").convert("RGB"), (1085, y)); im.paste(sm(n, 180), (1275, y)); im.paste(sm(a.filter(ImageFilter.GaussianBlur(9)), 180), (1465, y))
        d.text((420, y + 192), i, font=f, fill=(200, 0, 0)); d.text((470, y + 196), title, font=g, fill=(60, 60, 60))
    im.save(os.path.join(out, "확인판.jpg"), quality=90)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--html", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--only", nargs="*"); ap.add_argument("--title", default=""); a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True); r = render(a.html, a.out, a.only); board(r, a.out, a.title)
