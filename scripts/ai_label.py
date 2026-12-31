"""유튜브 AI 표시 판정 (2026-12-31). 판정과 추천만 한다. 유튜브에 아무것도 보내지 않고, 업로드 코드도 바꾸지 않는다.

  python scripts/ai_label.py                 # 최근 영상 판정표
  python scripts/ai_label.py --all           # 전부
  python scripts/ai_label.py gate <항목이름>  # 관리자 승인이 있으면 0, 없으면 1로 끝남(나중에 업로드 앞에 붙일 수 있음)

근거(2026-12-31 확인): support.google.com/youtube/answer/14328491 , /answer/1311392
승인은 관리 화면(python -m business.biz.admin)에서 사람이 한다."""
import argparse, glob, hashlib, json, os, re, sys
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)
from business.biz import store  # noqa: E402

NO, YES, ASK = "표시 불필요", "표시 필요", "관리자 검토 필요"
# None = 아직 모름. 모르는 채로 '불필요'라고 하지 않는다.
FACTS = {"ai_script": "AI 대본", "ai_voice": "AI 음성", "ai_image": "AI 이미지", "ai_video": "AI 영상", "realistic": "실사풍",
         "real_person": "실제 인물 재현", "real_place": "실제 장소 재현·변형", "fictional_event": "없던 사건을 있었던 것처럼",
         "real_case": "실제 사건 바탕", "voice_of_real_person": "실제 인물 목소리 흉내", "ai_music_main": "AI 음악이 주인공"}
RISKY = ("realistic", "real_person", "real_place", "fictional_event", "voice_of_real_person")


def judge(f):
    f = {k: f.get(k) for k in FACTS}
    visual, on, ask, off, risk = bool(f["ai_image"] or f["ai_video"]), [], [], [], []
    if f["voice_of_real_person"]:
        on.append("실제 인물이 하지 않은 말을 한 것처럼 들릴 수 있습니다")
    if visual and f["realistic"]:
        if f["real_person"]:
            on.append("실제 인물이 하지 않은 행동을 한 것처럼 보일 수 있습니다")
        if f["real_place"]:
            on.append("실제 장소나 사건 화면을 사실처럼 바꿨습니다")
        if f["fictional_event"]:
            on.append("일어나지 않은 일을 실제 화면처럼 만들었습니다")
        if not on:
            ask.append("실제 사건을 실사풍 AI 그림으로 보여 줘서 진짜 현장으로 오해할 수 있습니다" if f["real_case"]
                       else "실사풍 AI 그림이 있어 실제 사진으로 오해할 수 있습니다")
    if f["ai_music_main"]:
        on.append("AI로 만든 음악이 영상의 중심입니다")
    if visual or f["ai_voice"]:
        unknown = [FACTS[k] for k in RISKY if f[k] is None and (visual or k == "voice_of_real_person")]
        if unknown:
            ask.append("아직 모르는 항목: " + ", ".join(unknown))
    if not visual:
        off.append("AI로 만든 그림이나 영상이 없습니다")
    elif f["realistic"] is False:
        off.append("그림이 그림처럼 보여 실제로 오해하기 어렵습니다")
    if f["ai_script"]:
        off.append("AI 대본은 제작 보조라 표시 대상이 아닙니다")
    if f["ai_voice"] and f["voice_of_real_person"] is False:
        off.append("실제 인물을 흉내 내지 않은 일반 AI 목소리입니다")
        risk.append("유튜브 도움말은 '본인이 아닌 일반 AI 목소리'를 따로 적어 두지 않았습니다. 바뀌면 다시 판정합니다")
    if on and f["real_case"]:
        risk.append("실제 사건 관계자의 명예·사생활 문제도 따로 봐야 합니다")
    if visual:
        risk.append("켜지 않아도 유튜브가 스스로 AI 표시를 붙일 수 있습니다")
    verdict = YES if on else ASK if ask else NO
    if verdict != NO:
        risk.append("표시하지 않는 일이 반복되면 영상 삭제나 수익 창출 정지까지 갈 수 있습니다")
    return {"verdict": verdict, "recommend": "OFF" if verdict == NO else "ON", "why_on": on + ask, "why_off": off, "risks": risk,
            "confidence": "높음" if on or (verdict == NO and not f["ai_voice"]) else "보통" if verdict == NO else "낮음"}


# ── 만들어 둔 영상에서 사실 읽기 ──
PHOTO = re.compile(r"photo-?realis|photograph|\bphoto of|realistic photo", re.I)


def texts(m):
    out = []
    def walk(x, key=""):
        if isinstance(x, dict):
            for k, v in x.items(): walk(v, k)
        elif isinstance(x, list):
            for v in x: walk(v, key)
        elif isinstance(x, str): out.append((key, x))
    walk(m)
    return out


def facts_of(m, kind):
    t = texts(m); prompts = " ".join(v for k, v in t if "prompt" in k)
    f = dict.fromkeys(FACTS, False); f["ai_script"] = True
    tools = ["Claude(대본)"]
    if kind == "카드":
        c = m.get("card") or {}
        f["ai_image"] = bool(c.get("photo"))
        if f["ai_image"]:
            f["realistic"] = None; tools.append("AI 그림")
    elif kind == "롱폼":  # 화풍이 '디지털 일러스트'로 고정돼 있지만 영화 같은 느낌이라 사람이 본다
        f.update(ai_voice=True, ai_image=True, realistic=None, real_place=None); tools += ["AI 목소리", "AI 그림(일러스트 화풍)"]
    elif kind == "이야기형":
        f.update(ai_voice=True, ai_image=bool(m.get("ai_images")), realistic=True, real_case=True); tools += ["AI 목소리", "AI 그림(실사풍)"]
    else:
        f.update(ai_voice=True, ai_image="prompt" in " ".join(k for k, _ in t)); tools.append("AI 목소리")
        if kind == "예전 쇼츠":  # 2026-08-30~09-19에는 복제 목소리를 썼다. 누구 목소리인지 기록이 없어 '모름'으로 둔다
            f["voice_of_real_person"] = None
        if f["ai_image"]:
            f["realistic"] = True if PHOTO.search(prompts) else None; tools.append("AI 그림")
    f.update((m.get("ai_facts") or {}))  # 만든 사람이 직접 적은 값이 우선
    return f, tools


def script_text(m):
    return " ".join(v for k, v in texts(m) if k in ("voice", "title", "rows", "narration", "text", "answer", "body", "say"))


def video_id(mark):
    """업로드 표시 파일에서 영상 번호만 꺼낸다(옛 파일은 글자 형식이 제각각)."""
    if not os.path.exists(mark):
        return ""
    m = re.search(r"(?<![\w-])[\w-]{11}(?![\w-])", open(mark, encoding="utf-8", errors="ignore").read(), re.A)
    return m.group(0) if m else ""


def long_id(name):
    """롱폼 영상 번호는 렌더 폴더에 남는다(만든 컴퓨터에만 있음)"""
    p = os.path.expanduser(f"~/ShortsAutoRender/longform/{name}/youtube_uploaded.json")
    if not name or not os.path.exists(p):
        return ""
    with open(p, encoding="utf-8") as f:
        return json.load(f).get("video_id", "")


def scan():
    items = []
    for kind, pat in (("큐", "input/queue/*/meta.json"), ("롱폼", "input/longform/*/meta.json"), ("이야기형", "input/story/*/meta.json")):
        for p in glob.glob(os.path.join(BASE, pat)):
            try:
                with open(p, encoding="utf-8") as fh:
                    m = json.load(fh)
            except ValueError:
                continue
            d = os.path.dirname(p); name = os.path.basename(d)
            k = {"card": "카드", "v2": "실사 쇼츠", "story": "이야기형"}.get(m.get("format"), "예전 쇼츠") if kind == "큐" else kind
            mark = os.path.join(d, "youtube_uploaded.txt")
            vid = m.get("youtube_id") or video_id(mark) or long_id(name if kind == "롱폼" else "")
            up = m.get("upload") if isinstance(m.get("upload"), dict) else {}
            f, tools = facts_of(m, k)
            items.append({"key": f"{ {'롱폼':'L','이야기형':'S'}.get(k,'Q') }:{name}", "name": name, "kind": k, "title": m.get("youtube_title") or up.get("title") or name,
                          "video_id": vid, "publish_at": m.get("publish_at_kst", ""), "facts": f, "tools": tools, "meta": m, "dir": d})
    num = lambda x: int((re.match(r"\d+", x["name"]) or [0])[0])
    return sorted(items, key=lambda x: ({"이야기형": 0, "롱폼": 1}.get(x["kind"], 2), -num(x)))


def fingerprint(it, facts):
    return hashlib.sha256(json.dumps([facts, it["title"], script_text(it["meta"])], ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:16]


def records(all_items=False):
    saved, out = store.load("ai_label", {}), []
    for it in scan() if all_items else recent(scan()):
        s = saved.get(it["key"], {}); f = {**it["facts"], **s.get("facts", {})}
        fp = fingerprint(it, f); a = s.get("approved")
        out.append({**{k: it[k] for k in ("key", "name", "kind", "title", "video_id", "publish_at", "tools")}, "facts": f, **judge(f),
                    "approved": a if a and a["fp"] == fp else None, "stale": bool(a and a["fp"] != fp), "fp": fp})
    return out


def recent(items):
    return [i for i in items if i["kind"] == "이야기형"] + [i for i in items if i["kind"] == "롱폼"][:6] + [i for i in items if i["kind"] not in ("이야기형", "롱폼")][:20]


def approve(key, who, final, facts=None):
    who = store.human(who)
    if final not in ("ON", "OFF"):
        raise ValueError("ON 또는 OFF를 골라 주세요")
    it = next((i for i in scan() if i["key"] == key), None)
    if not it:
        raise ValueError("그런 영상이 없습니다")
    saved = store.load("ai_label", {}); s = saved.setdefault(key, {})
    if facts:
        s["facts"] = {k: v for k, v in facts.items() if k in FACTS and v in (True, False, None)}
    f = {**it["facts"], **s.get("facts", {})}; j = judge(f)
    if j["verdict"] == YES and final == "OFF":
        raise ValueError("'표시 필요' 판정은 끌 수 없습니다. 사실이 다르면 항목을 먼저 고쳐 주세요")
    s["approved"] = {"by": who, "at": store.now(), "final": final, "verdict": j["verdict"], "fp": fingerprint(it, f)}
    store.save("ai_label", saved)
    return s["approved"]


# ── 수익화 점검: 표시 여부와 따로 본다. '수익화 가능'이라고 말하지 않는다 ──
OK, SEE, FIX = "통과", "검토 필요", "수정 필요"
EXPERT = re.compile(r"(변호사|세무사|판사|전문가|법무사)(인|로서|입니다|예요)|제가 상담|상담해 ?드")
MONEY_ITEMS = {"original": "판례를 바탕으로 한 우리만의 대본인가", "not_reading": "판결문을 그냥 읽어 주는 수준이 아닌가", "distinct": "사건과 쟁점이 다른 영상과 실제로 다른가",
               "value": "해설과 배울 점이 있는가", "not_mass": "틀만 바꾼 대량 생산으로 보이지 않는가", "no_reuse": "남의 콘텐츠를 가져오지 않았는가",
               "rights": "그림·음악을 쓸 권리가 있는가", "accurate": "판결의 결론과 이유가 정확한가", "no_expert": "AI가 사람 전문가인 척 조언하지 않는가"}


def pieces(m):
    t = re.sub(r"[^가-힣a-z0-9]", "", script_text(m).lower())
    return {t[i:i + 4] for i in range(len(t) - 3)}


def money_check(it, items):
    """같은 말이 얼마나 겹치는지는 네 글자 조각으로 잰다."""
    mine = pieces(it["meta"]); near = []
    for o in items:
        if o["key"] != it["key"] and o["kind"] == it["kind"] and re.sub(r"_v\d+$", "", o["name"]) != re.sub(r"_v\d+$", "", it["name"]):
            other = pieces(o["meta"]); near.append((len(mine & other) / max(1, min(len(mine), len(other))), o["name"]))
    top = max(near, default=(0, "")); r = {k: (SEE, "사람이 보고 판단해야 합니다") for k in MONEY_ITEMS}; t = script_text(it["meta"])
    if t:
        r["distinct"] = (OK, f"가장 비슷한 영상과 말이 {top[0]:.0%} 겹침") if top[0] < .35 else (FIX if top[0] >= .7 else SEE, f"'{top[1]}'와 말이 {top[0]:.0%} 겹침")
    if len(near) >= 10 and it["kind"] == "카드":
        r["not_mass"] = (SEE, "같은 틀의 8초 카드가 여러 편입니다. 유튜브는 틀만 바꾼 대량 제작을 문제로 봅니다")
    src = json.dumps(it["meta"], ensure_ascii=False)
    r["accurate"] = (SEE, "출처가 적혀 있습니다. 원문과 맞는지는 사람이 확인합니다") if re.search(r"출처|source|http|판결", src) else (FIX, "출처가 없습니다")
    r["no_expert"] = (FIX, "전문가처럼 말하는 문장이 있습니다") if EXPERT.search(t) else (OK, "전문가인 척하는 말이 없습니다")
    return {k: {"item": MONEY_ITEMS[k], "result": v[0], "why": v[1]} for k, v in r.items()}


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", nargs="?"); ap.add_argument("name", nargs="?"); ap.add_argument("--all", action="store_true"); a = ap.parse_args()
    if a.cmd == "gate":
        r = next((x for x in records(True) if a.name in (x["name"], x["key"])), None)
        if not r or not r["approved"]:
            print("승인 없음: 관리 화면에서 AI 표시를 확인해 주세요"); return 1
        print(f"승인됨: AI 표시 {r['approved']['final']}"); return 0
    for r in records(a.all):
        print(f"{r['kind']:<5} {r['name'][:26]:<28} {r['verdict']} → {r['recommend']} (확신 {r['confidence']}) {'승인 ' + r['approved']['final'] if r['approved'] else '승인 전'} | {(r['why_on'] or r['why_off'])[0]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
