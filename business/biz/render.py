"""원고(md) → 폰에서 읽기 좋은 PDF. 크롬이 인쇄한다. 모양은 design.py에 있다."""
import html, os, shutil, subprocess, tempfile
from pathlib import Path
from . import core, store

FONT = (store.ROOT / "assets/fonts/NotoSansKR-VF.ttf").as_uri()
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


def day_kr(d):
    y, m, dd = d.split("-")
    return f"{y}. {int(m)}. {int(dd)}."


def sources_html(p):
    cs = core.cases()
    li = "".join(f'<li>{html.escape(c["court"])} {day_kr(c["decided"])} 선고 {c["case_no"]}<br><a href="{c["source_url"]}">{c["source_url"]}</a></li>' for c in (cs[x] for x in p["cases"]))
    laws = " · ".join(f'<a class="nb" href="{law_url(x)}">{html.escape(x)}</a>' for x in p.get("laws", []))
    return f'<h2>출처</h2><div class="src"><h3>판결</h3><ul>{li}</ul><p>원문 확인일 {max((cs[x]["checked_on"] for x in p["cases"]), default="")}</p><h3>법 조항</h3><p>{laws}</p><h3>안내</h3><p>{NOTICE} 법과 판결은 바뀔 수 있으니 위 주소에서 최신 내용을 확인해 주세요.</p></div>'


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
    import pymupdf
    from . import design
    out = core.pdf_path(pid); design.make(p, draft, out)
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
