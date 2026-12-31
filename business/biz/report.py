"""매주 경영 보고서. 있는 숫자만 적고, 근거가 모자라면 모자라다고 적는다. 매출 예측은 하지 않는다.

  python -m business.biz.report         # 유튜브 숫자를 새로 읽고 이번 주 보고서를 저장"""
import re, statistics as st, sys
from datetime import date, timedelta
from . import core, money, store, youtube

FIELDS = {"유언·상속": r"유언|상속|부의금|유류분", "증여": r"증여|물려", "집 세금": r"종부세|재산세|양도세|취득세|보유세|공시|집 팔|집값", "부동산 계약": r"계약금|계약서|재건축|분양", "전월세": r"전세|월세|세입자|보증금", "대출": r"대출|DSR|금리",
          "가족·돈": r"이혼|각서|차용증|부양|자녀공제|연말정산"}
TO_CASE = {"유언·상속": ("유언", "상속"), "부동산 계약": ("부동산 계약",), "전월세": ("전월세",), "가족·돈": ("가족·돈",)}
ASK = re.compile(r"\?|나요|까요|인가요|건가요|되나|하나요|궁금|어떻게|알려")
MIN_N = 3


def fields(yt):
    """제목 낱말로 분야를 나눠 영상 한 편의 가운데값 조회를 잰다"""
    g = {}
    for r in yt["month"]:
        t = yt["names"].get(r["video"], "")
        for f, p in FIELDS.items():
            if re.search(p, t):
                g.setdefault(f, []).append(r["views"]); break
    return sorted(((f, len(v), int(st.median(v))) for f, v in g.items()), key=lambda x: (-(x[1] >= MIN_N), -x[2]))


def questions(yt):
    since = (date.fromisoformat(store.now()[:10]) - timedelta(90)).isoformat(); g = {}
    for no, v in store.load("case_notes", {}).items():  # 사장님이 관리 화면에 직접 적은 질문
        c = core.cases().get(no); f = next((k for k, x in TO_CASE.items() if c and c["field"] in x), "기타")
        if v.get("questions"): g.setdefault(f, []).extend(v["questions"])
    for c in yt.get("comments") or []:
        if c["day"] >= since and ASK.search(c["text"]):
            f = next((f for f, p in FIELDS.items() if re.search(p, c["text"] + yt["names"].get(c["video"], ""))), "기타")
            g.setdefault(f, []).append(c["text"].replace("\n", " ")[:80])
    return sorted(g.items(), key=lambda x: -len(x[1]))


def todo():
    """막혀 있는 순서대로 세 가지"""
    out, st_ = [], store.load("state", {})
    for p in core.products():
        if p["stage"] != "공개 중" and core.manuscript(p):
            s = core.stage(p, st_)
            if s != "승인됨": out.append((0 if p["tier"] == "무료" else 1, f"'{p['name']}' {s}: {core.missing(p, st_)[0]}"))
    left = [r["title"] for r in core.risks() if r["must"] and not r["done"]]
    if left: out.append((2, f"출시 점검 {len(left)}개 남음. 먼저 '{left[0]}'"))
    if not store.load("traffic", []): out.append((1, "무료 점검표 방문 수를 관리 화면에 적기(아직 기록 없음)"))
    return [t for _, t in sorted(out, key=lambda x: x[0])][:3]


def sections(yt):
    name = lambda v: yt["names"].get(v, v); n = lambda x: f"{x:,}"; pc = lambda x: "자료 없음" if x is None else f"{x:.1%}"
    end = date.fromisoformat(store.now()[:10]); wk = money.summary(start=(end - timedelta(6)).isoformat(), end=end.isoformat()); P = {p["id"]: p for p in core.products()}
    subs = sorted((r for r in yt["week"] if r["subscribersGained"] > 0), key=lambda r: -r["subscribersGained"])[:3]; fs, qs, g = fields(yt), questions(yt), money.goal()
    solid = [f for f in fs if f[1] >= MIN_N]; used = {c["case_no"] for c in core.cases().values() if c["videos"]}
    recs = [f"{c['title']} ({c['case_no']}): '{f}' 분야가 {k}편 가운데값 {n(m)}회" for f, k, m in solid for c in core.cases().values()
            if c["field"] in TO_CASE.get(f, ()) and c["fit"] == "높음" and c["source_status"] == "원문 확인" and c["case_no"] not in used][:3]
    all_time = money.summary()["by_product"]
    weak = [f"{P[k]['name']}: 방문 {n(v['visits'])}명, 판매 0건" for k, v in all_time.items() if P[k]["price"] and v["visits"] >= 100 and not v["sales"]]
    ideas = [f"'{f}' 질문 {len(q)}개. 무료 자료로 먼저 반응 보기" for f, q in qs if f != "기타" and len(q) >= MIN_N]
    return [("이번 주 조회수 상위 영상", [f"{name(r['video'])[:44]}: {n(r['views'])}회, 평균 {r['averageViewPercentage']:.0f}% 시청" for r in yt["week"][:5]] or ["자료 없음"]),
            ("구독자 증가가 높았던 영상", [f"{name(r['video'])[:44]}: +{r['subscribersGained']}명" for r in subs] or ["늘어난 영상이 없습니다"]),
            ("댓글에서 반복되는 질문", [f"{f} {len(q)}개. 예: {q[0]}" for f, q in qs[:4]] or ["지금 로그인 권한으로는 댓글을 읽지 못합니다. 관리 화면 '판례 연결'에 적어 두면 여기에 모입니다" if yt.get("comments") is None else "최근 90일 질문 댓글이 없습니다"]),
            ("관심도가 높은 분야", [f"{f}: {k}편, 가운데값 {n(m)}회" + ("" if k >= MIN_N else " (편수가 적어 참고만)") for f, k, m in fs[:5]] or ["자료 없음"]),
            ("상품별 방문자와 구매 전환율", [f"{P[k]['name']}: 방문 {n(v['visits'])}, 판매 {n(v['sales'])}, 전환율 {pc(v['conversion'])}" for k, v in wk["by_product"].items()] or ["이번 주 기록이 없습니다"]),
            ("판매가 부진한 상품", weak or ["판단할 자료가 없습니다(방문 100명이 넘은 상품만 봅니다)"]),
            ("다음 주 제작 추천 콘텐츠", recs or ["분야별 영상이 3편 이상 쌓이면 추천합니다"]),
            ("신규 상품 아이디어", ideas or ["같은 분야 질문이 3개 이상 모이면 제안합니다"]),
            ("월 매출 목표 달성률", [f"목표 {n(g['goal'])}원", f"실제 {n(g['actual'])}원 ({g['rate']:.1%})"]),
            ("다음 주 우선순위 3개", todo() or ["막힌 일이 없습니다"])]


def folder():
    d = store.private_dir() / "주간보고"; d.mkdir(exist_ok=True); return d


def make(yt=None):
    yt = yt or youtube.pull(); out = folder() / f"{store.now()[:10]}_주간보고.md"
    out.write_text(f"# 도장찍기전에 주간 보고 ({store.now()[:10]})\n\n유튜브 숫자는 최근 9일, 분야는 최근 {yt['days']}일 기준입니다. 읽은 때: {yt['at']}\n\n" +
                   "\n".join(f"## {i}. {t}\n\n" + "\n".join(f"- {x}" for x in xs) + "\n" for i, (t, xs) in enumerate(sections(yt), 1)), encoding="utf-8")
    return out


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); print(make().read_text(encoding="utf-8"))
