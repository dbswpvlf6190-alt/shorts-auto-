"""관리 화면. 이 컴퓨터에서만 열린다(127.0.0.1). 인터넷에 올리거나 결제·발송·업로드를 하지 않는다.

  python -m business.biz.admin          # http://127.0.0.1:8765 를 연다"""
import html, secrets, sys, threading, traceback, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, quote, unquote, urlparse
from . import core, money, pages, render, report, store, youtube
sys.path.insert(0, str(store.ROOT))
from scripts import ai_label  # noqa: E402

PORT, KEY, LOCK = 8765, secrets.token_urlsafe(24), threading.Lock()
E = lambda x: html.escape(str(x))
won = lambda n: f"{n:,.0f}원"
pct = lambda x: "자료 없음" if x is None else f"{x:.1%}"
TABS = [("", "요약"), ("ai", "AI 표시"), ("products", "상품"), ("cases", "판례 연결"), ("money", "매출 장부"), ("risks", "출시 점검"), ("report", "주간 보고")]
CSS = """:root{--ink:#1f2a37;--sub:#5a6573;--line:#dfe3e8;--paper:#f7f6f3;--red:#a4262c;--blue:#2b5a9b;--ok:#1a6b3c}*{box-sizing:border-box}body{margin:0;font:15px/1.65 "Pretendard","Noto Sans KR","Malgun Gothic",sans-serif;color:var(--ink);background:#fff;word-break:keep-all;overflow-wrap:anywhere}
header{border-bottom:1px solid var(--line);position:sticky;top:0;background:#fff;z-index:2}header div{max-width:1180px;margin:0 auto;padding:12px 20px 0}nav{display:flex;gap:4px;overflow-x:auto;margin-top:6px}nav a{padding:8px 12px;color:var(--sub);text-decoration:none;white-space:nowrap;border-bottom:3px solid transparent}nav a.on{color:var(--ink);font-weight:800;border-color:var(--red)}
main{max-width:1180px;margin:0 auto;padding:20px 20px 80px}h1{font-size:23px;margin:4px 0 6px}h2{font-size:18px;margin:34px 0 10px}h3{font-size:16px;margin:0 0 4px}p{margin:0 0 10px}.sub{color:var(--sub);font-size:14px}.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:1px;background:var(--line);border:1px solid var(--line)}.tiles div{background:#fff;padding:14px 16px}.tiles b{display:block;font-size:22px;line-height:1.35}.tiles span{color:var(--sub);font-size:14px}
.tw{overflow-x:auto}table{border-collapse:collapse;width:100%}@media(max-width:700px){.tw table{min-width:660px}}form.row{margin:0 0 14px}th{text-align:left;font-size:13px;color:var(--sub);border-bottom:1px solid var(--ink);padding:7px 10px 7px 0;white-space:nowrap}td{border-bottom:1px solid var(--line);padding:9px 10px 9px 0;vertical-align:top}.n{text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums}
.bar{height:8px;background:#e8ebef;border-radius:4px;overflow:hidden}.bar i{display:block;height:100%;background:var(--blue);border-radius:4px}.goal{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:24px}.item{border:1px solid var(--line);padding:16px 18px;margin-bottom:14px}.row{display:flex;gap:10px;flex-wrap:wrap;align-items:flex-end}.row label{font-size:13px;color:var(--sub)}
input,select,textarea{display:block;font:inherit;padding:7px 9px;border:1px solid #9aa3ae;border-radius:5px;background:#fff;max-width:100%;min-height:39px}textarea{width:100%}button{font:inherit;font-weight:700;padding:8px 14px;border:1px solid var(--ink);border-radius:5px;background:#fff;color:var(--ink);cursor:pointer}button.go{background:var(--ink);color:#fff}button:disabled{border-color:#c9ced6;color:#707a86;background:#f1f3f5;cursor:default}
.tag{font-weight:700;white-space:nowrap}.need,.bad{color:var(--red)}.good{color:var(--ok)}.flash{padding:11px 14px;margin-bottom:16px;border-left:4px solid var(--ok);background:var(--paper)}.flash.bad{border-color:var(--red);color:var(--ink)}ul{margin:4px 0 10px;padding-left:20px}details summary{cursor:pointer;font-weight:700}a{color:var(--blue)}:focus-visible{outline:3px solid var(--blue);outline-offset:2px}"""


def form(act, inner, label, go=False, off=False, **hid):
    h = "".join(f'<input type="hidden" name="{k}" value="{E(v)}">' for k, v in {"act": act, "key": KEY, **hid}.items())
    return f'<form method="post" class="row">{h}{inner}<button {"class=go" if go else ""} {"disabled" if off else ""}>{E(label)}</button></form>'


def field(name, label, **a):
    at = " ".join(f'{k}="{E(v)}"' for k, v in a.items())
    return f'<label>{E(label)}<input name="{name}" {at}></label>'


def pick(name, label, opts, cur=""):
    return f'<label>{E(label)}<select name="{name}">' + "".join(f'<option value="{E(v)}"{" selected" if v == cur else ""}>{E(t)}</option>' for v, t in opts) + "</select></label>"


WHO = lambda: field("who", "확인한 사람", required="", maxlength=40, size=9)
ul = lambda xs: "<ul>" + "".join(f"<li>{E(x)}</li>" for x in xs) + "</ul>" if xs else ""


def table(heads, rows, empty="기록이 없습니다"):
    if not rows: return f'<p class="sub">{empty}</p>'
    c = lambda i: ' class="n"' if heads[i].startswith("#") else ""
    return '<div class="tw"><table><tr>' + "".join(f"<th{c(i)}>{E(h.lstrip('#'))}</th>" for i, h in enumerate(heads)) + "</tr>" + "".join("<tr>" + "".join(f"<td{c(i)}>{x}</td>" for i, x in enumerate(r)) + "</tr>" for r in rows) + "</table></div>"


def tiles(xs):
    return '<div class="tiles">' + "".join(f"<div><span>{E(k)}</span><b>{E(v)}</b></div>" for k, v in xs) + "</div>"


def names():
    return [(p["id"], p["name"]) for p in core.products()]


def video_link(v, t):
    return f'<a href="https://youtu.be/{E(v)}" target="_blank" rel="noreferrer">{E(t)}</a>'


# ── 화면 ──
def v_home(q):
    g, a = money.goal(), money.month(); m = money.summary(start=a[0], end=a[1]); yt = youtube.last()
    sc = "".join(f"<li>{won(x['price'])} 상품 {x['count']}건</li>" for x in g["scenario"]); ac = "".join(f"<li>{won(k)} 상품 {v}건</li>" for k, v in g["actual_counts"].items())
    b = [f'<h1>요약</h1><h2>이번 달 매출</h2><div class="goal"><div class="item"><h3>목표</h3><p style="font-size:26px;font-weight:800;margin:0">{won(g["goal"])}</p><ul>{sc}</ul><p class="sub">이 조합이면 {won(g["scenario_total"])}. 예측이 아니라 기준입니다.</p></div>'
         f'<div class="item"><h3>실제</h3><p style="font-size:26px;font-weight:800;margin:0">{won(g["actual"])}</p><div class="bar" role="img" aria-label="달성률 {g["rate"]:.1%}"><i style="width:{min(100, max(0, g["rate"] * 100)):.1f}%"></i></div><p class="sub">달성률 {g["rate"]:.1%} (환불 뺀 금액)</p><ul>{ac}</ul></div></div>',
         "<h2>이번 달 사업 숫자</h2>" + tiles([("매출", won(m["revenue"])), ("환불", won(m["refund"])), ("결제 수수료", won(m["fee"])), ("광고비", won(m["ad"])), ("운영비", won(m["ops"])), ("순매출", won(m["net"]))]),
         "<h2>상품 숫자</h2>" + tiles([("페이지 방문", f"{m['visits']:,}"), ("상품 링크 누름", f"{m['clicks']:,}"), ("판매", f"{m['sales']:,}건"), ("구매 전환율", pct(m["conversion"])), ("평균 객단가", "자료 없음" if m["aov"] is None else won(m["aov"])), ("환불률", pct(m["refund_rate"]))]),
         "<h2>지금 할 일</h2>" + ul(report.todo())]
    b.append("<h2>유튜브</h2>" + form("youtube", "", "숫자 새로 읽기"))
    if yt:
        t = yt["total"][0] if yt["total"] else {}; clicks = {}
        for r in store.load("traffic", []): clicks[r["video"]] = clicks.get(r["video"], 0) + r["clicks"]
        src = lambda rs: ", ".join(f"{youtube.SRC.get(r['insightTrafficSourceType'], r['insightTrafficSourceType'])} {r['views']:,}" for r in rs[:3]) or "자료 없음"
        b.append(f'<p class="sub">{yt["at"]}에 읽음. 최근 {yt["days"]}일</p>' + tiles([("구독자", f"{yt['subs']:,}명"), ("조회", f"{t.get('views', 0):,}"), ("시청 시간", f"{t.get('estimatedMinutesWatched', 0) / 60:,.0f}시간"), ("평균 시청률", f"{t.get('averageViewPercentage', 0):.0f}%"), ("늘어난 구독", f"+{t.get('subscribersGained', 0)}")]))
        b.append(f'<p style="margin-top:12px">들어온 길: {E(src(yt["traffic"]))}</p>' + table(["영상", "#조회", "#평균 본 시간", "#평균 시청률", "#구독", "#상품 누름", "들어온 길"], [[video_link(r["video"], yt["names"].get(r["video"], r["video"])[:46]), f"{r['views']:,}", f"{r['averageViewDuration']}초",
                 f"{r['averageViewPercentage']:.0f}%", f"+{r['subscribersGained']}", f"{clicks.get(r['video'], 0):,}", E(src(yt["per_traffic"].get(r["video"], [])))] for r in yt["month"][:20]]))
    return "".join(b)


def v_ai(q):
    alls = q.get("all") == "1"; rs = ai_label.records(alls); items = {i["key"]: i for i in ai_label.scan()}; every = list(items.values())
    cls = {ai_label.NO: "good", ai_label.YES: "need", ai_label.ASK: "need"}; yn = {True: "예", False: "아니요", None: "모름"}
    b = [f'<h1>유튜브 AI 표시</h1><p>판정과 추천만 합니다. 여기서 승인해도 유튜브에는 아무것도 보내지 않습니다. Studio에서 직접 확인해 주세요.</p><p class="sub"><a href="/ai{"" if alls else "?all=1"}">{"최근 것만 보기" if alls else "전체 보기"}</a></p>']
    for r in rs:
        a = r["approved"]; mc = ai_label.money_check(items[r["key"]], every)
        opts = "".join(pick("f_" + k, v, [("yes", "예"), ("no", "아니요"), ("", "모름")], {True: "yes", False: "no", None: ""}[r["facts"][k]]) for k, v in ai_label.FACTS.items())
        state = f'<span class="good">승인됨: {a["final"]} ({E(a["by"])}, {a["at"]})</span>' if a else '<span class="need">내용이 바뀌어 다시 확인 필요</span>' if r["stale"] else "승인 전"
        vid = f' · <a href="https://studio.youtube.com/video/{E(r["video_id"])}/edit" target="_blank" rel="noreferrer">Studio에서 열기</a>' if r["video_id"] else " · 영상 번호 기록 없음"
        b.append(f'<div class="item"><h3>{E(r["title"][:70])}</h3><p class="sub">{r["kind"]} · {E(r["name"])}{" · 공개 " + E(r["publish_at"]) if r["publish_at"] else ""}{vid}</p><p><span class="tag {cls[r["verdict"]]}">{r["verdict"]}</span> → 추천 <b>{r["recommend"]}</b> · 확신 {r["confidence"]} · {state}</p>'
                 f'<details><summary>이유와 확인</summary><p style="margin-top:8px">쓴 AI: {E(", ".join(r["tools"]))}</p>' + ("<b>켜야 하는 이유</b>" + ul(r["why_on"]) if r["why_on"] else "") + ("<b>켜지 않아도 되는 이유</b>" + ul(r["why_off"]) if r["why_off"] else "") + ("<b>주의할 점</b>" + ul(r["risks"]) if r["risks"] else "")
                 + form("ai", opts + pick("final", "최종 선택", [("ON", "표시 ON"), ("OFF", "표시 OFF")], r["recommend"]) + WHO(), "확인하고 승인", True, id=r["key"])
                 + "<h3 style='margin-top:18px'>수익화 점검</h3><p class='sub'>유튜브가 심사로 정합니다. 이 표는 수익화를 보장하지 않습니다.</p>" + table(["항목", "결과", "이유"], [[E(x["item"]), f'<span class="tag {"good" if x["result"] == "통과" else "need"}">{x["result"]}</span>', E(x["why"])] for x in mc.values()]) + "</details></div>")
    return "".join(b)


def v_products(q):
    st = store.load("state", {}); al = money.summary()["by_product"]; b = ["<h1>상품</h1><p>원고가 한 글자라도 바뀌면 확인과 승인이 모두 풀립니다.</p>" + form("site", "", "판매 페이지 미리보기 새로 만들기")]
    for p in core.products():
        s, m, pub = core.stamps(p, st), core.missing(p, st), core.can_publish(p, st); v = al.get(p["id"], {})
        if p["stage"] == "공개 중":
            b.append(f'<div class="item"><h3>{E(p["name"])}</h3><p class="sub">무료 · 이미 공개 중 · <a href="{E(p["external_url"])}" target="_blank" rel="noreferrer">열기</a></p></div>'); continue
        has = bool(core.manuscript(p)); mark = lambda k: "아직" if not s[k] else f'{E(s[k]["by"])} {s[k]["at"][:10]}' if s[k]["valid"] else "내용이 바뀌어 풀림"
        links = [f'<a href="/site/{p["id"]}/index.html" target="_blank">판매 페이지 미리보기</a>'] if (store.OUT / "site" / p["id"]).exists() else []
        if s["pdf"]: links.insert(0, f'<a href="/pdf/{p["id"]}" target="_blank">PDF 보기 ({s["pdf"]["pages"]}쪽{", 초안" if s["pdf"].get("draft") else ""})</a>')
        b.append(f'<div class="item"><h3>{E(p["name"])}</h3><p class="sub">{E(p["tier"])} · {core.stage(p, st)} · 판매 {v.get("sales", 0)}건 · 환불 {v.get("refunds", 0)}건 · 매출 {won(v.get("revenue", 0))}</p><p>{E(p["description"])}</p><p>{" · ".join(links)}</p>'
                 + f'<details><summary>확인과 승인 ({len(m)}개 남음)</summary>{ul(m)}<p class="sub">원문 대조: {(st.get(p["id"], {}).get("source") or {}).get("at", "")[:10] + " Claude (변호사 검수 아님)" if core.source_ok(p, st) else "아직"}<br>대상: {E(p["audience"])}<br>해결하려는 것: {E(p["need"])}<br>차례: {E(" / ".join(p["toc"]))}<br>근거 판결: {E(", ".join(p["cases"]) or "없음")}<br>연결 영상: {E(", ".join(p["videos"]) or "없음")}<br>판매 주소: {E(p["sales_url"] or "아직 없음")}</p>'
                 + (table(["확인", "상태", ""], [[t, mark(k), form("stamp", WHO() + field("note", "메모", size=22, maxlength=300), t + "하기", k == "approve", k == "approve" and bool(m), id=p["id"], kind=k) + (form("unstamp", WHO(), "취소", id=p["id"], kind=k) if s[k] else "")] for k, t in core.STAMPS.items()]) + form("pdf", "", "PDF 만들기", id=p["id"]) if has else '<p class="sub">원고를 쓰면 확인 단추가 나옵니다.</p>')
                 + (f'<p class="sub">공개까지 남은 것: {E(" / ".join(pub))}</p>' if pub else '<p class="good">공개할 수 있습니다</p>') + "</details></div>")
    return "".join(b)


def v_cases(q):
    N = dict(names()); notes = store.load("case_notes", {}); b = ["<h1>판례와 상품 연결</h1><p>원문을 읽은 판결만 상품에 씁니다. 영상에는 분야가 맞는 자료만 권합니다.</p>"]
    for c in core.cases().values():
        n = notes.get(c["case_no"], {}); ok = c["source_status"] == "원문 확인"
        b.append(f'<div class="item"><h3>{E(c["title"])}</h3><p class="sub">{E(c["court"])} {c["decided"]} {c["case_no"]} · {E(c["case_name"] or "사건명 미기재")} · {E(c["field"])} · 연결 적합도 {c["fit"]} · <a href="{E(c["source_url"])}" target="_blank" rel="noreferrer">원문</a> · <span class="{"good" if ok else "need"}">{c["source_status"]}</span></p><p>{E(c["point"] or "원문을 읽기 전입니다")}</p>'
                 f'<p class="sub">무료: {E(", ".join(N[x] for x in c["free_products"]) or "없음")}<br>유료: {E(", ".join(N[x] for x in c["paid_products"]) or "없음")}</p><details><summary>시청자 반응 적기{" (질문 " + str(len(n["questions"])) + "개)" if n.get("questions") else ""}</summary>'
                 + form("case", pick("interest", "시청자 관심도", [("", "모름"), ("높음", "높음"), ("보통", "보통"), ("낮음", "낮음")], n.get("interest", "")) + f'<label style="flex:1 1 280px">댓글 질문 (한 줄에 하나, 이름·연락처는 적지 않기)<textarea name="questions" rows="3" maxlength="2000">{E(chr(10).join(n.get("questions", [])))}</textarea></label><label style="flex:1 1 220px">더 알고 싶어 하는 것<textarea name="needs" rows="3" maxlength="600">{E(n.get("needs", ""))}</textarea></label>', "저장", id=c["case_no"]) + "</details></div>")
    return "".join(b)


def v_money(q):
    today = store.now()[:10]; N = dict(names()); al = money.summary(); f = store.public("settings")["fees"]
    b = ["<h1>매출 장부</h1><p>손님 이름·메일·전화는 적지 않습니다. 숫자만 적어 주세요.</p><h2>돈 적기</h2>" + form("ledger", pick("kind", "종류", list(money.KINDS.items())) + field("day", "날짜", type="date", value=today, required="") + pick("product", "상품", [("", "상품 없음(광고·운영)")] + names()) + field("amount", "금액(원)", type="number", min=1, required="") + field("count", "건수", type="number", min=1, value=1) + field("memo", "메모", maxlength=100), "적기", True),
         "<h2>방문 적기</h2>" + form("traffic", field("day", "날짜", type="date", value=today, required="") + pick("product", "상품", names()) + field("visits", "페이지 방문", type="number", min=0, required="") + field("clicks", "링크 누름", type="number", min=0, value=0) + field("video", "영상 번호(선택)", maxlength=11, size=12), "적기", True),
         "<h2>상품별 수익</h2>" + table(["상품", "#방문", "#판매", "#전환율", "#매출", "#환불", "#비용", "#남은 돈"], [[E(N.get(k, k)), f"{v['visits']:,}", v["sales"], pct(v["conversion"]), won(v["revenue"]), won(v["refund"]), won(v["fee"] + v["ad"] + v["ops"]), won(v["net"])] for k, v in al["by_product"].items()]),
         f'<h2>한 건 팔 때 카드 수수료</h2><p>9,900원은 약 {won(money.estimated_fee(9900))}, 29,900원은 약 {won(money.estimated_fee(29900))}입니다. 토스페이먼츠 공개 요금 {f["card_rate"]:.1%}에 부가세를 더한 값이고({f["checked_on"]} 확인), 계약하면 달라질 수 있습니다.</p>',
         "<h2>최근 기록</h2>" + table(["날짜", "종류", "상품", "#금액", "#건수", "메모"], [[r["day"], money.KINDS[r["kind"]], E(N.get(r["product"], "")), won(r["amount"]), r["count"], E(r["memo"])] for r in sorted(money.ledger(), key=lambda r: r["day"], reverse=True)[:40]])]
    return "".join(b)


def v_risks(q):
    rs = core.risks(); s = core.seller(); n = sum(not r["done"] for r in rs); op = store.load("shop", {}).get("open")
    b = [f'<h1>출시 점검</h1><p>유료 상품은 아래가 모두 끝나야 팔 수 있습니다. 남은 것 {n}개.</p><p class="sub">법률정보라고 적어 두는 것만으로 책임이 없어지지 않습니다. 유료 자료는 변호사 검수 대신 Claude가 법·판결 원문과 대조합니다. 책임은 판매자에게 있습니다.</p>']
    for r in rs:
        d = r["done"]
        b.append(f'<div class="item"><h3>{E(r["title"])}</h3><p class="sub">{E(r["area"])} · 확인할 사람: {E(r["who"])}' + (f' · <a href="{E(r["source"])}" target="_blank" rel="noreferrer">근거</a>' if r["source"] else "") + f'</p><p>{E(r["why"])}</p>' + (f'<p class="good">끝남: {E(d["by"])} {d["at"][:10]} · {E(d["note"])}</p>' + form("risk", WHO(), "되돌리기", id=r["id"], undo=1) if d else form("risk", field("note", "어떻게 확인했나", size=34, maxlength=300, required="") + WHO(), "확인 끝", id=r["id"])) + "</div>")
    b.append("<h2>판매 페이지에 적을 판매자 정보</h2>" + form("seller", "".join(field(k, v, value=s.get(k, ""), maxlength=120) for k, v in core.SELLER.items()), "저장"))
    b.append(f'<h2>가게 문</h2><p>지금: <b>{"열림" if op else "닫힘"}</b>. 열어도 결제 서버가 따로 켜져 있어야 팔립니다.</p>' + form("shop", WHO(), "닫기" if op else "열기", False, not op and bool(n), open="" if op else 1))
    return "".join(b)


def v_report(q):
    fs = sorted(report.folder().glob("*.md"), reverse=True); yt = youtube.last(); b = ["<h1>주간 보고</h1>" + form("report", "", "이번 주 보고서 만들기", True) + '<p class="sub" style="margin-top:8px">유튜브 숫자를 새로 읽어서 20초쯤 걸립니다. 앞으로의 매출을 예측하지 않습니다.</p>']
    if yt: b += [f"<h2>{i}. {E(t)}</h2>{ul(xs)}" for i, (t, xs) in enumerate(report.sections(yt), 1)]
    return "".join(b) + ("<h2>저장된 보고서</h2>" + ul([f.name for f in fs]) if fs else "")


VIEW = {"": v_home, "ai": v_ai, "products": v_products, "cases": v_cases, "money": v_money, "risks": v_risks, "report": v_report}


# ── 단추 ──
def act(f):
    a, g = f.get("act"), lambda k, d="": f.get(k, d)
    if a == "youtube": youtube.pull(); return "유튜브 숫자를 새로 읽었습니다"
    if a == "ai":
        tri = {"yes": True, "no": False}
        r = ai_label.approve(g("id"), g("who"), g("final"), {k: tri.get(g("f_" + k)) for k in ai_label.FACTS}); return f"AI 표시 {r['final']}로 승인했습니다. Studio에서도 같은지 확인해 주세요"
    if a == "stamp":
        if g("kind") == "fact" and not core.missing(core.product(g("id"))): return "이미 확인됐습니다. PDF를 열어 본 뒤 승인해 주세요"  # 여러 번 눌러도 다시 만들지 않는다
        core.stamp(g("id"), g("kind"), g("who"), g("note"))
        if g("kind") != "fact" or not core.source_ok(core.product(g("id"))): return "기록했습니다"
        r = render.build(g("id")); pages.build(); return f"사실 확인을 기록하고 '초안' 표시를 뺀 PDF {r['pages']}쪽을 만들었습니다. PDF를 열어 본 뒤 승인해 주세요"
    if a == "unstamp": core.unstamp(g("id"), g("kind"), g("who")); return "취소했습니다"
    if a == "pdf": r = render.build(g("id")); pages.build(); return f"PDF {r['pages']}쪽을 만들었습니다" + (" (확인 전 초안)" if r["draft"] else "")
    if a == "site": return f"미리보기 {len(pages.build())}개를 만들었습니다. 인터넷에는 올리지 않았습니다"
    if a == "case":
        if g("id") not in core.cases(): raise ValueError("그런 판결이 없습니다")
        qs = [x.strip()[:200] for x in g("questions").splitlines() if x.strip()]
        if any("@" in x or sum(c.isdigit() for c in x) >= 10 for x in qs): raise ValueError("질문에 메일이나 전화번호가 들어 있습니다. 지우고 저장해 주세요")
        n = store.load("case_notes", {}); n[g("id")] = {"interest": g("interest"), "questions": qs, "needs": g("needs").strip()[:600], "at": store.now()}; store.save("case_notes", n); return "저장했습니다"
    if a == "ledger": money.add(g("kind"), g("day"), g("amount"), g("product"), g("count", "1"), g("memo")); return "장부에 적었습니다"
    if a == "traffic": money.add_traffic(g("day"), g("product"), g("visits"), g("clicks") or 0, g("video")); return "방문 수를 적었습니다"
    if a == "risk": core.check_risk(g("id"), g("who"), g("note"), g("undo") == "1"); return "기록했습니다"
    if a == "seller": store.save("seller", {k: g(k).strip()[:120] for k in core.SELLER}); return "저장했습니다"
    if a == "shop":
        who = store.human(g("who")); left = [r for r in core.risks() if r["must"] and not r["done"]]
        if g("open") and left: raise ValueError(f"출시 점검 {len(left)}개가 남아 열 수 없습니다")
        store.save("shop", {"open": g("open") == "1", "by": who, "at": store.now()}); return "바꿨습니다"
    if a == "report": return f"{report.make().name}을 만들었습니다"
    raise ValueError("모르는 단추입니다")


class H(BaseHTTPRequestHandler):
    server_version, sys_version = "biz", ""
    def log_message(self, *a): pass

    def send(self, code, body, kind="text/html; charset=utf-8", **h):
        body = body.encode() if isinstance(body, str) else body
        self.send_response(code)
        for k, v in {"Content-Type": kind, "Content-Length": len(body), "Cache-Control": "no-store", "X-Content-Type-Options": "nosniff", "X-Frame-Options": "DENY", "Referrer-Policy": "same-origin", **h}.items(): self.send_header(k.replace("_", "-"), str(v))
        self.end_headers(); self.wfile.write(body)

    def mine(self):  # 다른 웹사이트가 이 화면을 몰래 부르지 못하게 한다
        port = self.server.server_address[1]
        return self.headers.get("Host") in (f"127.0.0.1:{port}", f"localhost:{port}")

    def do_GET(self):
        u = urlparse(self.path); path = unquote(u.path).strip("/"); q = {k: v[0] for k, v in parse_qs(u.query).items()}
        if not self.mine(): return self.send(403, "no")
        if path.startswith("pdf/"):
            f = core.pdf_path(path[4:]) if path[4:] in dict(names()) else None
            return self.send(200, f.read_bytes(), "application/pdf") if f and f.exists() else self.send(404, "없음")
        if path.startswith("site/"):
            root = (store.OUT / "site").resolve(); f = (root / path[5:]).resolve()
            if not f.is_relative_to(root) or not f.is_file() or f.suffix not in (".html", ".png"): return self.send(404, "없음")
            return self.send(200, f.read_bytes(), "image/png" if f.suffix == ".png" else "text/html; charset=utf-8")
        if path not in VIEW: return self.send(404, "없는 화면입니다")
        try: body = VIEW[path](q)
        except Exception: traceback.print_exc(); body = '<p class="flash bad">화면을 만들지 못했습니다. 검은 창의 글을 Claude에게 보여 주세요.</p>'
        fl = f'<p class="flash {"bad" if q.get("bad") else ""}" role="status">{E(q["m"])}</p>' if q.get("m") else ""
        nav = "".join(f'<a href="/{k}"{" class=on aria-current=page" if k == path else ""}>{t}</a>' for k, t in TABS)
        self.send(200, f'<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{dict(TABS)[path]} | 도장찍기전에 관리</title><style>{CSS}</style></head><body><header><div><b>도장찍기전에 관리</b><nav>{nav}</nav></div></header><main>{fl}{body}</main><script>document.addEventListener("submit",e=>{{const b=e.target.querySelector("button");if(b)setTimeout(()=>{{b.disabled=true;b.textContent="하는 중… 10초쯤 기다려 주세요"}})}})</script></body></html>')

    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0); path = urlparse(self.path).path
        if not self.mine() or n > 60000: return self.send(403, "no")
        f = {k: v[0] for k, v in parse_qs(self.rfile.read(n).decode("utf-8"), keep_blank_values=True).items()}
        if not secrets.compare_digest(f.get("key", ""), KEY): return self.send(403, "화면을 새로 열고 다시 눌러 주세요")
        try:
            with LOCK: m, bad = act(f), ""
        except ValueError as e: m, bad = str(e), "&bad=1"
        except Exception: traceback.print_exc(); m, bad = "하지 못했습니다. 검은 창의 글을 Claude에게 보여 주세요", "&bad=1"
        back = path if path.strip("/") in VIEW else "/"
        self.send(303, "", Location=f"{back}?m={quote(m)}{bad}")


def serve(port=PORT):
    return ThreadingHTTPServer(("127.0.0.1", port), H)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); s = serve(); url = f"http://127.0.0.1:{PORT}"
    print("관리 화면:", url, "\n닫으려면 이 창을 닫으세요. 자료 위치:", store.private_dir())
    if "--no-open" not in sys.argv: webbrowser.open(url)
    s.serve_forever()
