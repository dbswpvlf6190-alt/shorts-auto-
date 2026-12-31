"""원고(md) → 폰에서 읽기 좋은 PDF. 크롬이 인쇄한다. 새 프로그램 설치 없음."""
import html, os, re, shutil, subprocess, tempfile
from pathlib import Path
import markdown
from . import core, store

FONT = (store.ROOT / "assets/fonts/NotoSansKR-VF.ttf").as_uri()
INK, RED, LINE = "#1f2a37", "#a4262c", "#d9dde3"
CSS = f"""@font-face{{font-family:N;src:url({FONT});font-weight:100 900}}
@page{{size:110mm 196mm;margin:11mm 10mm 12mm;@bottom-center{{content:counter(page);font:8.5pt N;color:#8a93a0}}}}
@page:first{{margin:0;@bottom-center{{content:none}}}}
*{{box-sizing:border-box}}body{{margin:0;font:400 11.2pt/1.66 N,"Malgun Gothic",sans-serif;color:{INK};word-break:keep-all;overflow-wrap:anywhere}}
.cover{{height:196mm;padding:24mm 11mm 14mm;display:flex;flex-direction:column;background:#f6f4ef;page-break-after:always;border-left:3mm solid {RED}}}
.brand{{font-weight:800;font-size:11pt;letter-spacing:.02em}}.cover h1{{font-size:25pt;line-height:1.32;font-weight:800;margin:30mm 0 7mm}}.cover p{{margin:0;font-size:11.5pt;color:#48525f}}
.seal{{margin-top:auto;align-self:flex-end;width:21mm;height:21mm;border:1.1mm solid {RED};border-radius:50%;color:{RED};font-weight:900;font-size:10pt;line-height:1.25;display:flex;align-items:center;justify-content:center;text-align:center;transform:rotate(-9deg)}}
.cover .foot{{margin-top:8mm;font-size:8.8pt;color:#6a7480}}.draft{{align-self:flex-start;background:{RED};color:#fff;font-weight:700;font-size:10pt;padding:1.2mm 3.4mm;margin-bottom:5mm}}
h2{{font-size:16.5pt;line-height:1.4;font-weight:800;margin:0 0 4.5mm;padding-top:1mm}}main h2{{page-break-before:always}}main.short h2{{page-break-before:auto;margin-top:7mm;page-break-after:avoid}}
h3{{font-size:12.5pt;font-weight:800;margin:6mm 0 1.5mm;page-break-after:avoid}}p{{margin:0 0 3.4mm;orphans:2;widows:2}}ul,ol{{margin:0 0 4mm;padding-left:5.4mm}}li{{margin-bottom:1.5mm}}strong{{font-weight:800}}
blockquote{{margin:4.5mm 0;padding:3.6mm 4.4mm;background:#f6f4ef;border-left:1mm solid {RED};page-break-inside:avoid}}blockquote p{{margin:0}}
table{{border-collapse:collapse;width:100%;margin:2mm 0 5mm;font-size:9.6pt;line-height:1.55}}th{{text-align:left;border-bottom:.5mm solid {INK};padding:1.6mm 1.4mm}}td{{border-bottom:.2mm solid {LINE};padding:2mm 1.4mm;vertical-align:top}}tr{{page-break-inside:avoid}}td:first-child{{font-weight:700;white-space:nowrap}}
ul.check{{list-style:none;padding:0}}ul.check li{{position:relative;padding-left:7.6mm;margin-bottom:2.6mm;page-break-inside:avoid}}ul.check li:before{{content:"";position:absolute;left:0;top:1.3mm;width:4.2mm;height:4.2mm;border:.4mm solid {INK};border-radius:.6mm}}
.todo{{border:.4mm dashed {RED};color:{RED};padding:2.6mm 3.4mm;font-size:9.4pt;line-height:1.6;margin:0 0 4mm;page-break-inside:avoid}}
.toc{{page-break-after:auto}}.toc ol{{padding-left:6mm}}.toc a{{color:inherit;text-decoration:none}}.nb{{white-space:nowrap}}.src{{font-size:9pt;line-height:1.5}}.src li{{margin-bottom:.9mm}}.src h3{{margin-top:4mm}}.src p{{margin-bottom:1.5mm}}.src a{{color:#2b5a9b;word-break:break-all}}"""

NOTICE = ("이 자료는 공개된 법령과 판결을 바탕으로 한 일반 정보입니다. 개별 사건에 대한 법률 자문이 아니며, 사정이 다르면 결론도 달라질 수 있습니다. "
          "실제 결정을 하기 전에 변호사 등 전문가에게 확인해 주세요.")


def chrome():
    for p in (os.environ.get("CHROME"), r"C:\Program Files\Google\Chrome\Application\chrome.exe", r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
              os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"), shutil.which("chrome") or ""):
        if p and os.path.exists(p):
            return p
    raise RuntimeError("크롬을 찾지 못했습니다")


def law_url(x):
    name, art = x.rsplit(" ", 1)
    return f"https://www.law.go.kr/법령/{name.replace(' ', '')}/{art}"


def body_html(p, draft=True):
    text = core.manuscript(p)
    if draft:
        text = core.TODO.sub(lambda m: f'<div class="todo">검수 필요 · {html.escape(m.group(1))}</div>', text)
    elif core.todos(p):
        raise ValueError("검수 표시가 남아 있어 완성본을 만들 수 없습니다")
    h = markdown.markdown(text, extensions=["tables", "sane_lists"])
    h = re.sub(r"<ul>(\s*<li>\[ \].*?)</ul>", lambda m: '<ul class="check">' + m.group(1).replace("<li>[ ] ", "<li>") + "</ul>", h, flags=re.S)
    h = re.sub(r"([가-힣]+법 제\d+조(?:의\d+)?)", r'<span class="nb">\1</span>', h)  # "민법 제1000조"가 줄 끝에서 쪼개지지 않게
    n = iter(range(1, 99))
    return re.sub(r"<h2>", lambda m: f'<h2 id="s{next(n)}">', h)


def day_kr(d):
    y, m, dd = d.split("-")
    return f"{y}. {int(m)}. {int(dd)}."


def sources_html(p):
    cs = core.cases()
    li = "".join(f'<li>{html.escape(c["court"])} {day_kr(c["decided"])} 선고 {c["case_no"]}<br><a href="{c["source_url"]}">{c["source_url"]}</a></li>' for c in (cs[x] for x in p["cases"]))
    laws = " · ".join(f'<a class="nb" href="{law_url(x)}">{html.escape(x)}</a>' for x in p.get("laws", []))
    return f'<h2>출처</h2><div class="src"><h3>판결</h3><ul>{li}</ul><p>원문 확인일 {max((cs[x]["checked_on"] for x in p["cases"]), default="")}</p><h3>법 조항</h3><p>{laws}</p><h3>안내</h3><p>{NOTICE} 법과 판결은 바뀔 수 있으니 위 주소에서 최신 내용을 확인해 주세요.</p></div>'


def document(p, draft):
    e, heads = html.escape, re.findall(r"^## (.+)$", core.manuscript(p), re.M)
    short = len(heads) < 5
    toc = "" if short else '<section class="toc"><h2 style="page-break-before:auto">차례</h2><ol>' + "".join(f'<li><a href="#s{i}">{e(h)}</a></li>' for i, h in enumerate(heads, 1)) + "</ol></section>"
    badge = '<div class="draft">초안 · 법률 검수 전 (판매·배포 금지)</div>' if draft else ""
    return (f'<!doctype html><html lang="ko"><meta charset="utf-8"><title>{e(p["name"])}</title><style>{CSS}</style><section class="cover">{badge}<div class="brand">도장찍기전에</div>'
            f'<h1>{e(p["name"])}</h1><p>{e(p["description"])}</p><div class="seal">도장<br>찍기<br>전에</div><div class="foot">법률정보 자료 · 법률 자문이 아닙니다<br>{store.now()[:10]} 기준</div></section>'
            f'{toc}<main class="{"short" if short else ""}">{body_html(p, draft)}{sources_html(p)}</main></html>')


def print_pdf(doc, out):
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        src, tmp = Path(d) / "a.html", Path(d) / "a.pdf"
        src.write_text(doc, encoding="utf-8")
        subprocess.run([chrome(), "--headless=new", "--disable-gpu", "--no-first-run", f"--user-data-dir={d}\\prof", "--allow-file-access-from-files", "--no-pdf-header-footer",
                        "--virtual-time-budget=4000", f"--print-to-pdf={tmp}", src.as_uri()], check=True, timeout=90, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if not tmp.exists() or tmp.stat().st_size < 5000:
            raise RuntimeError("PDF가 만들어지지 않았습니다")
        shutil.move(tmp, out)


def build(pid):
    """확인이 다 끝났으면 완성본, 아니면 '검수 전' 초안을 만든다. 판매 승인은 하지 않는다."""
    p, st = core.product(pid), store.load("state", {})
    if not core.manuscript(p):
        raise ValueError("원고가 아직 없습니다")
    s = core.stamps(p, st)
    draft = not (core.good(s, "fact") and (p["tier"] == "무료" or core.good(s, "legal")) and not core.todos(p) and not core.problems(p))
    out = core.pdf_path(pid); print_pdf(document(p, draft), out)
    import pymupdf
    with pymupdf.open(out) as d:
        pages = d.page_count
        prev = store.OUT / "preview" / pid; prev.mkdir(parents=True, exist_ok=True)
        for f in prev.glob("*.png"): f.unlink()
        for i in (range(min(pages, 3)) if p["tier"] == "무료" else [0, *([2, 3] if pages > 4 else [])]):
            d[i].get_pixmap(dpi=130).save(prev / f"{i + 1:02}.png")
    st = store.load("state", {})
    st.setdefault(pid, {})["pdf"] = {"at": store.now(), "fp": core.fingerprint(p), "sha": core.file_hash(out), "pages": pages, "draft": draft}
    store.save("state", st)
    return st[pid]["pdf"]
