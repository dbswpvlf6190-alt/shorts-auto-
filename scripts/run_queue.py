import json
import os
import re
import shutil
import socket
import subprocess
import sys
import winreg
from datetime import datetime

if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import notify  # noqa: E402


def stay_awake_while_running():
    """처리하는 동안 노트북이 다시 잠들지 않게 한다(프로세스가 끝나면 자동으로 풀림). 작업 스케줄러가 깨워도 아무도 없으면
    Windows가 약 14초 만에 다시 재워서, 2026-10-29·30 노트북이 76번을 '처리 중'으로 2시간 얼어 있다가 강제 종료됐다
    (깨어남 08:01:14 → 다시 절전 08:01:28). ES_CONTINUOUS | ES_SYSTEM_REQUIRED는 무인 기상 후 작업을 끝까지 돌리는 Windows 표준 방법."""
    if os.name != "nt":
        return False
    try:
        import ctypes

        return bool(ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | 0x00000001))
    except Exception:
        return False


stay_awake_while_running()

LOCK_STALE_HOURS = 3  # 이 시간이 지난 락은 이전 실행이 비정상 종료된 것으로 보고 무시

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QUEUE_DIR = os.path.join(BASE_DIR, "input", "queue")
CLOUDFLARE_CRED = os.path.join(BASE_DIR, "credentials", "cloudflare.json")
LOG_PATH = os.path.join(BASE_DIR, "output", "queue_log.txt")

# 렌더링 결과물(영상)은 이 git 저장소 밖, 이 컴퓨터 로컬에만 저장한다(용량이 크고 자주 바뀌어 git에 안 맞음).
# OneDrive로 동기화하던 시절 용량 초과로 로컬 파일까지 지워진 사고가 있었음(2026-08-21~22) — 재발 방지 차원에서도 계속 분리 유지.
# 이 폴더는 컴퓨터마다 독립적이며 동기화되지 않는다.
RENDER_ROOT = os.environ.get("SHORTS_RENDER_DIR", os.path.join(os.path.expanduser("~"), "ShortsAutoRender"))
QUEUE_RENDER_DIR = os.path.join(RENDER_ROOT, "queue_render")
DELIVERY_DIR = os.path.join(RENDER_ROOT, "업로드영상")


def log(msg):
    line = f"[{datetime.now().isoformat(timespec='seconds')}] {msg}"
    print(line)
    with open(LOG_PATH, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def sanitize_filename(text, max_len=150):
    # 이모지(BMP 밖 문자)가 파일명에 남으면 콘솔/로그 인코딩(cp949)이 이걸 못 담아서
    # 프로그램이 죽는 사고가 있었음(2026-08-28, 바탕화면 복사가 조용히 실패했었음) — 아예 제거.
    text = "".join(ch for ch in text if ord(ch) <= 0xFFFF)
    text = re.sub(r'[\\/:*?"<>|]', '', text).strip()
    return text[:max_len].rstrip()


def get_desktop_path():
    """바탕화면 실제 경로를 레지스트리에서 읽음 — 컴퓨터마다 OneDrive로 리디렉션됐는지
    여부가 달라서(노트북은 리디렉션됨, 데스크톱은 아님) 고정 경로를 쓰면 안 됨."""
    key = winreg.OpenKey(
        winreg.HKEY_CURRENT_USER,
        r"Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders",
    )
    path, _ = winreg.QueryValueEx(key, "Desktop")
    return os.path.expandvars(path)


def get_tiktok_delivery_path():
    """틱톡 파일을 가져다 놓을 폴더. 바탕화면 루트로 고정 (2026-09-03: 기존
    정리 폴더(05_영상_SNS/틱톡 영상)로 자동 리디렉션하는 걸 시도했었으나
    사용자가 명시적으로 바탕화면 루트를 원한다고 확인함). 그 정리 폴더는 사용자가
    틱톡에 올린 뒤 옮겨 두는 '업로드 완료' 보관함이다 — 아래 cleanup_uploaded_tiktok 참고."""
    return get_desktop_path()


TIKTOK_DONE_SUBDIR = os.path.join("05_영상_SNS", "틱톡 영상")
VIDEO_EXTS = (".mp4", ".mov", ".m4v", ".webm")


def cleanup_uploaded_tiktok():
    """'틱톡 영상' 폴더(= 사용자가 틱톡에 올린 뒤 옮겨 둔 영상)를 매 실행마다 비운다(2026-11-10 사용자 규칙:
    "틱톡 올라간 영상은 다 지우자, 데스크톱도 동일"). 무료 OneDrive 5GB가 이 폴더(4.6GB)로 꽉 차서
    두 컴퓨터 바탕 화면 동기화가 11/9부터 멈췄던 사고 재발 방지. 바탕 화면 루트에 있는 틱톡 파일은
    아직 안 올린 것이므로 건드리지 않는다. 노트북은 바탕 화면이 OneDrive라 두 경로가 같고,
    데스크톱은 바탕 화면이 로컬이라 로컬·OneDrive 두 곳을 다 본다. 영상 파일만 지운다."""
    roots = [get_desktop_path()]
    if os.environ.get("OneDrive"):
        roots.append(os.path.join(os.environ["OneDrive"], "바탕 화면"))
    seen, removed, failed = set(), 0, 0
    for root in roots:
        folder = os.path.join(root, TIKTOK_DONE_SUBDIR)
        key = os.path.normcase(os.path.abspath(folder))
        if key in seen or not os.path.isdir(folder):
            continue
        seen.add(key)
        long_folder = "\\\\?\\" + os.path.abspath(folder)  # 캡션이 든 긴 파일명(MAX_PATH 초과) 대응
        for name in os.listdir(long_folder):
            path = os.path.join(long_folder, name)
            if os.path.isfile(path) and name.lower().endswith(VIDEO_EXTS):
                try:
                    os.remove(path)
                    removed += 1
                except OSError:
                    failed += 1
    if removed or failed:
        log(f"틱톡 업로드 완료 영상 정리: {removed}개 삭제" + (f", {failed}개 실패" if failed else ""))


class StepFailed(RuntimeError):
    """단계 실패. 로그엔 자세히 남기고, 푸시 보고용 실제 원인은 detail에 담는다."""
    def __init__(self, detail):
        super().__init__("step failed")
        self.detail = detail


def run(cmd):
    result = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if result.returncode != 0:
        log(f"  FAILED: {' '.join(cmd)}\n{result.stdout[-2000:]}\n{result.stderr[-2000:]}")
        raise StepFailed(f"{os.path.basename(cmd[1]) if len(cmd) > 1 else cmd[0]}: {result.stderr[-800:]}\n{result.stdout[-400:]}")
    return result.stdout


def git(args):
    # publish_instagram.py에서 GCM(Git Credential Manager)이 데스크톱 세션 없이 응답 없는
    # 인증창을 띄우려다 몇 시간씩 멈추는 문제를 실제로 겪었음(2026-09-16/17) — 이 저장소의
    # git 호출도 같은 방식(URL에 토큰 내장)이라 동일 위험이 있어 예방적으로 동일하게 방어.
    # timeout이 나도 기존 호출부들이 기대하는 "returncode 있는 결과 객체" 계약은 유지한다
    # (그래야 git_pull 등 기존의 "실패해도 무시하고 계속" 로직이 그대로 작동함).
    env = {**os.environ, "GIT_TERMINAL_PROMPT": "0", "GCM_INTERACTIVE": "Never"}
    try:
        return subprocess.run(
            ["git"] + args, cwd=BASE_DIR, capture_output=True, text=True, encoding="utf-8", errors="replace",
            env=env, timeout=120,
        )
    except subprocess.TimeoutExpired:
        return subprocess.CompletedProcess(args, returncode=124, stdout="", stderr="git 명령이 120초 내에 끝나지 않아 중단함 (인증 프롬프트 등에서 멈췄을 가능성)")


def _rebase_in_progress():
    git_dir = os.path.join(BASE_DIR, ".git")
    return os.path.isdir(os.path.join(git_dir, "rebase-merge")) or os.path.isdir(os.path.join(git_dir, "rebase-apply"))


def recover_stuck_rebase():
    """pull --rebase가 충돌로 멈추면 저장소가 브랜치 없는 상태로 남아 이후 push가 조용히 실패한다(2026-10-30 노트북의
    오래된 processing.lock 커밋이 원격과 부딪혀 그대로 멈춤). 락 충돌이면 이쪽 커밋을 건너뛰고(원격이 최신),
    그 밖의 충돌이면 rebase를 되돌리고 알린다. 처리했으면 True."""
    if not _rebase_in_progress():
        return False
    for _ in range(100):
        if not _rebase_in_progress():
            return True
        conflicted = [p for p in git(["diff", "--name-only", "--diff-filter=U"]).stdout.splitlines() if p.strip()]
        if conflicted and all(p.endswith(".lock") for p in conflicted):
            git(["rebase", "--skip"])
            continue
        git(["rebase", "--abort"])
        notify.notify("⚠️ git 동기화 충돌(shorts_auto)", f"락 파일이 아닌 충돌이라 되돌림 — {', '.join(conflicted[:3]) or '원인 불명'}. 사람 확인 필요",
                      priority=4, tags=["warning"])
        return True
    git(["rebase", "--abort"])
    return True


def git_pull():
    recover_stuck_rebase()  # 지난 실행이 남긴 멈춘 rebase부터 정리
    result = git(["pull", "--rebase", "origin", "main"])
    if result.returncode != 0:
        log(f"  git pull 실패(무시하고 로컬 상태로 계속): {result.stderr[-500:]}")
        if recover_stuck_rebase():
            log("  멈춘 rebase 정리함")


def git_commit_push(paths, message):
    """지정한 경로만 커밋해서 push. 실패해도 예외를 던지지 않는다(네트워크 문제로 전체 실행이
    멈추면 안 되므로) — 대신 성공 여부를 반환해서 호출부가 판단하게 한다."""
    git(["add"] + paths)
    commit = git(["commit", "-m", message])
    if commit.returncode != 0:
        if "nothing to commit" in (commit.stdout + commit.stderr).lower():
            return True  # 변경사항 없음 -> 이미 최신 상태이므로 성공으로 취급
        return False
    push = git(["push", "origin", "main"])
    return push.returncode == 0


def try_acquire_lock(item_dir):
    """두 컴퓨터가 같은 git 저장소를 공유하다 보니 동시에 같은 항목을 처리할 위험이 있음
    (OneDrive 시절 2026-08-22에 실제로 겪음) — 처리 시작 전 락 파일을 커밋+push해서 남기고,
    push가 거부되면(다른 컴퓨터가 먼저 push함) 양보한다. git push의 원자성을 이용하는 것이라
    OneDrive의 "잠시 대기 후 재확인"보다 훨씬 확실하다."""
    lock_path = os.path.join(item_dir, "processing.lock")
    rel_lock_path = os.path.relpath(lock_path, BASE_DIR)
    me = f"{socket.gethostname()}|{os.getpid()}"

    if os.path.exists(lock_path):
        with open(lock_path, "r", encoding="utf-8") as f:
            content = f.read().strip()
        try:
            holder, ts = content.rsplit(" ", 1)
            age_hours = (datetime.now() - datetime.fromisoformat(ts)).total_seconds() / 3600
        except ValueError:
            holder, age_hours = content, 0
        if age_hours < LOCK_STALE_HOURS:
            return False, holder
        # 오래된 락은 이전 실행이 비정상 종료된 것으로 보고 무시하고 덮어씀

    with open(lock_path, "w", encoding="utf-8") as f:
        f.write(f"{me} {datetime.now().isoformat()}")

    if not git_commit_push([rel_lock_path], f"lock: {os.path.basename(item_dir)} by {me}"):
        # push 거부됨 -> 다른 컴퓨터가 먼저 뭔가를 올렸다는 뜻. 최신 상태를 받아와서 재확인.
        git_pull()
        if os.path.exists(lock_path):
            with open(lock_path, "r", encoding="utf-8") as f:
                current = f.read().strip()
            if not current.startswith(me):
                return False, current  # 다른 컴퓨터가 락을 선점함 -> 양보
        # 그 외의 이유로 push가 실패한 경우(네트워크 등)는 일단 로컬 락으로 진행하되 다음 push 때 재시도됨

    return True, me


def release_lock(item_dir):
    lock_path = os.path.join(item_dir, "processing.lock")
    rel_lock_path = os.path.relpath(lock_path, BASE_DIR)
    if os.path.exists(lock_path):
        os.remove(lock_path)
    git_commit_push([rel_lock_path], f"unlock: {os.path.basename(item_dir)}")


def extract_closing_question(script_path):
    """script.txt의 마지막 문장(대본 작성 규칙상 항상 댓글유도질문으로 끝남)을 뽑아 엔딩
    CTA에 그대로 재사용한다. 예전엔 CTA가 모든 영상에서 토씨 하나 안 틀리고 똑같은 문구로
    끝나서(완주율 72.5%인데 구독전환 0에 가까운 원인 중 하나로 진단됨, 2026-09-14) 시청자가
    무시했을 가능성이 컸다. 추출 실패 시 None을 반환해 make_platform_variants.py의 기본
    문구로 폴백한다."""
    try:
        with open(script_path, "r", encoding="utf-8") as f:
            text = f.read().strip()
        sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]
        if sentences:
            return sentences[-1]
    except OSError:
        pass
    return None


def send_tiktok_inbox(tiktok_video, platform_dir):
    """틱톡 앱 임시 저장함으로 보내기(2026-11-24). 연결 전이면 '연결 전'으로 조용히 넘어가고,
    실패해도 바탕 화면 파일이 그대로 있으니 파이프라인은 계속 간다. 재시도 때 중복 전송을 막는 표시는
    렌더 폴더(git 밖)에 둔다 — 저장소에 파일을 남기면 스케줄러 pull이 막힐 수 있음."""
    if not os.path.exists(tiktok_video):
        return "건너뜀", ""
    sent_marker = os.path.join(platform_dir, ".tiktok_inbox_sent")
    if os.path.exists(sent_marker):
        return "성공", ""
    try:
        result = subprocess.run(
            [sys.executable, os.path.join(BASE_DIR, "scripts", "tiktok_upload.py"), "upload", "--video", tiktok_video],
            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=900,
        )
    except subprocess.TimeoutExpired:
        log("  틱톡 임시 저장함 전송 시간 초과(건너뜀, 바탕 화면 파일로 올리면 됨)")
        return "실패", "틱톡 전송 시간 초과"
    out = (result.stdout or "") + (result.stderr or "")
    if result.returncode == 2:
        log("  틱톡 연결 전 — 임시 저장함 전송 건너뜀")
        return "연결 전", ""
    if result.returncode != 0 or "TIKTOK_OK" not in out:
        log(f"  틱톡 임시 저장함 전송 실패(건너뜀, 바탕 화면 파일로 올리면 됨):\n{out[-1500:]}")
        return "실패", notify.summarize_error(out[-800:])
    with open(sent_marker, "w", encoding="utf-8") as f:
        f.write(datetime.now().isoformat())
    ok_line = next((l for l in out.splitlines() if "TIKTOK_OK" in l), "")
    log(f"  틱톡 임시 저장함 전송 완료 — 앱 알림을 눌러 게시하면 됨 ({ok_line})")
    m = re.search(r"days_left=(\d+)", ok_line)
    if m and int(m.group(1)) <= 14:
        return "성공", f"틱톡 연결이 {m.group(1)}일 뒤 만료 — tiktok_upload.py auth 다시 실행"
    return "성공", ""


def report_upload(name, meta, video_id, ig_status, ig_err, tt_status="건너뜀", tt_err=""):
    """업로드 결과를 사용자 폰으로 푸시(2026-09-21). 실패해도 파이프라인엔 영향 없음."""
    privacy = meta.get("privacy", "private")
    url = f"https://youtube.com/shorts/{video_id}" if video_id and video_id != "unknown" else None
    # 제목의 해시태그는 빼고 한 줄로, 본문은 상태 한 줄만(링크는 알림을 누르면 열림).
    short_title = re.sub(r"\s*#\S+", "", meta.get("youtube_title", name)).strip()[:40]
    if ig_status == "성공":
        result = "유튜브·인스타 성공"
    elif ig_status == "실패":
        result = "유튜브 성공 · 인스타 실패"
    else:
        result = "유튜브 성공"
    if tt_status == "성공":
        result += " · 틱톡 임시저장 도착"
    elif tt_status == "실패":
        result += " · 틱톡 전송 실패"
    if privacy != "public":
        result += " (⚠️비공개)"
    bad = ig_status == "실패" or tt_status == "실패" or privacy != "public"
    errs = "\n".join(e for e in (ig_err, tt_err) if e)
    # 임시 저장함 영상엔 캡션이 안 붙는다(API에 캡션 칸 없음) → 폰 알림에 캡션을 실어 길게 눌러 복사하게.
    tt_caption = meta.get("tiktok_caption", "") if tt_status == "성공" else ""
    notify.notify(
        f"{'⚠️' if bad else '✅'} daily.factlab {result}",
        short_title + (f"\n{errs}" if errs else "") + (f"\n\n[틱톡 캡션]\n{tt_caption}" if tt_caption else ""),
        priority=4 if bad else 3, tags=["warning" if bad else "white_check_mark"], click=url,
    )


def process_item(item_dir):
    name = os.path.basename(item_dir)
    meta_path = os.path.join(item_dir, "meta.json")
    script_path = os.path.join(item_dir, "script.txt")
    images_dir = os.path.join(item_dir, "images")
    done_marker = os.path.join(item_dir, "done.txt")

    if os.path.exists(done_marker):
        return "done_already"
    meta_peek = None
    try:
        with open(meta_path, "r", encoding="utf-8") as f:
            meta_peek = json.load(f)
    except (OSError, ValueError):
        pass
    # 2026-09-20: v2 포맷(결과 먼저·AI 이미지·애니메이션 자막)은 meta.json의 scenes만 있으면 됨
    is_v2 = bool(meta_peek) and meta_peek.get("format") == "v2" and bool(meta_peek.get("scenes"))
    if not (meta_peek and (is_v2 or (os.path.exists(script_path) and os.path.isdir(images_dir)))):
        log(f"skip {name}: meta.json/script.txt/images 중 누락됨")
        return "invalid"

    if is_v2 and not os.path.exists(CLOUDFLARE_CRED):
        # 이미지 키가 없는 컴퓨터(노트북 등)가 v2를 렌더하면 그라데이션 배경뿐인 저품질 영상이 공개 게시됨.
        # 게시하지 않고 건너뛰어 키가 있는 컴퓨터(또는 키 배치 후)가 처리하게 둔다.
        log(f"skip {name}: v2 항목인데 이 컴퓨터에 credentials/cloudflare.json 없음 — 이미지 생성 불가로 보류")
        return "invalid"

    acquired, holder = try_acquire_lock(item_dir)
    if not acquired:
        log(f"skip {name}: 다른 컴퓨터({holder})가 이미 처리 중인 것으로 보임")
        return "locked"

    try:
        with open(meta_path, "r", encoding="utf-8") as f:
            meta = json.load(f)

        log(f"processing {name}...")
        render_dir = os.path.join(QUEUE_RENDER_DIR, name)
        work_dir = os.path.join(render_dir, "_work")
        os.makedirs(work_dir, exist_ok=True)

        platform_dir = os.path.join(render_dir, "platform")
        if is_v2:
            run([
                sys.executable, os.path.join(BASE_DIR, "scripts", "make_video_v2.py"),
                "--meta", meta_path, "--out-dir", platform_dir, "--work", os.path.join(render_dir, "_v2_work"),
            ])
        else:
            base_video = os.path.join(render_dir, "base.mp4")
            run([
                sys.executable, os.path.join(BASE_DIR, "scripts", "make_short.py"),
                "--script", script_path, "--images", images_dir,
                "--voice", meta.get("voice", "cloned"),
                "--out", base_video, "--work", work_dir,
                "--img-dur", str(meta.get("img_dur", 5)),
            ])

            platform_dir = os.path.join(render_dir, "platform")
            closing_question = extract_closing_question(script_path)
            run([
                sys.executable, os.path.join(BASE_DIR, "scripts", "make_platform_variants.py"),
                "--base-video", base_video,
                "--yt-hook-lines", meta["yt_hook_lines"],
                "--tiktok-hook-text", meta["tiktok_hook_text"],
                "--out-dir", platform_dir,
                "--voice", meta.get("voice", "cloned"),
                "--rate", meta.get("rate", "+30%"),
            ] + (["--next-teaser", meta["next_teaser"]] if meta.get("next_teaser") else [])
              + (["--closing-question", closing_question] if closing_question else []))

        yt_video = os.path.join(platform_dir, "youtube.mp4")
        yt_thumbnail = os.path.join(platform_dir, "thumb.png") if is_v2 else os.path.join(platform_dir, "_hook_work", "yt_hook_0.png")
        yt_marker = os.path.join(item_dir, "youtube_uploaded.txt")
        video_id = None
        if os.path.exists(yt_marker):
            # 2026-09-18: 34번이 유튜브 중복 업로드된 사고 재발 방지. 원인은 인스타그램 단계에서
            # GCM 인증창이 응답 없이 멈춰서(구 버전 코드, 지금은 타임아웃 있음) 스케줄러가 프로세스를
            # 강제 재시작했는데, done.txt가 없으니 유튜브 업로드까지 처음부터 다시 실행됐던 것.
            # 이 마커는 git으로 커밋되어(아래) 어느 컴퓨터가 재시도하든 "이미 올렸음"을 알 수 있다.
            with open(yt_marker, "r", encoding="utf-8") as f:
                marker_text = f.read().strip()
            video_id = marker_text.split()[0] if marker_text else None
            log(f"  유튜브는 이전 시도에서 이미 업로드됨, 건너뜀: {marker_text}")
        else:
            out = run([
                sys.executable, os.path.join(BASE_DIR, "scripts", "youtube_upload.py"),
                "--video", yt_video,
                "--title", meta["youtube_title"],
                "--description", meta["youtube_description"],
                "--privacy", meta.get("privacy", "private"),
                "--tags", meta.get("tags", ""),
                "--thumbnail", yt_thumbnail,
            ] + (["--synthetic"] if is_v2 else []))
            match = re.search(r"https://youtube\.com/shorts/(\S+)", out)
            video_id = match.group(1) if match else "unknown"
            with open(yt_marker, "w", encoding="utf-8") as f:
                f.write(f"{video_id} {datetime.now().isoformat()}")
            git_commit_push(
                [os.path.relpath(yt_marker, BASE_DIR)],
                f"mark: {name} 유튜브 업로드 완료 ({video_id})",
            )

        date_str = datetime.now().strftime("%Y-%m-%d")
        weekday_kr = ["월", "화", "수", "목", "금", "토", "일"][datetime.now().weekday()]
        day_dir = os.path.join(DELIVERY_DIR, f"{date_str}-{weekday_kr}")
        os.makedirs(day_dir, exist_ok=True)
        tiktok_video = os.path.join(platform_dir, "tiktok.mp4")
        shutil.copy2(yt_video, os.path.join(day_dir, f"유튜브_{date_str}_{name}.mp4"))
        if os.path.exists(tiktok_video):
            caption = meta.get("tiktok_caption", "")
            caption_part = sanitize_filename(caption) if caption else name
            tiktok_filename = f"틱톡_{date_str}_{caption_part}.mp4"
            shutil.copy2(tiktok_video, os.path.join(day_dir, tiktok_filename))
            try:
                tiktok_delivery_path = get_tiktok_delivery_path()
                # OneDrive로 리디렉션된 바탕화면에 파일명에 이모지가 들어간 채로 복사하면
                # cp949 인코딩 에러가 남 (2026-08-26/27 실제로 겪음, day_dir는 OneDrive 밖이라 문제없었음).
                # shutil.copy2는 물론 shutil.copyfile도 큰 파일(mp4)에서는 Windows용 내부 고속복사
                # 경로(_winapi 기반)를 타면서 같은 문제가 재현됨 — 그 경로를 아예 안 쓰도록
                # 순수 파이썬 청크 단위 read/write로 우회.
                with open(tiktok_video, "rb") as fsrc, open(os.path.join(tiktok_delivery_path, tiktok_filename), "wb") as fdst:
                    shutil.copyfileobj(fsrc, fdst)
                log(f"  틱톡 파일 복사 완료 ({tiktok_delivery_path}): {tiktok_filename}")
            except Exception as e:
                log(f"  바탕화면 복사 실패(건너뜀): {e}")
        log(f"  정리 완료: {day_dir}")

        tt_status, tt_err = send_tiktok_inbox(tiktok_video, platform_dir)

        ig_status, ig_err = "건너뜀", ""
        if meta.get("instagram", True) and os.path.exists(tiktok_video):
            ig_caption = meta.get("instagram_caption", meta.get("tiktok_caption", ""))
            ig_name = re.sub(r'[^A-Za-z0-9_-]', '', name) or "video"
            try:
                run([
                    sys.executable, os.path.join(BASE_DIR, "scripts", "publish_instagram.py"),
                    "--video", tiktok_video,
                    "--caption", ig_caption,
                    "--name", f"{date_str}_{ig_name}.mp4",
                ])
                log("  인스타그램 게시 완료")
                ig_status = "성공"
            except Exception as e:
                log(f"  인스타그램 게시 실패(건너뜀): {e}")
                ig_status, ig_err = "실패", notify.summarize_error(getattr(e, "detail", str(e)))

        with open(done_marker, "w", encoding="utf-8") as f:
            f.write(datetime.now().isoformat())
        log(f"done: {name}")
        report_upload(name, meta, video_id, ig_status, ig_err, tt_status, tt_err)
        rel_done = os.path.relpath(done_marker, BASE_DIR)
        rel_log = os.path.relpath(LOG_PATH, BASE_DIR)
        git_commit_push([rel_done, rel_log], f"done: {name}")
        return "processed"
    finally:
        release_lock(item_dir)


EXTRA_FROM_HOUR = 11  # 추가분은 11시 이후 실행에서만(아침 뉴스 쇼츠와 시간 간격)


def is_extra(item_dir):
    """meta.json에 "extra": true인 항목 = 하루 1편 뉴스 쇼츠와 별도로 하루 1편 더 나가는 추가분(2026-11-02 롱폼→쇼츠 재가공)."""
    try:
        with open(os.path.join(item_dir, "meta.json"), "r", encoding="utf-8") as f:
            return bool(json.load(f).get("extra"))
    except (OSError, ValueError):
        return False


def is_approved(item_dir):
    """meta.json의 "approved"(사장님이 확인한 날짜). 없으면 올리지 않는다(2026-12-25 사장님: 쇼츠는 내용·화면·사진을 다 확인받고 올린다)."""
    try:
        with open(os.path.join(item_dir, "meta.json"), "r", encoding="utf-8") as f:
            return bool(json.load(f).get("approved"))
    except (OSError, ValueError):
        return False


def not_before(item_dir):
    """meta.json의 "not_before"(YYYY-MM-DD). 그날 전에는 처리하지 않는다(2026-11-06, 06 예고 쇼츠를 공개일에 맞추려고)."""
    try:
        with open(os.path.join(item_dir, "meta.json"), "r", encoding="utf-8") as f:
            return str(json.load(f).get("not_before") or "")
    except (OSError, ValueError):
        return ""


def extra_slot_open(names):
    """오늘 11시 이후이고, 오늘 끝낸 추가분이 아직 없을 때만 추가분 1편을 허용한다(작업 스케줄러가 30분마다 돌아서
    이 제한이 없으면 대기 항목을 한 아침에 연달아 올려 버린다)."""
    now = datetime.now()
    if now.hour < EXTRA_FROM_HOUR:
        return False
    one_a_day = now.date().isoformat() <= ONE_SHORT_A_DAY_UNTIL
    for n in names:
        item_dir = os.path.join(QUEUE_DIR, n)
        done = os.path.join(item_dir, "done.txt")
        if (is_extra(item_dir) or one_a_day) and os.path.exists(done):
            with open(done, "r", encoding="utf-8") as f:
                if f.read().strip()[:10] == now.date().isoformat():
                    return False
    return True


# 2026-11-29 사장님 "ㄱㄱ": 하루 2편 날(107·114)에 노출이 거의 0이었던 가설을 시험 — 이 날짜까지는 쇼츠를 하루 1편만.
# 오늘 이미 쇼츠(일반이든 추가분이든)가 나갔으면 추가분은 다음 날로 미룬다. 12/21부터 원래대로(하루 2편 허용).
ONE_SHORT_A_DAY_UNTIL = "2026-12-20"


def main():
    if not os.path.isdir(QUEUE_DIR):
        log("큐 폴더 없음")
        return
    git_pull()  # 다른 컴퓨터가 먼저 처리/락 건 게 있는지 최신 상태부터 받아옴
    try:
        import quiet_window  # 조용한 시간(사장님이 Claude를 꺼 둬야 하는 구간) 예약·멈춤·되살림, scripts/quiet_windows.json
        quiet_window.ensure(log)
    except Exception as e:
        log(f"조용한 시간 점검 건너뜀: {e}")
    try:
        cleanup_uploaded_tiktok()  # 컴퓨터마다 따로 돌아야 하므로 락과 상관없이 매번 실행
    except Exception as e:
        log(f"틱톡 정리 건너뜀: {e}")
    try:
        import card_drafts  # 카드형: 11시까지 Claude 예약 작업이 안 올렸으면 대신 올린다
        card_drafts.fallback(QUEUE_DIR, log)
    except Exception as e:
        log(f"카드형 업로드 실패: {e}")
        notify.notify("❌ 쇼츠 업로드 실패", notify.summarize_error(e), priority=4)
    names = sorted(os.listdir(QUEUE_DIR))
    # 일반 항목(매일 밤 클라우드가 넣는 뉴스 쇼츠)을 먼저, '추가분'(롱폼 재가공 등)은 그 뒤에 본다
    items = [n for n in names if not is_extra(os.path.join(QUEUE_DIR, n))] + [n for n in names if is_extra(os.path.join(QUEUE_DIR, n))]
    processed = 0
    for name in items:
        item_dir = os.path.join(QUEUE_DIR, name)
        if not os.path.isdir(item_dir):
            continue
        if os.path.exists(os.path.join(item_dir, "done.txt")):
            continue
        if name.endswith("_card"):
            continue  # 카드형은 위 card_drafts가 따로 올린다
        if not is_approved(item_dir):
            log(f"사장님 확인 대기: {name}")
            continue
        if is_extra(item_dir) and not extra_slot_open(names):
            continue
        if not_before(item_dir) > datetime.now().date().isoformat():
            continue  # 롱폼 공개일 예고 쇼츠처럼 날짜를 맞춰야 하는 항목(meta "not_before": "YYYY-MM-DD")
        try:
            status = process_item(item_dir)
        except Exception as e:
            log(f"error on {name}: {e}")
            notify.notify(f"❌ daily.factlab 처리 실패 ({name[:2]}번)", notify.summarize_error(getattr(e, "detail", str(e))), priority=5, tags=["rotating_light"])
            break
        if status == "processed":
            processed += 1
            break  # 하루 1개만 처리
        if status == "locked":
            # 다른 컴퓨터가 오늘치를 이미 처리 중 -> 하루 1개 원칙을 지키기 위해 여기서 종료
            break
        # status == "invalid" 인 경우는 이 항목만 건너뛰고 다음 항목을 계속 확인
    if processed == 0:
        log("처리할 대기 항목 없음")


if __name__ == "__main__":
    main()
