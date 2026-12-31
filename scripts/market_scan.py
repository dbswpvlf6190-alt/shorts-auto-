"""한국 유튜브 시장 조사 (2026-12-31, 읽기 전용). 분야별 검색 → 영상·채널 공개 숫자를 모아 '구독자 대비 조회수'가 높은 영상을 찾는다.

  python scripts/market_scan.py --out <폴더>            # 8개 분야 전부 (검색 54회, 하루 할당량 10,000 중 약 5,500)
  python scripts/market_scan.py --only E --out <폴더>   # 한 분야만 (약 620)

숫자는 유튜브 API가 준 공개 값 그대로다. 시청 유지율·연령·수익은 남의 채널 것이라 알 수 없다.
검색 결과 표본이라 분야 전체를 대표하지 않는다(많이 본 영상 쪽으로 치우침)."""
import argparse, collections, json, os, re, statistics as st, sys
from datetime import datetime, timedelta, timezone
from concurrent.futures import ThreadPoolExecutor
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASE, "scripts"))
if (sys.stdout.encoding or "").lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")
from googleapiclient.discovery import build  # noqa: E402
from youtube_upload import get_credentials  # noqa: E402

FIELDS = {
    "A 실화·사건": ["실화 사건 이야기", "충격 실화 사연", "사건 파일 범죄 실화"],
    "B 사회·심리": ["인간 심리 이야기", "사회 문제 이유 분석", "심리학 인간관계"],
    "C 돈·부자와 가난": ["부자와 가난한 사람 차이", "돈 모으는 법 소비 습관", "노후 파산 이유"],
    "D 역사·미스터리": ["역사 미스터리", "한국사 숨겨진 이야기", "세계 미스터리 실화"],
    "E 계약·사기·소비자 피해": ["전세사기 수법", "계약서 특약 주의", "사기 당한 사연 소비자 피해"],
    "F 선택과 후회": ["인생 후회 선택", "노후 후회하는 것", "상속 자식 갈등 사연"],
    "G 몰랐던 정보": ["사람들이 모르는 사실", "왜 그럴까 숨은 이유", "알아두면 쓸모있는 생활 법률"],
    "H 가족·돈·도장 이야기": ["상속 유언장 자식 사연", "유류분 소송 형제 재산 싸움", "각서 도장 찍은 사연", "연대보증 가족 돈 사연", "부모 재산 증여 후 자식", "변호사 판결 실화 사건"],
}


def secs(d):
    m = re.match(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", d or "")
    return sum(int(x or 0) * k for x, k in zip(m.groups(), (86400, 3600, 60, 1))) if m else 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True); ap.add_argument("--only", default=""); ap.add_argument("--days", type=int, default=180)
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
    creds = get_credentials()
    after = (datetime.now(timezone.utc) - timedelta(days=a.days)).strftime("%Y-%m-%dT00:00:00Z")

    def search(job):
        f, q, dur = job
        r = build("youtube", "v3", credentials=creds, cache_discovery=False).search().list(
            part="id", type="video", q=q, order="viewCount", publishedAfter=after, regionCode="KR",
            relevanceLanguage="ko", videoDuration=dur, maxResults=50).execute()
        return f, [i["id"]["videoId"] for i in r["items"]]

    jobs = [(f, q, d) for f, qs in FIELDS.items() if f.startswith(a.only) for q in qs for d in ("short", "medium")]
    field = {}
    with ThreadPoolExecutor(4) as ex:
        for f, ids in ex.map(search, jobs):
            for i in ids:
                field.setdefault(i, f)
    y = build("youtube", "v3", credentials=creds, cache_discovery=False)
    vids, ids = [], list(field)
    for i in range(0, len(ids), 50):
        for v in y.videos().list(part="snippet,statistics,contentDetails", id=",".join(ids[i:i + 50])).execute()["items"]:
            s = v["snippet"]
            if len(re.findall("[가-힣]", s["title"])) < 4:
                continue
            vids.append(dict(id=v["id"], field=field[v["id"]], title=s["title"], ch=s["channelId"], date=s["publishedAt"][:10],
                             sec=secs(v["contentDetails"].get("duration")), views=int(v["statistics"].get("viewCount", 0)),
                             comments=int(v["statistics"].get("commentCount", 0))))
    chans, cid = {}, sorted({v["ch"] for v in vids})
    for i in range(0, len(cid), 50):
        for c in y.channels().list(part="snippet,statistics", id=",".join(cid[i:i + 50]), maxResults=50).execute()["items"]:
            t = c["statistics"]
            chans[c["id"]] = dict(name=c["snippet"]["title"], since=c["snippet"]["publishedAt"][:10], subs=int(t.get("subscriberCount", 0)),
                                  videos=int(t.get("videoCount", 0)), total=int(t.get("viewCount", 0)))
    for v in vids:
        c = chans.get(v["ch"], {}); v["subs"] = c.get("subs", 0); v["name"] = c.get("name", "?")
        v["ratio"] = round(v["views"] / v["subs"], 1) if v["subs"] >= 100 else None
    json.dump(dict(date=datetime.now().isoformat(), days=a.days, videos=vids, channels=chans),
              open(os.path.join(a.out, "market_scan.json"), "w", encoding="utf-8"), ensure_ascii=False)
    for f in FIELDS:
        g = [v for v in vids if v["field"] == f]
        if not g:
            continue
        for lab, h in (("쇼츠(3분 이하)", [v for v in g if v["sec"] <= 180]), ("긴 영상", [v for v in g if v["sec"] > 180])):
            if h:
                small = [v for v in h if v["subs"] <= 50000]
                print(f"## {f} | {lab} {len(h)}편, 조회 중앙값 {int(st.median(v['views'] for v in h)):,}, 구독 5만 이하 채널 영상 {len(small)}편(10만 회 넘김 {sum(v['views'] >= 1e5 for v in small)}편)")
        by = collections.defaultdict(list)
        for v in g:
            by[v["ch"]].append(v)
        for c, vs in sorted(by.items(), key=lambda kv: -sum(v["views"] for v in kv[1]))[:14]:
            i = chans.get(c, {}); print(f"  채널 {i.get('name')} | 구독 {i.get('subs'):,} | 영상 {i.get('videos')} | 표본 {len(vs)}편 최고 {max(v['views'] for v in vs):,} | {c}")
        for v in sorted([v for v in g if v["ratio"] and v["subs"] <= 100000], key=lambda v: -v["views"])[:8]:
            print(f"  작은채널 {v['views']:,}회 ({v['ratio']}배, 구독 {v['subs']:,}) {v['sec']}초 {v['date']} [{v['name']}] {v['title'][:70]} | {v['id']}")


main()
