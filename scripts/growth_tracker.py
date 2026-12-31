"""성과 추적표 자동 채우기 (2026-12-31, 유튜브에는 읽기만). 매주 일요일에 돌린다.

  python scripts/growth_tracker.py            # docs/growth/PERFORMANCE_TRACKER.md 의 자동 구간을 새로 씀
  python scripts/growth_tracker.py --print    # 파일은 그대로 두고 화면에만

영상 종류: meta.json 의 youtube_id 로 찾고, 카드(evidence 있으면 증거형)·이야기형(format "story")·예전형으로 나눈다.
공개 3일이 안 된 영상은 뺀다. '안 넘기고 봄 %'와 롱폼 0:30 유지율은 이 도구가 못 읽으니 Studio에서 보고 손으로 적는다."""
import glob, json, os, re, statistics as st, sys
from datetime import datetime, timedelta, timezone
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASE, "scripts"))
if (sys.stdout.encoding or "").lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")
from googleapiclient.discovery import build  # noqa: E402
from youtube_upload import get_credentials  # noqa: E402
OUT = os.path.join(BASE, "docs", "growth", "PERFORMANCE_TRACKER.md")
A, B = "<!-- 자동:시작 -->", "<!-- 자동:끝 -->"
KST = timezone(timedelta(hours=9))


def kinds():
    k = {}
    for p in glob.glob(os.path.join(BASE, "input", "queue", "*", "meta.json")):
        try:
            m = json.load(open(p, encoding="utf-8"))
        except ValueError:
            continue
        mark = os.path.join(os.path.dirname(p), "youtube_uploaded.txt")
        vid = m.get("youtube_id") or (open(mark, encoding="utf-8").read().strip() if os.path.exists(mark) else "")
        f = m.get("format")
        if vid:
            k[vid] = "이야기형" if f == "story" else ("증거형 카드" if (m.get("card") or {}).get("evidence") else "카드") if f == "card" else "예전 쇼츠(43초)"
    return k


def secs(d):
    m = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", d or "")
    return sum(int(x or 0) * u for x, u in zip(m.groups(), (3600, 60, 1))) if m else 0


def main():
    y = build("youtube", "v3", credentials=get_credentials(), cache_discovery=False)
    ch = y.channels().list(part="statistics,contentDetails", mine=True).execute()["items"][0]
    now, vids, tok, k = datetime.now(timezone.utc), {}, None, kinds()
    while True:
        r = y.playlistItems().list(part="contentDetails", playlistId=ch["contentDetails"]["relatedPlaylists"]["uploads"], maxResults=50, pageToken=tok).execute()
        for v in y.videos().list(part="snippet,statistics,contentDetails,status", id=",".join(i["contentDetails"]["videoId"] for i in r["items"])).execute()["items"]:
            if v["status"]["privacyStatus"] == "public":
                t = datetime.fromisoformat(v["snippet"]["publishedAt"].replace("Z", "+00:00"))
                vids[v["id"]] = (t, int(v["statistics"].get("viewCount", 0)), secs(v["contentDetails"].get("duration")), v["snippet"]["title"])
        tok = r.get("nextPageToken")
        if not tok or min(t for t, *_ in vids.values()) < now - timedelta(days=95):
            break
    rec = {i: v for i, v in vids.items() if now - timedelta(days=90) <= v[0] <= now - timedelta(days=3)}
    s = ch["statistics"]; subs, total = int(s["subscriberCount"]), int(s["viewCount"])
    o = [f"기준 {now.astimezone(KST):%Y-%m-%d %H:%M}. 구독 **{subs:,}명**, 전체 조회 {total:,}회, 조회 1,000회당 구독 {subs / total * 1000:.2f}명", "",
         "| 최근 90일 (공개 3일 지난 것) | 편수 | 조회 중앙값 | 최고 | 1만 회 넘은 편 |", "|---|---|---|---|---|"]
    groups = {}
    for i, (t, v, d, _) in rec.items():
        groups.setdefault("롱폼" if d > 180 else k.get(i, "예전 쇼츠(43초)"), []).append(v)
    for g, vs in sorted(groups.items()):
        o.append(f"| {g} | {len(vs)} | {int(st.median(vs)):,}회 | {max(vs):,}회 | {sum(v >= 10000 for v in vs)} |")
    o += ["", "많이 본 5편:"] + [f"- {v:,}회 · {t.astimezone(KST):%m/%d} · {n[:50]}" for t, v, d, n in sorted(rec.values(), key=lambda x: -x[1])[:5]]
    block = "\n".join(o); print(block)
    if "--print" in sys.argv:
        return
    txt = open(OUT, encoding="utf-8").read()
    if A not in txt or B not in txt:
        sys.exit("자동 구간 표시가 없어 파일을 고치지 않음")
    row = f"| {now.astimezone(KST):%Y-%m-%d} | {subs} | {total} | |"
    txt = txt[:txt.index(A) + len(A)] + "\n" + block + "\n" + txt[txt.index(B):]
    if f"| {now.astimezone(KST):%Y-%m-%d} |" not in txt:
        txt = txt.replace("<!-- 기록:끝 -->", row + "\n<!-- 기록:끝 -->")
    open(OUT, "w", encoding="utf-8", newline="\n").write(txt)


main()
