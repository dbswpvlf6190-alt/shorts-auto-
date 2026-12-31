"""사장님이 한 번에 읽는 묶음 PDF. 판매용이 아니다: python -X utf8 -m business.biz.bundle"""
import html
import pymupdf
from . import core, design, render, store

CSS = design.FONT + """@page{size:110mm 196mm;margin:10mm 10mm}*{box-sizing:border-box}body{margin:0;font:400 10pt/1.5 N,sans-serif;color:#1d2636;word-break:keep-all;-webkit-print-color-adjust:exact}
h1,h2{font-family:'Noto Serif KR',serif;color:#1f3560;font-weight:700}h1{font-size:18pt;line-height:1.3;margin:2.5mm 0 .5mm}h2{font-size:12pt;margin:2.5mm 0 1mm}p{margin:0 0 1mm}.draft{display:inline-block;background:#b2292e;color:#fff;font-weight:700;font-size:9.4pt;padding:1.2mm 3mm}
table{border-collapse:collapse;width:100%;font-size:8.6pt;line-height:1.4;margin:0 0 2mm;border-top:.55mm solid #1f3560}th{text-align:left;color:#1f3560;padding:1.4mm;border-bottom:.2mm solid #1f3560}td{border-bottom:.2mm solid #d5dae2;padding:1.1mm 1.4mm;vertical-align:top}td:first-child{font-weight:700}td span{font-weight:400;color:#5d6778}.nb{white-space:nowrap}"""
SELL_HTML = "input/longform/23_*/점검표/점검표.html"


def cover(rows, ideas):
    e = html.escape
    def table(tier):
        return "<table><tr><th>자료</th><th>값</th><th>쪽</th></tr>" + "".join(
            f'<tr><td>{e(n)}<br><span>{e(s)}</span></td><td class="nb">{e(t)}</td><td>{pg}</td></tr>' for n, t, s, pg in rows if (t == "무료") == tier) + "</table>"
    return (f'<!doctype html><html lang="ko"><meta charset="utf-8"><title>무료·유료 자료 모음</title><style>{CSS}</style>'
            f'<div class="draft">사장님 확인용 · 배포 금지</div><h1>무료·유료 자료 모음</h1><p>{store.now()[:10]} 기준</p>'
            f'<h2>무료</h2>{table(True)}<h2>유료</h2>{table(False)}<p style="font-size:8.8pt;line-height:1.5"><strong>아직 원고가 없는 상품:</strong> {e(", ".join(ideas))}</p></html>')


def main():
    tmp = store.OUT / "bundle"; tmp.mkdir(parents=True, exist_ok=True)
    sell = next(store.ROOT.glob(SELL_HTML)); a4 = core.pdf_path("free-sell-check")
    doc = sell.read_text(encoding="utf-8").replace("<head>", f'<head><base href="{sell.as_uri()}">', 1)
    render.print_pdf(doc, a4)
    items, ideas = [], []
    for p in core.products():
        f = core.pdf_path(p["id"])
        if p["id"] == "free-sell-check": items.append((p, a4, "이미 공개된 점검표"))
        elif core.manuscript(p):
            made = store.load("state", {}).get(p["id"], {}).get("pdf", {})  # 원고가 그대로면 다시 만들지 않는다
            if not (f.exists() and made.get("fp") == core.fingerprint(p) and made.get("sha") == core.file_hash(f)): render.build(p["id"])
            items.append((p, f, "초안, 확인 전" if store.load("state", {})[p["id"]]["pdf"]["draft"] else "완성본"))
        else: ideas.append(f'{p["name"]} ({p["price"]:,}원)')
    out = pymupdf.open(); at = 2; rows = []
    for p, f, s in items:
        with pymupdf.open(f) as d: n = d.page_count
        rows.append((p["name"], p["tier"], s, at)); at += n
    front = tmp / "cover.pdf"; render.print_pdf(cover(rows, ideas), front)
    with pymupdf.open(front) as d:
        assert d.page_count == 1, "앞장이 한 쪽을 넘었습니다"
        out.insert_pdf(d)
    for p, f, s in items:
        with pymupdf.open(f) as d: out.insert_pdf(d)
    out.set_toc([[1, "모음 차례", 1]] + [[1, n, pg] for n, _, _, pg in rows])
    for n, r in enumerate(rows):  # 앞장의 이름을 누르면 그 자료로 간다
        for box in out[0].search_for(r[0]): out[0].insert_link({"kind": pymupdf.LINK_GOTO, "from": box, "page": r[3] - 1, "to": pymupdf.Point(0, 0)})
    dest = core.pdf_path("x").parent / "전체모음_사장님확인용.pdf"; out.save(dest, garbage=4, deflate=True)
    print(dest, out.page_count, [(r[0], r[3]) for r in rows])


if __name__ == "__main__":
    main()
