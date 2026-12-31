"""유튜브 숫자 읽기(읽기만). 결과는 output/business/youtube.json (git 제외)

  python -m business.biz.youtube"""
import json, sys
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from . import store
sys.path.insert(0, str(store.ROOT / "scripts"))
FILE = store.OUT / "youtube.json"
SRC = {"SHORTS": "쇼츠 화면", "YT_SEARCH": "유튜브 검색", "RELATED_VIDEO": "추천 영상", "SUBSCRIBER": "구독·홈", "YT_CHANNEL": "채널 페이지", "EXT_URL": "외부", "NO_LINK_OTHER": "기타", "YT_OTHER_PAGE": "유튜브 다른 화면",
       "NOTIFICATION": "알림", "END_SCREEN": "끝 화면", "PLAYLIST": "재생목록", "SHORTS_CONTENT_LINKS": "쇼츠 링크"}


def comments(mk):
    """최근 댓글 글자만 가져온다. 쓴 사람 이름은 저장하지 않는다. 로그인 권한에 댓글이 없으면 None(2026-12-31 현재 없음)."""
    from googleapiclient.errors import HttpError
    ch = mk("youtube", "v3").channels().list(part="id", mine=True).execute()["items"][0]["id"]
    try:
        r = mk("youtube", "v3").commentThreads().list(part="snippet", allThreadsRelatedToChannelId=ch, maxResults=100, order="time").execute()
    except HttpError as e:
        if e.resp.status == 403:
            return None
        raise
    c = [i["snippet"]["topLevelComment"]["snippet"] for i in r.get("items", []) if i["snippet"]["topLevelComment"]["snippet"].get("authorChannelId", {}).get("value") != ch]
    return [{"text": x["textOriginal"][:300], "video": x.get("videoId", ""), "day": x["publishedAt"][:10]} for x in c]


def pull(days=28):
    from googleapiclient.discovery import build
    from youtube_upload import get_credentials
    cr = get_credentials(); end = date.fromisoformat(store.now()[:10]); mk = lambda n, v: build(n, v, credentials=cr, cache_discovery=False)
    def q(start, **k):
        r = mk("youtubeAnalytics", "v2").reports().query(ids="channel==MINE", startDate=start.isoformat(), endDate=end.isoformat(), **k).execute()
        return [dict(zip([h["name"] for h in r["columnHeaders"]], row)) for row in r.get("rows", [])]
    m = "views,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,subscribersGained"
    with ThreadPoolExecutor(4) as ex:
        jobs = {"month": ex.submit(q, end - timedelta(days), dimensions="video", metrics=m, sort="-views", maxResults=50),
                "week": ex.submit(q, end - timedelta(9), dimensions="video", metrics=m, sort="-views", maxResults=50),
                "total": ex.submit(q, end - timedelta(days), metrics=m), "traffic": ex.submit(q, end - timedelta(days), dimensions="insightTrafficSourceType", metrics="views", sort="-views"),
                "comments": ex.submit(comments, mk), "channel": ex.submit(lambda: mk("youtube", "v3").channels().list(part="statistics", mine=True).execute()["items"][0]["statistics"])}
        d = {k: v.result() for k, v in jobs.items()}
        top = [r["video"] for r in d["month"][:10]]  # 영상별 유입 경로는 많이 본 10편만
        per = list(ex.map(lambda v: q(end - timedelta(days), dimensions="insightTrafficSourceType", metrics="views", sort="-views", filters=f"video=={v}"), top))
    ids = list({r["video"] for k in ("month", "week") for r in d[k]}); names = {}
    y = mk("youtube", "v3")
    for i in range(0, len(ids), 50):
        names.update({v["id"]: v["snippet"]["title"] for v in y.videos().list(part="snippet", id=",".join(ids[i:i + 50])).execute()["items"]})
    out = {"at": store.now(), "days": days, "subs": int(d["channel"]["subscriberCount"]), "views_all": int(d["channel"]["viewCount"]), "names": names,
           "per_traffic": dict(zip(top, per)), **{k: d[k] for k in ("month", "week", "total", "traffic", "comments")}}
    FILE.parent.mkdir(parents=True, exist_ok=True); FILE.write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
    return out


def last():
    return json.loads(FILE.read_text(encoding="utf-8")) if FILE.exists() else None


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); r = pull()
    print(r["at"], r["subs"], r["total"], r["traffic"][:4], [(r["names"].get(v["video"], "")[:25], v["views"], v["subscribersGained"]) for v in r["week"][:4]])
