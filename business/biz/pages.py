"""상품별 판매 페이지. 인터넷에 올리지 않는다. 내 컴퓨터 output/business/site 에만 만든다.

preview = 사장님이 보는 미리보기(전 상품, '준비 중' 표시). public = 공개해도 되는 상품만 골라 담은 폴더."""
import html, shutil, time
from . import core, render, store

E = html.escape
CSS = """:root{--ink:#1f2a37;--sub:#5a6573;--line:#e2e5ea;--paper:#f6f4ef;--red:#a4262c}*{box-sizing:border-box}body{margin:0;font:400 17px/1.75 "Pretendard","Noto Sans KR","Apple SD Gothic Neo","Malgun Gothic",sans-serif;color:var(--ink);background:#fff;word-break:keep-all;overflow-wrap:anywhere}
.w{max-width:680px;margin:0 auto;padding:0 20px}header{border-bottom:1px solid var(--line);padding:14px 0;font-weight:800}header a{color:inherit;text-decoration:none}h1{font-size:30px;line-height:1.35;margin:26px 0 10px}h2{font-size:21px;margin:44px 0 12px}p{margin:0 0 14px}ul,ol{padding-left:22px;margin:0}li{margin-bottom:7px}
.lead{font-size:18px;color:var(--sub)}.pics{display:flex;gap:12px;overflow-x:auto;padding:22px 0 6px;scroll-snap-type:x mandatory}.pics img{height:380px;width:auto;border:1px solid var(--line);scroll-snap-align:start;background:#fff}.cap{font-size:14px;color:var(--sub)}
.buy{background:var(--paper);padding:20px;margin:22px 0}.price{font-size:27px;font-weight:800;margin:0 0 12px}.btn{display:block;text-align:center;background:var(--red);color:#fff;font-weight:800;padding:15px;border-radius:6px;text-decoration:none;font-size:18px}.btn.off{background:#c9ced6;color:#4b5563}
.note{font-size:15px;color:var(--sub)}.src{font-size:15px}.src a{color:#2b5a9b;word-break:break-all}.bar{background:var(--red);color:#fff;font-size:14px;padding:8px 20px;text-align:center}footer{border-top:1px solid var(--line);margin-top:54px;padding:20px 0 50px;font-size:14px;color:var(--sub)}
.card{display:block;border:1px solid var(--line);padding:18px;margin-bottom:12px;color:inherit;text-decoration:none}.card b{display:block;font-size:18px}.tag{font-size:14px;color:var(--red);font-weight:700}a:focus-visible{outline:3px solid #2b5a9b;outline-offset:2px}"""

REFUND = ["결제 후 파일을 내려받기 전이라면, 결제한 날부터 7일 안에 전액 환불받을 수 있습니다.",
          "디지털 자료는 내려받기가 시작되면 단순히 마음이 바뀐 이유로는 환불이 제한됩니다. 그래서 결제 전에 위의 미리보기를 제공합니다.",
          "내용이 이 페이지의 설명과 다르거나 파일을 열 수 없으면, 받은 날부터 3개월 안, 그 사실을 안 날부터 30일 안에 환불받을 수 있습니다.",
          "환불은 신청이 확인된 날부터 3영업일 안에 처리합니다. 같은 자료의 새 파일이 필요하면 다시 받을 수 있게 해 드립니다."]


def seller_line():
    s = core.seller()
    return " · ".join(f"{v} {E(str(s[k]))}" if s.get(k) else f"{v} [입력 필요]" for k, v in core.SELLER.items())


def shell(title, body, live):
    bar = "" if live else '<div class="bar">미리보기 · 아직 판매하지 않습니다</div>'
    robots = "" if live else '<meta name="robots" content="noindex,nofollow">'
    return (f'<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">{robots}<title>{E(title)} | 도장찍기전에</title>'
            f'<style>{CSS}</style></head><body>{bar}<header><div class="w"><a href="../index.html">도장찍기전에</a></div></header><main class="w">{body}</main><footer><div class="w">{seller_line()}<br>{render.NOTICE}</div></footer></body></html>')


def price(p):
    return "무료" if not p["price"] else f"{p['price']:,}원"


def cta(p, live):
    if not live:
        return '<span class="btn off">준비 중입니다</span>'
    return '<a class="btn" href="file.pdf" download>PDF 받기</a>' if p["tier"] == "무료" else f'<a class="btn" href="/buy.html?p={p["id"]}">구매하기</a>'


def page(p, live, pics, pages=0):
    li = lambda xs: "<ul>" + "".join(f"<li>{E(x)}</li>" for x in xs) + "</ul>"
    gal = "".join(f'<img src="{n}" alt="{E(p["name"])} 미리보기 {i}쪽">' for i, n in enumerate(pics, 1)) or '<p class="note">미리보기 그림은 PDF를 만들면 나옵니다.</p>'
    paid = p["tier"] != "무료"
    # 내용 순서: 무엇인지 → 미리보기 → 가격 → 자세한 것
    b = [f'<h1>{E(p["name"])}</h1><p class="lead">{E(p["description"])}</p><div class="pics" tabindex="0" aria-label="미리보기">{gal}</div><p class="cap">실제 자료의 일부입니다</p>',
         f'<div class="buy"><p class="price">{price(p)}</p>{cta(p, live)}</div>',
         f'<h2>받는 자료</h2>{li([f"{p["name"]} PDF 1개" + (f" ({pages}쪽)" if pages else ""), "폰에서 읽기 좋은 크기"])}',
         f'<h2>이런 분께 맞습니다</h2><p>{E(p["audience"])}</p><p>{E(p["need"])}</p>', f'<h2>차례</h2><ol>{"".join(f"<li>{E(x)}</li>" for x in p["toc"])}</ol>',
         '<h2>받기 전에 알아 두세요</h2>' + li(["직접 만나거나 전화로 하는 법률상담은 들어 있지 않습니다.", "내 사건이 어떻게 될지 판단해 드리는 자료가 아닙니다.", "법과 판결은 바뀔 수 있어 자료에 기준 날짜를 적어 둡니다."] + (["미성년자가 부모님 등 법정대리인의 동의 없이 결제하면 취소할 수 있습니다."] if paid else []))]
    if paid:
        b.append(f"<h2>환불과 교환</h2>{li(REFUND)}")
    b.append(f'<h2>법률정보 안내</h2><p>{render.NOTICE}</p>')
    b.append(render.sources_html(p).split("<h3>안내</h3>")[0].replace("<h2>출처</h2>", "<h2>출처와 참고자료</h2>") + "</div>")
    return shell(p["name"], "".join(b), live)


def build(public=False):
    """public=True 면 공개 조건을 모두 채운 상품만 담는다. 하나도 없으면 빈 목록을 돌려준다."""
    root = store.OUT / ("public" if public else "site"); st = store.load("state", {}); made = []
    if root.exists() and (root / ".made_by_biz").exists():
        for n in range(6):  # 이 도구가 만든 폴더만 지운다. 윈도우가 방금 만든 파일을 잡고 있으면 잠깐 뒤 다시
            try:
                shutil.rmtree(root); break
            except OSError:
                if n == 5: raise
                time.sleep(.5)
    root.mkdir(parents=True, exist_ok=True); (root / ".made_by_biz").write_text("", encoding="utf-8")
    for p in core.products():
        if p["stage"] == "공개 중": continue
        why = core.can_publish(p, st)
        if public and why: continue
        d = root / p["id"]; d.mkdir(exist_ok=True); pics = []
        for f in sorted((store.OUT / "preview" / p["id"]).glob("*.png")):
            shutil.copy(f, d / f.name); pics.append(f.name)
        if public and p["tier"] == "무료": shutil.copy(core.pdf_path(p["id"]), d / "file.pdf")  # 유료 PDF는 페이지 폴더에 절대 넣지 않는다
        (d / "index.html").write_text(page(p, not why, pics, (st.get(p["id"], {}).get("pdf") or {}).get("pages", 0)), encoding="utf-8"); made.append(p["id"])
    cards = "".join(f'<a class="card" href="{p["id"]}/index.html"><span class="tag">{price(p)}</span><b>{E(p["name"])}</b>{E(p["description"])}</a>' for p in core.products() if p["id"] in made)
    (root / "index.html").write_text(shell("자료 목록", f'<h1>자료 목록</h1><p class="lead">실제 판결과 법 조항을 바탕으로 만든 안내 자료입니다.</p>{cards}', public).replace("../index.html", "index.html"), encoding="utf-8")
    return made


if __name__ == "__main__":
    print(build(), "→", store.OUT / "site")
