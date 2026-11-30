"""유튜브 제목 A/B(전후 비교) 시험 — docs/youtube_delegation.md 위임 범위.

python scripts/ab_title.py apply <영상ID> "<새 제목>" [--meta input/longform/XX/meta.json]
    → 현재 제목을 docs/ab_tests.json에 기록(되돌리기용)하고 새 제목으로 바꾼다. meta가 있으면 upload.title도 맞춘다.
python scripts/ab_title.py check
    → 시험마다 바꾸기 전 7일 vs 후 7일(아직이면 지금까지 일수) 검색 유입·전체 조회·평균 시청(초)을 보여 준다.
python scripts/ab_title.py revert <영상ID>
    → 원래 제목으로 되돌린다.
클릭률·노출은 API로 안 나와서(Studio 전용) 제목 시험은 '유튜브 검색 유입(YT_SEARCH)'을 주 지표로 본다.
"""
import json
import os
import sys
from datetime import date, timedelta

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG = os.path.join(BASE, "docs", "ab_tests.json")


def _svc():
    c = Credentials.from_authorized_user_file(os.path.join(BASE, "credentials", "token.json"))
    return build("youtube", "v3", credentials=c), build("youtubeAnalytics", "v2", credentials=c)


def _load():
    try:
        with open(LOG, encoding="utf-8") as f:
            return json.load(f)
    except OSError:
        return []


def _save(rows):
    with open(LOG, "w", encoding="utf-8", newline="\n") as f:
        json.dump(rows, f, ensure_ascii=False, indent=1)


def _set_title(yt, vid, title):
    v = yt.videos().list(part="snippet", id=vid).execute()["items"][0]
    old = v["snippet"]["title"]
    sn = {k: v["snippet"][k] for k in ("title", "description", "categoryId", "tags", "defaultLanguage") if k in v["snippet"]}
    sn["title"] = title
    yt.videos().update(part="snippet", body={"id": vid, "snippet": sn}).execute()
    return old


def apply(vid, title, meta=None):
    assert len(title) <= 100, f"제목 {len(title)}자 — 100자 이하"
    rows = _load()
    if any(r["video"] == vid and not r.get("ended") for r in rows):
        raise SystemExit(f"{vid}는 이미 시험 중 — 한 영상에 시험 하나씩")
    yt, _ = _svc()
    old = _set_title(yt, vid, title)
    today = date.today().isoformat()
    rows.append({"video": vid, "kind": "title", "start": today, "before": old, "after": title, "meta": meta})
    _save(rows)
    if meta:
        p = os.path.join(BASE, meta)
        with open(p, encoding="utf-8") as f:
            m = json.load(f)
        up = m.setdefault("upload", {})
        up[f"title_before_{today.replace('-', '')[4:]}"] = old
        up["title"] = title
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            json.dump(m, f, ensure_ascii=False, indent=2)
    print(f"{vid} 제목 변경\n  전: {old}\n  후: {title}")


def _stats(an, vid, start, end):
    if end < start:
        return None
    q = dict(ids="channel==MINE", startDate=start.isoformat(), endDate=end.isoformat(), filters=f"video=={vid}")
    src = an.reports().query(dimensions="insightTrafficSourceType", metrics="views", **q).execute().get("rows", [])
    tot = (an.reports().query(metrics="views,averageViewDuration", **q).execute().get("rows") or [[0, 0]])[0]
    return {"days": (end - start).days + 1, "search": sum(r[1] for r in src if r[0] == "YT_SEARCH"),
            "views": tot[0], "avg_sec": tot[1]}


def check():
    _, an = _svc()
    last = date.today() - timedelta(days=2)  # 분석 데이터는 1~2일 늦게 들어옴
    for r in _load():
        s = date.fromisoformat(r["start"])
        before = _stats(an, r["video"], s - timedelta(days=7), s - timedelta(days=1))
        after = _stats(an, r["video"], s, min(s + timedelta(days=6), last))
        state = "끝남 " + r["ended"] if r.get("ended") else ("판정 가능" if after and after["days"] >= 7 else "진행 중")
        print(f"[{state}] {r['video']} {r['start']} 시작 — {r['after'][:40]}")
        print(f"   전 7일: {before}\n   후   : {after}")


def revert(vid):
    rows = _load()
    r = next(x for x in rows if x["video"] == vid and not x.get("ended"))
    yt, _ = _svc()
    _set_title(yt, vid, r["before"])
    r["ended"] = date.today().isoformat()
    r["result"] = "되돌림"
    _save(rows)
    print(f"{vid} 원래 제목으로: {r['before']}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    a = sys.argv[1:]
    if a and a[0] == "apply":
        meta = a[a.index("--meta") + 1] if "--meta" in a else None
        apply(a[1], a[2], meta)
    elif a and a[0] == "revert":
        revert(a[1])
    else:
        check()
