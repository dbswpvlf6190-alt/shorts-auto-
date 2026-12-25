"""카드형 쇼츠 초안 처리(2026-12-25). 업로드는 사장님이 완성 영상을 허락해 meta.json에 approved가 있을 때만 된다.
run_queue.py가 매일 부른다: preview_pending() = 새 초안을 검사 → 영상으로 만들어 바탕 화면에 두고 → 폰 알림. 올리지 않는다.
허락받은 뒤(사람·Claude가 실행): python scripts/card_drafts.py upload input/queue/NN_*_card"""
import json
import os
import shutil
import subprocess
import sys
from datetime import date, datetime

if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import notify  # noqa: E402

PREVIEW = os.path.join(os.environ.get("SHORTS_RENDER_DIR", os.path.join(os.path.expanduser("~"), "ShortsAutoRender")), "preview")


def load(item):
    with open(os.path.join(item, "meta.json"), encoding="utf-8") as f:
        return json.load(f)


def run(*args):
    return subprocess.run([sys.executable, *args], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300,
                          env={**os.environ, "PYTHONUTF8": "1"})


def preview_pending(queue_dir, desktop, log=print):
    for name in sorted(os.listdir(queue_dir)):
        item = os.path.join(queue_dir, name)
        if not name.endswith("_card") or not os.path.exists(os.path.join(item, "meta.json")):
            continue
        copy = os.path.join(desktop, f"쇼츠확인_{name}.mp4")
        if os.path.exists(os.path.join(item, "done.txt")):
            if os.path.exists(copy):
                os.remove(copy)  # 이미 올라간 초안의 확인용 사본(우리가 만든 파일만)
            continue
        meta = load(item)
        out = os.path.join(PREVIEW, name)
        seen = os.path.join(out, "preview_done.txt")
        if meta.get("approved") or (os.path.exists(seen) and os.path.getmtime(seen) >= os.path.getmtime(os.path.join(item, "meta.json"))):  # 초안을 고치면 다시 만든다
            continue
        os.makedirs(out, exist_ok=True)
        chk = run(os.path.join(HERE, "validate_card_meta.py"), os.path.join(item, "meta.json"))
        mk = run(os.path.join(HERE, "make_card_short.py"), "--meta", os.path.join(item, "meta.json"), "--out-dir", out) if chk.returncode == 0 else chk
        if mk.returncode:
            why = ((mk.stdout or "") + (mk.stderr or "")).strip()[-300:]
            log(f"카드 초안 검사 실패 {name}: {why}")
            notify.notify(f"⚠️ 쇼츠 초안에 고칠 점 ({name.split('_')[0]}번)", "Claude가 고쳐야 해요. 올라가지는 않아요.", priority=3)
        else:
            shutil.copyfile(os.path.join(out, "youtube.mp4"), copy)
            c = meta["card"]
            text = "\n".join([" ".join(c["title"]).replace("{", "").replace("}", ""), *(f"- {r[0]}: {r[1]}" for r in c["rows"]), c["bar"], "",
                              f"가린 답: {meta['answer']}", "바탕 화면 '쇼츠확인' 영상을 보고 Claude에게 올려도 되는지 말해 주세요. 허락 전엔 안 올라가요."])
            log(f"카드 초안 확인 영상 준비: {name}")
            notify.notify(f"👀 쇼츠 확인해 주세요 ({name.split('_')[0]}번)", text, priority=4)
        with open(seen, "w", encoding="utf-8") as f:
            f.write(datetime.now().isoformat())


def upload(item):
    import youtube_upload as yu
    meta, name = load(item), os.path.basename(os.path.normpath(item))
    mark = os.path.join(item, "youtube_uploaded.txt")
    if not meta.get("approved"):
        sys.exit("approved 없음: 사장님이 완성 영상을 허락하기 전에는 올리지 않는다")
    if os.path.exists(mark) or os.path.exists(os.path.join(item, "done.txt")):
        sys.exit("이미 올린 항목")
    out = os.path.join(PREVIEW, name)
    r = run(os.path.join(HERE, "make_card_short.py"), "--meta", os.path.join(item, "meta.json"), "--out-dir", out)
    if r.returncode:
        sys.exit(r.stdout + r.stderr)
    vid = yu.upload(os.path.join(out, "youtube.mp4"), meta["youtube_title"], meta["youtube_description"], privacy="public",
                    tags=[t.strip() for t in meta["tags"].split(",") if t.strip()], synthetic=bool(meta["card"].get("photo")), language="ko")
    with open(mark, "w", encoding="utf-8") as f:
        f.write(vid)
    meta.update(youtube_id=vid, related_video_set=False)
    with open(os.path.join(item, "meta.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=1)
    with open(os.path.join(item, "done.txt"), "w", encoding="utf-8") as f:
        f.write(datetime.now().isoformat())
    print(f"공개: https://youtube.com/shorts/{vid} ({date.today()}) — 커밋·푸시 후 Studio에서 관련 동영상을 {meta['linked_longform']}로 지정하고 related_video_set을 true로")


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "upload":
        upload(sys.argv[2])
    else:
        sys.exit(__doc__)
