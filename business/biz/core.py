"""상품·판례 자료 검사와 승인 문. 판매 가능 여부는 항상 여기서 계산한다(어디에도 '판매 가능'이라고 저장하지 않는다)."""
import hashlib, json, re
from . import store

CASE_NO = re.compile(r"(?<![\d가-힣])\d{2,4}\s?(?:가합|가단|나|다|도|두|누|므|브|스|그|마|카|헌가|헌바|헌마)\s?\d+")
LAW = re.compile(r"(?:민법|상법|소송법|주택임대차보호법|국세기본법|공증인법|상속세 및 증여세법)\s?제\d+조(?:의\d+)?")
TODO = re.compile(r"\[검수필요:\s*([^\]]+)\]")
BANNED = ["무조건", "100%", "완벽하게", "이것만 알면", "반드시 이", "절대 안", "보장합니다", "보장해", "유일한", "국내 최초", "최고의", "땅을 치고", "큰일", "망합니다",
          "모르면 당", "손해 봅니다", "상담해 드", "대신 써 드", "작성해 드"]
OTHER_BIZ = re.compile("사주|saju|띠별|신년운세", re.I)
STAMPS = {"fact": "사실 확인", "approve": "판매 승인"}
NEED = ("name", "description", "audience", "need", "toc", "tier")


def products():
    return store.public("products")


def cases():
    return {c["case_no"]: c for c in store.public("cases")}


def product(pid):
    p = next((x for x in products() if x["id"] == pid), None)
    if not p:
        raise ValueError("그런 상품이 없습니다")
    return p


def source_path(p):
    c = p.get("content")
    if not c:
        return None
    return store.private_dir() / "원고" / c.split(":", 1)[1] if c.startswith("private:") else store.BIZ / c


def manuscript(p):
    s = source_path(p)
    return s.read_text(encoding="utf-8") if s and s.exists() else ""


def pdf_path(pid):
    return store.private_dir() / "PDF" / f"{pid}.pdf"


def squash(no):
    return re.sub(r"\s", "", no)


def fingerprint(p):
    """원고, 파는 조건, 근거 판결이 하나라도 바뀌면 달라지는 지문"""
    cs = cases()
    basis = [manuscript(p), {k: p.get(k) for k in ("name", "price", "description", "audience", "toc", "cases", "laws")},
             [{k: cs.get(n, {}).get(k) for k in ("case_no", "decided", "point", "source_status", "source_url")} for n in p["cases"]]]
    return hashlib.sha256(json.dumps(basis, ensure_ascii=False, sort_keys=True).encode()).hexdigest()


def file_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.exists() else ""


def problems(p):
    """기계가 찾을 수 있는 문제. 비어 있어도 '검증 완료'가 아니라 '기계가 찾은 문제가 없음'일 뿐이다."""
    out, cs, text = [], cases(), manuscript(p)
    out += [f"빈 항목: {k}" for k in NEED if not p.get(k)]
    if p["tier"] != "무료" and p["price"] not in (9900, 29900):
        out.append("가격이 정해진 두 단계(9,900원·29,900원)가 아닙니다")
    for n in p["cases"]:
        if n not in cs:
            out.append(f"등록되지 않은 판결: {n}")
        elif cs[n]["source_status"] != "원문 확인":
            out.append(f"원문을 읽지 않은 판결: {n}")
    if not text:
        return out + ["원고가 아직 없습니다"]
    linked = {squash(n) for n in p["cases"]}
    out += [f"상품에 연결하지 않은 판결이 원고에 있음: {n}" for n in sorted({squash(x) for x in CASE_NO.findall(text)} - linked)]
    laws = {squash(x) for x in p.get("laws", [])}
    out += [f"조문 목록에 없는 법 조항이 원고에 있음: {n}" for n in sorted({squash(x) for x in LAW.findall(text)} - laws)]
    out += [f"과장·공포·상담 표현: {w}" for w in BANNED if w in text or w in p["description"]]
    if OTHER_BIZ.search(text + json.dumps(p, ensure_ascii=False)):
        out.append("다른 사업(사주랩) 내용이 섞여 있습니다")
    return out


def todos(p):
    return TODO.findall(manuscript(p))


def stamps(p, state=None):
    """유효한 확인만 돌려준다. 내용이 바뀐 확인은 stale로 표시한다."""
    s = (state if state is not None else store.load("state", {})).get(p["id"], {})
    fp, out = fingerprint(p), {}
    pdf = s.get("pdf") or {}
    pdf_ok = bool(pdf and pdf.get("fp") == fp and pdf.get("sha") == file_hash(pdf_path(p["id"])))
    for k in STAMPS:
        v = s.get(k)
        ok = bool(v and v["fp"] == fp and (k != "approve" or (pdf_ok and v.get("pdf") == pdf["sha"])))
        out[k] = {**v, "valid": ok} if v else None
    return {**out, "pdf": {**pdf, "valid": pdf_ok} if pdf else None}


def source_ok(p, state=None):
    """법·판결 원문과 대조한 기록이 지금 원고의 것인지. 변호사 검수가 아니다(2026-12-31 사장님: 검수 대신 Claude가 원문 대조)."""
    return ((state if state is not None else store.load("state", {})).get(p["id"], {}).get("source") or {}).get("fp") == fingerprint(p)


def record_source(pid, note):
    """Claude가 원문을 한 줄씩 대조한 뒤에만 남긴다. 사람의 확인·승인을 대신하지 않는다."""
    p, st = product(pid), store.load("state", {})
    if problems(p) or todos(p):
        raise ValueError("먼저 고쳐야 합니다: " + " / ".join((problems(p) + todos(p))[:4]))
    st.setdefault(pid, {})["source"] = {"by": "Claude 원문 대조", "at": store.now(), "note": note, "fp": fingerprint(p)}
    store.save("state", st)


def good(s, k):
    return bool(s.get(k) and s[k]["valid"])


def missing(p, state=None):
    """승인 단추를 누르기 전에 남은 일"""
    s, m = stamps(p, state), [*problems(p)]
    m += [f"원고에 남은 검수 표시: {t}" for t in todos(p)]
    if not good(s, "fact"):
        m.append("사실 확인(사람)이 필요합니다")
    if not source_ok(p, state):
        m.append("법·판결 원문 대조가 필요합니다 (Claude에게 시켜 주세요)")
    if not good(s, "pdf"):
        m.append("PDF를 새로 만들어야 합니다")
    elif s["pdf"].get("draft"):
        m.append("PDF에 '확인 전' 표시가 있습니다. 사실 확인 뒤 'PDF 만들기'를 눌러 주세요")
    return m


def stage(p, state=None):
    if p["stage"] == "공개 중":
        return "공개 중"
    s = stamps(p, state)
    if good(s, "approve"): return "승인됨"
    if not manuscript(p): return "기획"
    if not source_ok(p, state): return "초안(원문 대조 대기)"
    return "PDF·승인 대기" if good(s, "fact") else "초안(사실 확인 대기)"


def stamp(pid, kind, who, note=""):
    """사람이 관리 화면에서만 부른다."""
    if kind not in STAMPS:
        raise ValueError("모르는 확인 종류입니다")
    who, p, st = store.human(who), product(pid), store.load("state", {})
    if kind == "approve":
        m = missing(p, st)
        if m:
            raise ValueError("아직 승인할 수 없습니다: " + " / ".join(m[:4]))
    elif problems(p):
        raise ValueError("먼저 고쳐야 합니다: " + " / ".join(problems(p)[:4]))
    rec = {"by": who, "at": store.now(), "note": note.strip()[:300], "fp": fingerprint(p)}
    if kind == "approve":
        rec["pdf"] = file_hash(pdf_path(pid))
    st.setdefault(pid, {})[kind] = rec
    st.setdefault("_log", []).append({"id": pid, "what": STAMPS[kind], "by": who, "at": rec["at"]})
    store.save("state", st)
    return rec


def unstamp(pid, kind, who):
    st = store.load("state", {}); who = store.human(who)
    if st.get(pid, {}).pop(kind, None):
        st.setdefault("_log", []).append({"id": pid, "what": STAMPS.get(kind, kind) + " 취소", "by": who, "at": store.now()})
        store.save("state", st)


def risks():
    done = store.load("risks", {})
    return [{**r, "done": done.get(r["id"])} for r in store.public("risks")]


def check_risk(rid, who, note, undo=False):
    if rid not in {r["id"] for r in store.public("risks")}:
        raise ValueError("모르는 점검 항목입니다")
    who, d = store.human(who), store.load("risks", {})
    if undo:
        d.pop(rid, None)
    else:
        if len(note.strip()) < 4:
            raise ValueError("어떻게 확인했는지 적어 주세요")
        d[rid] = {"by": who, "at": store.now(), "note": note.strip()[:300]}
    store.save("risks", d)


SELLER = {"company": "상호", "owner": "대표자", "address": "주소", "phone": "전화", "email": "메일", "biz_no": "사업자등록번호", "mail_order": "통신판매업 신고(또는 면제 사유)"}


def seller():
    return store.load("seller", {})


def can_publish(p, state=None):
    """무료는 승인만, 유료는 승인 + 판매자 정보 + 점검 전부 + 사장님이 가게를 열었을 때"""
    why = []
    if not good(stamps(p, state), "approve"):
        why.append("판매 승인 전")
    if p["tier"] != "무료":
        left = [r["title"] for r in risks() if r["must"] and not r["done"]]
        if left: why.append(f"출시 점검 {len(left)}개 남음")
        gone = [v for k, v in SELLER.items() if not seller().get(k)]
        if gone: why.append("판매자 정보 빈칸: " + ", ".join(gone))
        if not store.load("shop", {}).get("open"): why.append("가게 문이 닫혀 있음")
    return why


def suggest(field, state=None):
    """영상 분야에 맞는 상품만 권한다. 맞는 게 없으면 빈 목록(억지로 링크를 넣지 않는다)."""
    hit = {}
    for c in cases().values():
        if c["field"] == field and c["fit"] in ("높음", "보통"):
            for x in c["free_products"] + c["paid_products"]:
                hit[x] = max(hit.get(x, 0), 2 if c["fit"] == "높음" else 1)
    return [product(k) for k, _ in sorted(hit.items(), key=lambda x: -x[1])]


def validate_all():
    """자료 파일이 서로 맞는지(영문 표시는 개발용). 문제 목록을 돌려준다."""
    bad, cs, ps = [], cases(), products(); ids = [p["id"] for p in ps]
    if len(ids) != len(set(ids)): bad.append("상품 id 중복")
    for c in cs.values():
        bad += [f"{c['case_no']}: 없는 상품 {x}" for x in c["free_products"] + c["paid_products"] if x not in ids]
        if c["source_status"] == "원문 확인" and not (c["source_url"].startswith("https://") and c["checked_on"] and c["decided"]):
            bad.append(f"{c['case_no']}: 원문 확인인데 주소·확인일·판결일이 비어 있음")
        if c["source_status"] != "원문 확인" and (c["paid_products"] or c["free_products"]):
            bad.append(f"{c['case_no']}: 원문 미확인인데 상품에 연결됨")
        bad += [f"{c['case_no']} ↔ {x} 연결이 한쪽에만 있음" for x in c["free_products"] + c["paid_products"] if x in ids and c["case_no"] not in product(x)["cases"]]
    for p in ps:
        bad += [f"{p['id']}: {x}" for x in problems(p) if x != "원고가 아직 없습니다"]
        bad += [f"{p['id']} ↔ {n} 연결이 한쪽에만 있음" for n in p["cases"] if n in cs and p["id"] not in cs[n]["free_products"] + cs[n]["paid_products"]]
    return bad
