"""카드형 쇼츠 자동 업로드(2026-12-25 사장님: "올리는 것도 자동으로 가자", "올라간 것들을 보고 수정사항 있으면 알려줄게").
순서: 08:48 데스크톱 Claude 예약 작업이 사실을 다시 확인하고 올린다 → 그때 안 올라갔으면 11시 이후 run_queue.py가 대신 올린다(노트북만 켠 날).
멈추는 경우: 검사 오류 / meta "hold": "이유" / 사진 있음(사진은 사장님 확인) / 오늘 이미 카드형이 나감.
사용: python scripts/card_drafts.py upload input/queue/NN_*_card   (검사만: check)"""
import json
import os
import subprocess
import sys
from datetime import datetime

if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import notify  # noqa: E402

PREVIEW = os.path.join(os.environ.get("SHORTS_RENDER_DIR", os.path.join(os.path.expanduser("~"), "ShortsAutoRender")), "preview")
FALLBACK_HOUR = 11


def load(item):
    with open(os.path.join(item, "meta.json"), encoding="utf-8") as f:
        return json.load(f)


def write(path, text):
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def run(*args):
    return subprocess.run([sys.executable, *args], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300,
                          env={**os.environ, "PYTHONUTF8": "1"})


def is_done(item):
    return os.path.exists(os.path.join(item, "done.txt"))


def posted_today(queue_dir):
    today = datetime.now().date().isoformat()
    for name in os.listdir(queue_dir):
        item = os.path.join(queue_dir, name)
        if not name.endswith("_card") or not is_done(item):
            continue
        with open(os.path.join(item, "done.txt"), encoding="utf-8") as f:
            if f.read().startswith(today) or str(load(item).get("publish_at_kst", "")).startswith(today):
                return name
    return None


def blocked(item):
    """올리면 안 되는 이유(없으면 None)."""
    meta = load(item)
    if is_done(item):
        return "이미 올린 항목"
    if meta.get("hold"):
        return f"보류: {meta['hold']}"
    if (meta.get("card") or {}).get("photo") and not meta.get("approved"):
        return "사진이 있어 사장님 확인 필요"
    if not meta.get("approved"):
        r = run(os.path.join(HERE, "validate_card_meta.py"), os.path.join(item, "meta.json"))
        if r.returncode:
            return "검사 오류: " + (r.stdout + r.stderr).strip()[-300:]
    other = posted_today(os.path.dirname(os.path.abspath(item)))
    return f"오늘 이미 카드형이 나감({other})" if other else None


def upload(item, log=print):
    import run_queue as rq
    import youtube_upload as yu
    item = os.path.abspath(item)
    name = os.path.basename(item)
    rq.git_pull()
    why = blocked(item)
    if why:
        log(f"올리지 않음 {name}: {why}")
        return None
    ok, holder = rq.try_acquire_lock(item)
    if not ok:
        log(f"올리지 않음 {name}: 다른 컴퓨터가 처리 중({holder})")
        return None
    try:
        meta, mark = load(item), os.path.join(item, "youtube_uploaded.txt")
        if os.path.exists(mark):  # 올린 직후 끊긴 경우: 다시 올리지 않고 기록만 마무리
            with open(mark, encoding="utf-8") as f:
                vid = f.read().split()[0]
        else:
            out = os.path.join(PREVIEW, name)
            r = run(os.path.join(HERE, "make_card_short.py"), "--meta", os.path.join(item, "meta.json"), "--out-dir", out)
            if r.returncode:
                raise RuntimeError((r.stdout + r.stderr)[-300:])
            vid = yu.upload(os.path.join(out, "youtube.mp4"), meta["youtube_title"], meta["youtube_description"], privacy="public",
                            tags=[t.strip() for t in meta["tags"].split(",") if t.strip()], synthetic=bool(meta["card"].get("photo")), language="ko")
            write(mark, vid)
        meta.update(youtube_id=vid, related_video_set=False)
        write(os.path.join(item, "meta.json"), json.dumps(meta, ensure_ascii=False, indent=1))
        write(os.path.join(item, "done.txt"), datetime.now().isoformat())
        rq.git_commit_push([os.path.relpath(item, rq.BASE_DIR)], f"done: {name}")
        url = f"https://youtube.com/shorts/{vid}"
        log(f"카드형 공개: {name} {url}")
        notify.notify("✅ 쇼츠 올라갔어요", f"{meta['youtube_title']}\n{url}\n고칠 점이 있으면 Claude에게 말해 주세요.", tags=["white_check_mark"], click=url)
        return vid
    finally:
        rq.release_lock(item)


def fallback(queue_dir, log=print):
    """11시 이후에도 오늘 카드형이 안 나갔으면 가장 오래된 초안 하나를 올린다."""
    if datetime.now().hour < FALLBACK_HOUR or posted_today(queue_dir):
        return None
    for name in sorted(os.listdir(queue_dir)):
        item = os.path.join(queue_dir, name)
        if not name.endswith("_card") or not os.path.exists(os.path.join(item, "meta.json")) or is_done(item):
            continue
        why = blocked(item)
        if why:
            log(f"카드 초안 건너뜀 {name}: {why}")
            told = os.path.join(PREVIEW, name, "told.txt")
            if not os.path.exists(told):
                os.makedirs(os.path.dirname(told), exist_ok=True)
                write(told, why)
                notify.notify(f"⚠️ 쇼츠 하나를 안 올렸어요 ({name.split('_')[0]}번)", why.splitlines()[0][:120])
            continue
        return upload(item, log)
    return None


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in ("upload", "check"):
        sys.exit(__doc__)
    if sys.argv[1] == "check":
        print(blocked(sys.argv[2]) or "올릴 수 있음")
    else:
        sys.exit(0 if upload(sys.argv[2]) else 1)
