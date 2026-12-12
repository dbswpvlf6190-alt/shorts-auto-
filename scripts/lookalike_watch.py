"""비슷한 이름 채널 감시 (2026-12-13, 읽기 전용). 우리 채널 '도장찍기전에'와 이름이 비슷한 채널이
우리 영상·로고·슬로건을 베끼는지 매주 확인한다. 유튜브에 아무것도 쓰지 않는다(조회만).

  python scripts/lookalike_watch.py            # 점검 + 보고서 + (경고가 있으면) 폰 알림
  python scripts/lookalike_watch.py --no-notify

경고(ALERT) 조건: ① 새 영상 제목이 우리 제목과 80% 이상 비슷 ② 채널 설명·영상 제목/설명에 우리 슬로건·옛 이름 ③ 아바타/배너가
우리 것과 시각적으로 매우 비슷 ④ (참고용 INFO) 우리 개명(2026-10-29) 이후 새로 생긴 비슷한 이름 채널.
상태 파일: output/lookalike_state.json(깃 제외), 보고서: output/lookalike_report_YYYY-MM-DD.md"""
import difflib
import json
import os
import subprocess
import sys
import tempfile
from datetime import date

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASE, "scripts"))
if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")
from googleapiclient.discovery import build  # noqa: E402
from PIL import Image  # noqa: E402

import notify  # noqa: E402
from youtube_upload import get_credentials  # noqa: E402

OUR_ID = "UCtbDzu67QWkpZ-apBla_ynw"
RENAMED = "2026-10-29"
QUERIES = ["도장 찍기 전에", "도장찍기전에", "도장 찍기전에", "도장찍기 전에"]
SLOGANS = ["팩트는 먼저", "도장은 천천히", "아는 만큼 아낍니다", "daily.factlab", "데일리.팩트랩", "도장찍기전에 | 데일리"]
STATE = os.path.join(BASE, "output", "lookalike_state.json")
TMP = os.path.join(tempfile.gettempdir(), "lookalike_watch")
os.makedirs(TMP, exist_ok=True)


def ahash(path, n=16):
    im = Image.open(path).convert("L").resize((n, n))
    px = list(im.getdata()); avg = sum(px) / len(px)
    return [1 if p > avg else 0 for p in px]


def dist(a, b):
    return sum(x != y for x, y in zip(a, b))


def fetch(url, name):
    p = os.path.join(TMP, name)
    subprocess.run(["curl", "-s", "-L", "-o", p, url], check=True, timeout=60)
    return p


def sim_images(a, b):
    """0~1 (1=같음). 해시 거리 기준."""
    return 1 - dist(ahash(a), ahash(b)) / 256


def main():
    notify_on = "--no-notify" not in sys.argv
    yt = build("youtube", "v3", credentials=get_credentials())
    state = json.load(open(STATE, encoding="utf-8")) if os.path.exists(STATE) else {"channels": {}, "first_run": True}
    first = state.get("first_run", False) or not state["channels"]

    ours = yt.channels().list(part="snippet,brandingSettings,contentDetails", id=OUR_ID).execute()["items"][0]
    pl = ours["contentDetails"]["relatedPlaylists"]["uploads"]
    our_titles, tok = [], None
    while len(our_titles) < 150:
        r = yt.playlistItems().list(part="snippet", playlistId=pl, maxResults=50, pageToken=tok).execute()
        our_titles += [i["snippet"]["title"] for i in r["items"]]
        tok = r.get("nextPageToken")
        if not tok: break
    our_av = fetch(ours["snippet"]["thumbnails"]["high"]["url"], "our_av")
    bn = ours["brandingSettings"].get("image", {}).get("bannerExternalUrl")
    our_bn = fetch(bn + "=w1060", "our_bn") if bn else None

    found = {}
    for q in QUERIES:
        for it in yt.search().list(part="snippet", q=q, type="channel", maxResults=15, regionCode="KR", relevanceLanguage="ko").execute()["items"]:
            found[it["snippet"]["channelId"]] = 1
    found.pop(OUR_ID, None)
    for cid in state["channels"]: found[cid] = 1
    chans = yt.channels().list(part="snippet,statistics,brandingSettings,contentDetails", id=",".join(list(found)[:50])).execute()["items"]

    keys = ("도장찍기전에", "도장 찍기 전에", "도장찍기 전에", "도장 찍기전에")
    alerts, infos, lines = [], [], []
    for c in sorted(chans, key=lambda c: c["snippet"]["publishedAt"]):
        cid, s = c["id"], c["snippet"]
        text = (s["title"] + " " + (s.get("description") or ""))
        similar_name = any(k in text for k in keys) or any(k.replace(" ", "") in s["title"].replace(" ", "") for k in keys)
        if not similar_name and cid not in state["channels"]:
            continue  # 이름과 무관한 검색 잡음
        prev = state["channels"].get(cid, {})
        flags = []
        # 슬로건·옛 이름 인용
        desc_hit = [k for k in SLOGANS if k in text]
        if desc_hit: flags.append(f"채널 설명에 우리 슬로건/옛 이름: {desc_hit}")
        # 영상 제목 비교
        up = c["contentDetails"]["relatedPlaylists"]["uploads"]
        vids = yt.playlistItems().list(part="snippet", playlistId=up, maxResults=15).execute()["items"] if int(c["statistics"].get("videoCount", 0)) else []
        seen = set(prev.get("videos", []))
        new_vids = [v for v in vids if v["snippet"]["resourceId"]["videoId"] not in seen]
        for v in vids:
            t = v["snippet"]["title"]; d = v["snippet"].get("description", "")
            best = max((difflib.SequenceMatcher(None, t, o).ratio() for o in our_titles), default=0)
            if best >= 0.8: flags.append(f"우리 영상과 제목이 {best:.0%} 비슷: {t[:50]}")
            if any(k in (t + " " + d) for k in SLOGANS): flags.append(f"영상 제목/설명에 우리 슬로건: {t[:40]}")
        # 아바타·배너 유사도
        av = fetch(s["thumbnails"].get("high", s["thumbnails"]["default"])["url"], f"{cid}_av")
        sa = sim_images(av, our_av)
        if sa >= 0.80: flags.append(f"아바타가 우리 것과 {sa:.0%} 비슷")
        b = c["brandingSettings"].get("image", {}).get("bannerExternalUrl")
        sb = None
        if b and our_bn:
            sb = sim_images(fetch(b + "=w1060", f"{cid}_bn"), our_bn)
            if sb >= 0.80: flags.append(f"배너가 우리 것과 {sb:.0%} 비슷")
        # 변경 감지(참고)
        changed = []
        if prev and prev.get("avatar") != s["thumbnails"]["default"]["url"]: changed.append("아바타 바뀜")
        if prev and prev.get("banner") != b: changed.append("배너 바뀜")
        if prev and prev.get("title") != s["title"]: changed.append(f"채널명 바뀜({prev.get('title')}→{s['title']})")
        created = s["publishedAt"][:10]
        new_chan = cid not in state["channels"]
        if new_chan and created >= RENAMED and not first:
            infos.append(f"개명({RENAMED}) 이후 생긴 비슷한 이름 채널: {s['title']} @{(s.get('customUrl') or '')} ({created})")
        if flags and not (first and False): alerts += [f"[{s['title']} {s.get('customUrl', '')}] {f}" for f in flags]
        lines.append(f"- **{s['title']}** {s.get('customUrl', '')} · 개설 {created} · 구독 {c['statistics'].get('subscriberCount', '?')} · 영상 {c['statistics'].get('videoCount')}"
                     f" · 아바타 유사도 {sa:.0%}" + (f" · 배너 {sb:.0%}" if sb is not None else "")
                     + (f" · 새 영상 {len(new_vids)}편" if new_vids and not first else "")
                     + (f" · 변경: {', '.join(changed)}" if changed else "") + (f"\n  - ⚠️ {'; '.join(flags)}" if flags else ""))
        state["channels"][cid] = {"title": s["title"], "created": created, "avatar": s["thumbnails"]["default"]["url"], "banner": b,
                                  "videos": [v["snippet"]["resourceId"]["videoId"] for v in vids], "handle": s.get("customUrl")}
        if changed and not first: infos.append(f"{s['title']}: {', '.join(changed)}")

    state["first_run"] = False; state["last_run"] = date.today().isoformat()
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    json.dump(state, open(STATE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    rep = [f"# 비슷한 이름 채널 점검 {date.today().isoformat()}", "", f"감시 채널 {len(lines)}개 (우리 개명일 {RENAMED}). 첫 실행이면 기준선만 저장합니다.", ""] + lines
    rep += ["", "## 경고(ALERT)", *(["- " + a for a in alerts] or ["- 없음"]), "", "## 참고(INFO)", *(["- " + i for i in infos] or ["- 없음"])]
    path = os.path.join(BASE, "output", f"lookalike_report_{date.today().isoformat()}.md")
    open(path, "w", encoding="utf-8").write("\n".join(rep) + "\n")
    print("\n".join(rep)); print("\n보고서:", path)
    if notify_on and (alerts or infos):
        notify.notify("🔎 도장찍기전에 비슷한 채널 점검", "\n".join((["⚠️ " + a for a in alerts] + ["ℹ️ " + i for i in infos])[:8]), priority=4 if alerts else 3, tags=["mag"])


if __name__ == "__main__":
    main()
