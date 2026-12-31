"""자료 PDF의 모양(2026-12-31 사장님 확정). 원고 글은 바꾸지 않는다. 만들기는 render.build가 한다.
표지: 실로 다섯 번 묶은 옛 책 + 제목 종이 + 도장. 주제마다 색이 다르고(COLOR), 무료 자료는 밝은 종이색."""
import html, re, shutil, tempfile
from pathlib import Path
import markdown
from . import core, render, store

RED, INK, SUB, LINE = "#b2292e", "#1d2636", "#5d6778", "#d5dae2"
COLOR = {"guide-will": "#1f3560", "guide-inherit": "#1f4a40", "cases-deposit": "#5b2333", "free-will-checklist": "#1f3560", "free-inherit-terms": "#1f4a40", "free-contract-check": "#5b2333"}
NAVY, NOFONT = "#1f3560", "NOFONT"
FONT = f"""@import url('https://fonts.googleapis.com/css2?family=Noto+Serif+KR:wght@500;700;900&display=block');
@font-face{{font-family:N;src:url({render.FONT});font-weight:100 900}}"""
e = html.escape


def css(p):
    c, name = COLOR.get(p["id"], NAVY), p["name"]
    free = p["tier"] == "무료"
    bg, fg = ("#f1ede3", c) if free else (c, "#fff")
    return FONT + f"""
@page{{size:110mm 196mm;margin:17mm 11mm 15mm;@top-left{{content:"{name}";font:7.6pt N;color:#8a93a0}}@bottom-right{{content:counter(page);font:700 9pt 'Noto Serif KR';color:{c}}}@bottom-left{{content:"도장찍기전에";font:7.6pt N;color:#8a93a0}}}}
@page cov{{margin:0;@top-left{{content:none}}@bottom-right{{content:none}}@bottom-left{{content:none}}}}
*{{box-sizing:border-box}}body{{margin:0;font:400 11.4pt/1.72 N,"Malgun Gothic",sans-serif;color:{INK};word-break:keep-all;overflow-wrap:anywhere;-webkit-print-color-adjust:exact}}
.serif,h2,.key p,.toc b,.rc>b{{font-family:'Noto Serif KR',serif}}
.cover{{page:cov;position:relative;height:196mm;background:{bg};color:{fg};break-after:page;overflow:hidden}}.cover>svg{{position:absolute;inset:0;width:110mm;height:196mm}}
.slip{{position:absolute;left:11mm;top:13mm;width:29mm;height:123mm;background:#fdfcf8;border:.25mm solid {c if free else "#fdfcf8"};padding:1.5mm}}.slip div{{width:100%;height:100%;border:.35mm solid {c};display:flex;align-items:center;justify-content:center;writing-mode:vertical-rl;color:{INK};font-weight:900;letter-spacing:.03em;white-space:nowrap;padding-bottom:10mm}}
.seal{{position:absolute;left:31mm;top:122mm;width:19mm;height:19mm;background:{RED};color:#fff;border-radius:1.6mm;font:900 13pt/1.12 'Noto Serif KR';display:flex;align-items:center;justify-content:center;text-align:center;outline:.35mm solid #fff;outline-offset:-1.5mm;letter-spacing:.04em}}
.cd{{position:absolute;left:11mm;right:24mm;top:146.5mm;font-size:11.6pt;line-height:1.58;font-weight:500}}.cf{{position:absolute;left:11mm;right:24mm;bottom:11mm;font-size:8.6pt;line-height:1.6;opacity:.82}}
.draft{{position:absolute;left:47mm;top:14mm;font-size:8.6pt;line-height:1.5;border:.25mm solid currentColor;padding:1.2mm 2.4mm}}
h2{{text-wrap:balance;font-size:{17 if free else 18.5}pt;line-height:1.38;font-weight:700;margin:0 0 5mm;color:{c};break-after:avoid;break-inside:avoid}}h2 i{{display:flex;align-items:center;gap:3mm;font:700 10.5pt/1 'Noto Serif KR';margin-bottom:3.4mm}}h2 i:after{{content:"";flex:1;height:.3mm;background:{c}}}
section{{margin-bottom:{8 if free else 12}mm}}section.new{{break-before:page}}
h3{{font-size:12.6pt;line-height:1.5;font-weight:800;margin:7mm 0 1.6mm;break-after:avoid}}p{{margin:0 0 3.6mm;break-inside:avoid}}section.new.c p{{break-inside:auto;orphans:2;widows:2}}.chk{{break-inside:avoid}}strong{{font-weight:800}}
ul{{list-style:none;margin:0 0 4.5mm;padding:0}}li{{position:relative;padding:0 0 0 5mm;margin-bottom:2mm;break-inside:avoid}}li:before{{content:"";position:absolute;left:.4mm;top:3.1mm;width:1.7mm;height:1.7mm;background:{c};transform:rotate(45deg)}}
.toc a{{display:flex;gap:3.4mm;align-items:baseline;color:inherit;text-decoration:none;padding:2.5mm 0;border-bottom:.2mm solid {LINE};line-height:1.45}}.toc b{{width:6mm;color:{c};font-weight:700}}.toc span{{flex:1}}.toc em{{font:700 10pt 'Noto Serif KR';color:{SUB}}}
.key{{background:{c}12;padding:5mm 5.4mm 5.2mm;margin:6mm 0;break-inside:avoid}}.key b{{display:block;font-size:9pt;font-weight:800;color:{RED};margin-bottom:1mm}}.key p{{margin:0;font-weight:700;font-size:13pt;line-height:1.62;color:{c}}}
.key.long p{{font:400 11pt/1.66 N;color:{INK}}}
.t1{{font-size:10.9pt;line-height:1.62}}.t1 p{{margin-bottom:2.9mm}}.t1 .case{{padding:4.4mm 5.2mm 4.6mm;margin-bottom:4.6mm}}.t1 .case h2{{font-size:17pt}}.t1 .key{{margin:4mm 0;padding:4mm 5mm}}.t1 .key p{{font-size:12pt;line-height:1.55}}.t1 h3{{margin:4.6mm 0 1.2mm}}.t1 .say{{padding:3.2mm 4.4mm;margin-bottom:3mm}}.t1 table{{margin-bottom:4mm}}.t1 td{{padding:1.8mm 1.4mm}}.t2{{font-size:10.5pt;line-height:1.56}}.t2 .case .m{{margin-top:3mm;padding-top:2.2mm}}
.toc.many a{{padding:1.4mm 0;font-size:10.6pt;line-height:1.4}}
.case{{background:{c};color:#fff;padding:5.6mm 5.6mm 6mm;margin-bottom:6mm;break-after:avoid}}.case h2{{color:#fff;margin:1.4mm 0 0;font-size:19pt}}.case small{{font-size:9.4pt;font-weight:700;opacity:.9}}.case .m{{display:flex;justify-content:space-between;gap:3mm;border-top:.2mm solid #ffffff66;margin-top:4.6mm;padding-top:3mm;font-size:9.2pt;line-height:1.5}}
.say{{margin:0 0 4mm;padding:4mm 4.6mm;border:.25mm solid {LINE};break-inside:avoid}}.say b{{display:block;font-size:10pt;font-weight:800;color:{SUB};margin-bottom:.8mm}}.say p{{margin:0}}.say.law{{border:.55mm solid {c}}}.say.law b{{color:{c}}}
.rcs{{margin-bottom:6mm}}.rh{{display:grid;grid-template-columns:23mm 1fr;font-size:9pt;font-weight:700;color:{SUB};padding-bottom:1.4mm;break-after:avoid}}.rc.f{{break-after:avoid}}.intro{{margin-bottom:8mm}}.rc{{display:grid;grid-template-columns:23mm 1fr;border-top:.2mm solid {LINE};padding:3.2mm 0 3mm;break-inside:avoid}}.rc.f{{border-top:.55mm solid {c}}}.rc.l{{border-bottom:.2mm solid {LINE}}}.rc>b{{font-weight:700;font-size:12.6pt;line-height:1.5;color:{c}}}.rc strong{{display:block;line-height:1.55}}.rc span{{display:block;font-size:10pt;line-height:1.6;color:{SUB}}}
.chk{{border-top:.55mm solid {c};margin-bottom:6mm}}.chk li{{padding:2.5mm 0 2.5mm 11mm;margin:0;border-bottom:.2mm solid {LINE};line-height:1.6}}.chk li:before{{left:.5mm;top:2.7mm;width:6mm;height:6mm;background:none;border:.45mm solid {c};transform:none}}
.ask li{{padding:0 0 13mm;margin:0 0 4mm;border-bottom:.2mm solid {LINE};font-weight:700}}.ask li:before{{display:none}}
.todo{{border:.35mm dashed {RED};color:{RED};padding:2.6mm 3.4mm;font-size:9.2pt;line-height:1.6;margin:0 0 5mm;break-inside:avoid}}
table{{border-collapse:collapse;width:100%;margin:2mm 0 6mm;font-size:9.8pt;line-height:1.55;border-top:.55mm solid {c}}}th{{text-align:left;color:{c};padding:2mm 1.4mm;border-bottom:.2mm solid {c}}}td{{border-bottom:.2mm solid {LINE};padding:2.4mm 1.4mm;vertical-align:top}}tr{{break-inside:avoid}}td:first-child{{font-weight:700}}
figure{{margin:0 0 5mm;break-inside:avoid}}figure svg{{display:block;width:78%;margin:0 auto}}figcaption{{text-align:center}}figcaption{{font-size:8.8pt;color:{SUB};margin-top:1.6mm;line-height:1.5}}
.src{{break-inside:avoid;font-size:9.2pt;line-height:1.6}}.src h2{{font-size:15pt}}.src h3{{font-size:10.5pt;margin:4mm 0 1mm}}.src li{{margin-bottom:1.4mm}}.src li:before{{top:2.3mm;width:1.3mm;height:1.3mm}}.src a{{color:{c};word-break:break-all}}.nb{{white-space:nowrap}}"""


def cover(p, draft):
    c, free, n = COLOR.get(p["id"], NAVY), p["tier"] == "무료", len(p["name"])
    sp = p["name"].count(" "); size = min(28, round(100 / (n - sp + sp * .34 + n * .03) / .3528, 1))
    s, t = (c, .10) if free else ("#fff", .075)
    y = [22, 60, 98, 136, 174]
    sew = "".join(f'<path d="M97 {v}H110"/>' for v in y) + "".join(f'<circle cx="97" cy="{v}" r=".9" fill="{RED if free else "#fff"}" stroke="none"/>' for v in y)
    svg = (f'<svg viewBox="0 0 110 196" preserveAspectRatio="none"><defs><pattern id="d" width="13" height="13" patternUnits="userSpaceOnUse"><path d="M6.5 0 13 6.5 6.5 13 0 6.5ZM6.5 3.2 9.8 6.5 6.5 9.8 3.2 6.5Z" fill="none" stroke="{s}" stroke-opacity="{t}" stroke-width=".35"/></pattern></defs>'
           f'<rect width="110" height="196" fill="url(#d)"/><g stroke="{RED if free else "#e9e4d6"}" stroke-width=".8" fill="none"><path d="M97 0V196"/>{sew}</g></svg>')
    return (f'<section class="cover" style="margin:0">{svg}<div class="slip"><div class="serif" style="font-size:{size}pt">{e(p["name"])}</div></div><div class="seal"><span>도장<br>찍기<br>전에</span></div>'
            + (f'<div class="draft">초안 · 법률 검수 전<br>판매·배포 금지</div>' if draft else "")
            + f'<div class="cd">{e(p["description"])}</div><div class="cf">{"판결문을 원문으로 확인했습니다<br>" if p["cases"] else ""}{store.now()[:10].replace("-", ". ")} 기준 · 법률 자문이 아닙니다</div></section>')


def will_sheet(p, bad=None, cap=""):
    """유언장 모양 그림. bad: 문제가 된 칸."""
    c = COLOR.get(p["id"], NAVY)
    def mark(n, x, y, k):
        on = bad in (None, k); col = RED if bad == k else c
        return f'<circle cx="{x}" cy="{y}" r="3" fill="{col if on else "#aab2bf"}"/><text x="{x}" y="{y + 1.25}" font-size="3.6" font-weight="800" fill="#fff" text-anchor="middle">{n}</text>'
    w = lambda x, y, n: f'<path d="M{x} {y}' + "q1.2-2.2 2.4 0t2.4 0" * n + f'" fill="none" stroke="{INK}" stroke-width=".5" stroke-linecap="round" opacity=".75"/>'
    rows = "".join(f'<path d="M16 {y}H78" stroke="{LINE}" stroke-width=".25"/>' for y in (26, 34, 48, 58, 68))
    addr = f'<text x="29" y="56.8" font-size="4.8" font-weight="700" fill="{RED}">암사동에서</text>' if bad == "주소" else w(29, 56, 7)
    seal = (f'<rect x="65" y="61.5" width="9" height="9" rx=".8" fill="none" stroke="{RED}" stroke-width=".5" stroke-dasharray="1.4 1"/>' if bad == "도장"
            else f'<circle cx="69.5" cy="65.6" r="4.2" fill="none" stroke="{RED}" stroke-width=".7"/><path d="M67.4 63.8h4.2M69.5 63.8v4M67.6 67.8h3.8" stroke="{RED}" stroke-width=".6"/>')
    lab = lambda y, t: f'<text x="16" y="{y}" font-size="3.7" fill="{SUB}">{t}</text>'
    note = {"도장": "비어 있던 자리", "주소": "구별이 안 됨"}.get(bad, "")
    nt = f'<text x="{74 if bad == "도장" else 78}" y="{75.4 if bad == "도장" else 56.4}" font-size="3.4" font-weight="700" fill="{RED}" text-anchor="end">{note}</text>' if note else ""
    return (f'<figure><svg viewBox="0 0 88 82" font-family="N"><rect x="0" y="0" width="88" height="82" fill="{c}" fill-opacity=".07"/><rect x="8" y="5" width="74" height="73" fill="#fff" stroke="{LINE}" stroke-width=".3"/>'
            f'<text x="45" y="16.4" font-size="6.4" font-weight="700" font-family="Noto Serif KR" text-anchor="middle" fill="{INK}">유 언 장</text>{rows}{w(16, 25, 12)}{w(16, 33, 9)}'
            f'{lab(46.4, "날짜")}{w(29, 46, 6)}{lab(56.4, "주소")}{addr}{lab(66.4, "이름")}{w(29, 66, 4)}{seal}{nt}'
            f'{mark(1, 10, 28, "내용")}{mark(2, 10, 45, "날짜")}{mark(3, 10, 55, "주소")}{mark(4, 10, 65, "이름")}{mark(5, 79.6, 65.6, "도장")}</svg><figcaption>{cap}</figcaption></figure>')


def figure(p, head):
    if p["id"] == "guide-will":
        if head.startswith("꼭 있어야"): return will_sheet(p, None, "1 내용 · 2 날짜 · 3 주소 · 4 이름 · 5 도장")
        if head.startswith("실제 사건 1"): return will_sheet(p, "도장", "사건을 쉽게 보려고 그린 그림입니다. 실제 유언장 모양과 다릅니다.")
        if head.startswith("실제 사건 2"): return will_sheet(p, "주소", "사건을 쉽게 보려고 그린 그림입니다. 실제 유언장 모양과 다릅니다.")
    return will_sheet(p, None, "1 내용 · 2 날짜 · 3 주소 · 4 이름 · 5 도장") if p["id"] == "free-will-checklist" and head.startswith("다섯 칸") else ""


def shape(h):
    """마크다운이 만든 HTML을 새 모양으로. 글자는 그대로 둔다."""
    h = re.sub(r"<ul>(\s*<li>\[ \].*?)</ul>", lambda m: '<ul class="chk">' + m.group(1).replace("<li>[ ] ", "<li>") + "</ul>", h, flags=re.S)
    def key(m):
        t = re.sub(r"</?p>", "", m.group(1)).strip(); a, _, b = t.partition(": ")
        cls = "key long" if len(t) > 95 else "key"
        return f'<div class="{cls}"><b>{a}</b><p>{b}</p></div>' if b and len(a) < 20 else f'<div class="{cls}"><p>{t}</p></div>'
    h = re.sub(r"<blockquote>(.*?)</blockquote>", key, h, flags=re.S)
    h = re.sub(r"<p><strong>([^<]{2,24})\.</strong> (.*?)</p>", lambda m: f'<div class="say{" law" if "법원" in m.group(1) else ""}"><b>{m.group(1)}</b><p>{m.group(2)}</p></div>', h, flags=re.S)
    def table(m):
        rows = [re.findall(r"<td[^>]*>(.*?)</td>", r, re.S) for r in re.findall(r"<tr>(.*?)</tr>", m.group(1), re.S)]; rows = [r for r in rows if r]
        th = re.findall(r"<th(?:\s[^>]*)?>(.*?)</th>", m.group(1), re.S)
        if len(th) != 3 or not th[0].strip(): return re.sub(r"<td>(\d[^<]*)</td>", r'<td class="nb">\1</td>', m.group(0))  # 날짜표·비교표는 표 그대로
        return f'<div class="rcs"><div class="rh"><span>{th[0]}</span><span>{th[1]} · {th[2]}</span></div>' + "".join(f'<div class="rc{" f" if i == 0 else ""}{" l" if i == len(rows) - 1 else ""}"><b>{a}</b><div><strong>{b}</strong><span>{x}</span></div></div>' for i, (a, b, x) in enumerate(rows)) + "</div>"
    h = re.sub(r"<table>(.*?)</table>", table, h, flags=re.S)
    return re.sub(r"([가-힣]+법 제\d+조(?:의\d+)?)", r'<span class="nb">\1</span>', h)


# 사건 끝 한두 줄만 다음 쪽으로 넘어가면 그 사건만 조금 촘촘하게(두 단계까지) 맞춘다. 본문 폭 88mm, 높이 164mm.
FIT = '''<script>onload=()=>{const mm=96/25.4,H=164*mm;document.body.style.width=88*mm+"px";document.querySelectorAll("section:not(.cover):not(.toc):not(.src)").forEach(s=>{for(const t of["t1","t2"]){const h=s.offsetHeight,x=h%H;if(h>H&&x<(s.classList.contains("c")?.36:.15)*H)s.classList.add(t)}
if(s.offsetHeight>H&&s.classList.contains("t2"))s.classList.remove("t1","t2")});document.body.style.width=""}
document.fonts.ready.then(()=>{if(![...document.fonts].some(f=>f.family.includes("Noto Serif KR")&&f.status=="loaded"))document.title="'''+NOFONT+'''"})</script>'''


def document(p, draft=True, pages=None):
    if not draft and core.todos(p): raise ValueError("검수 표시가 남아 있어 완성본을 만들 수 없습니다")
    text = core.TODO.sub(lambda m: f'<div class="todo">검수 필요 · {e(m.group(1))}</div>', core.manuscript(p))
    intro, *secs = re.split(r"^## ", text, flags=re.M)
    md = lambda t: shape(markdown.markdown(t, extensions=["tables", "sane_lists"]))
    long, out, toc = len(secs) >= 5, [], []
    cs = core.cases()
    for i, s in enumerate(secs, 1):
        head, _, body = s.partition("\n"); head = head.strip(); b = md(body)
        ttl = lambda t: re.sub(r"'[^']{2,8}'\S*", lambda q: f'<span class="nb">{q.group(0)}</span>', html.escape(t, quote=False))
        toc.append(f'<a href="#s{i}"><b>{i}</b><span>{e(head)}</span><em>{(pages or {}).get(i, "")}</em></a>')
        m = re.match(r"(실제 사건 \d+)\. (.+)", head)
        if "물어볼 질문" in head: b = b.replace("<ul>", '<ul class="ask">')
        if m:
            no = [x for x in re.findall(r"\d{2,4}[가-힣]{1,3}\d+", body) if x in cs]; top = next((x for x in no if "대법원" in cs[x]["court"]), no[0] if no else "")
            info = f'<div class="m"><span>{e(cs[top]["court"])} {top}</span><span>{render.day_kr(cs[top]["decided"])} 선고</span></div>' if top else ""
            out.append(f'<section class="new c" id="s{i}"><div class="case"><small>{m.group(1)}</small><h2>{ttl(m.group(2))}</h2>{info}</div>{figure(p, head)}{b}</section>')
        else:
            n = f"<i>{i}</i>" if long else ""
            out.append(f'<section class="{"new" if long and (i == 1 or "확인표" in head or "꼭 있어야" in head) else "short1" if not long and i == 1 else ""}"><h2 id="s{i}">{n}{ttl(head)}</h2>{figure(p, head)}{b}</section>')
    src = render.sources_html(p).replace("<h2>출처</h2>", "").replace('<div class="src">', '<section class="src"><h2>출처</h2>').replace("</div>", "</section>")
    t = f'<section class="toc{" many" if len(secs) > 12 else ""}"><h2>차례</h2>{"".join(toc)}</section>' if long else ""
    return f'<!doctype html><html lang="ko"><meta charset="utf-8"><title>{e(p["name"])}</title><style>{css(p)}</style>{cover(p, draft)}{t}{'<div class="intro">' + md(intro) + '</div>' if intro.strip() else ''}{"".join(out)}{src}{FIT}</html>'


def make(p, draft, out):
    """차례에 쪽 번호를 넣으려고 두 번 인쇄한다. 다 만들어진 뒤에만 기존 파일과 바꾼다."""
    import pymupdf
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
        tmp = Path(t) / "a.pdf"; render.print_pdf(document(p, draft), tmp)
        with pymupdf.open(tmp) as d:
            links = [int(l["page"]) + 1 for l in d[1].get_links() if l["kind"] in (pymupdf.LINK_GOTO, pymupdf.LINK_NAMED) and int(l.get("page", -1)) > 0]
        if links: render.print_pdf(document(p, draft, dict(enumerate(links, 1))), tmp)
        with pymupdf.open(tmp) as d:  # 제목 글꼴은 인터넷에서 받는다. 못 받으면 다른 글꼴로 조용히 바뀌므로 멈춘다
            if d.metadata["title"] == NOFONT: raise RuntimeError("제목 글꼴을 받지 못했습니다. 인터넷 연결을 확인하고 다시 만들어 주세요")
        out.parent.mkdir(parents=True, exist_ok=True); shutil.move(tmp, out)
