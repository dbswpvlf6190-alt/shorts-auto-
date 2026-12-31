"""매출·비용 장부와 성과 계산. 적힌 숫자만 센다. 앞으로 얼마 벌지는 말하지 않는다."""
from datetime import date, timedelta
from . import core, store

KINDS = {"sale": "판매", "refund": "환불", "fee": "결제 수수료", "ad": "광고비", "ops": "운영비"}


def ledger():
    return store.load("ledger", [])


def _day(d):
    return date.fromisoformat(d).isoformat()


def add(kind, day, amount, product="", count=1, memo="", ref=""):
    amount, count = int(amount), int(count)
    if kind not in KINDS: raise ValueError("모르는 종류입니다")
    if amount <= 0 or count <= 0: raise ValueError("금액과 건수는 0보다 커야 합니다")
    if kind in ("sale", "refund"): core.product(product)
    elif product: core.product(product)
    if "@" in memo or sum(ch.isdigit() for ch in memo) >= 10: raise ValueError("메모에 메일이나 전화번호를 적지 말아 주세요")
    rows = ledger()
    if ref and any(r.get("ref") == ref and r["kind"] == kind for r in rows): return False
    if kind == "refund":
        s = summary(rows)["by_product"].get(product, {})
        if amount > s.get("revenue", 0) - s.get("refund", 0): raise ValueError("환불이 받은 돈보다 많습니다")
    rows.append({"kind": kind, "day": _day(day), "amount": amount, "product": product, "count": count, "memo": memo.strip()[:100], "ref": ref})
    store.save("ledger", rows); return True


def add_traffic(day, product, visits, clicks=0, video=""):
    core.product(product); visits, clicks = int(visits), int(clicks)
    if visits < 0 or clicks < 0: raise ValueError("숫자는 0 이상이어야 합니다")
    rows = [r for r in store.load("traffic", []) if (r["day"], r["product"], r["video"]) != (_day(day), product, video)]
    rows.append({"day": _day(day), "product": product, "visits": visits, "clicks": clicks, "video": video[:20]})
    store.save("traffic", rows)


def ratio(a, b):
    return a / b if b else None


def summary(rows=None, traffic=None, start="0000", end="9999"):
    rows = [r for r in (ledger() if rows is None else rows) if start <= r["day"] <= end]
    tr = [r for r in (store.load("traffic", []) if traffic is None else traffic) if start <= r["day"] <= end]
    t = dict.fromkeys(("revenue", "refund", "fee", "ad", "ops", "sales", "refunds", "visits", "clicks"), 0); by = {}
    empty = dict(t)
    for r in rows:
        key = {"sale": "revenue"}.get(r["kind"], r["kind"])
        for box in (t, by.setdefault(r["product"], dict(empty)) if r["product"] else {}):
            if box is t or r["product"]:
                box[key] += r["amount"]
                if r["kind"] in ("sale", "refund"): box["sales" if r["kind"] == "sale" else "refunds"] += r["count"]
    for r in tr:
        for box in (t, by.setdefault(r["product"], dict(empty))):
            box["visits"] += r["visits"]; box["clicks"] += r["clicks"]
    for b in (t, *by.values()):
        b["net"] = b["revenue"] - b["refund"] - b["fee"] - b["ad"] - b["ops"]
        b["aov"] = ratio(b["revenue"], b["sales"]); b["conversion"] = ratio(b["sales"], b["visits"]); b["refund_rate"] = ratio(b["refunds"], b["sales"])
    return {**t, "by_product": by}


def month(day=None):
    d = date.fromisoformat(day) if day else date.fromisoformat(store.now()[:10])
    return d.replace(day=1).isoformat(), ((d.replace(day=28) + timedelta(days=4)).replace(day=1) - timedelta(days=1)).isoformat()


def goal(day=None):
    """목표와 실제를 따로 돌려준다."""
    s = store.public("settings"); a, b = month(day); now = summary(start=a, end=b)
    price = {p["id"]: p["price"] for p in core.products()}
    done = {x["price"]: sum(v["sales"] - v["refunds"] for k, v in now["by_product"].items() if price.get(k) == x["price"]) for x in s["scenario"]}
    real = now["revenue"] - now["refund"]
    return {"goal": s["monthly_goal"], "scenario": s["scenario"], "scenario_total": sum(x["price"] * x["count"] for x in s["scenario"]),
            "actual": real, "rate": real / s["monthly_goal"], "actual_counts": done}


def estimated_fee(price):
    f = store.public("settings")["fees"]
    return round(price * f["card_rate"] * (1 + f["fee_vat"]))
