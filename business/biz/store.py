"""비공개 자료 보관함. 승인 기록·매출·유료 원고처럼 공개 저장소에 올리면 안 되는 것만 둔다.

위치: 환경변수 BIZ_PRIVATE > 원드라이브(두 컴퓨터가 같이 봄) > 저장소의 business_private/(git 제외)
손님 이름·메일은 여기에 두지 않는다(주문 서버에만 있다)."""
import json, os, tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BIZ = ROOT / "business"
OUT = Path(os.environ.get("BIZ_OUT") or ROOT / "output" / "business")
KST = timezone(timedelta(hours=9))


def private_dir():
    p = os.environ.get("BIZ_PRIVATE")
    if not p:
        shared = Path(os.environ.get("OneDrive", "")) / "바탕 화면" / "클로드코드1"
        p = shared / "도장찍기전에_상품" if os.environ.get("OneDrive") and shared.is_dir() else ROOT / "business_private"
    p = Path(p)
    p.mkdir(parents=True, exist_ok=True)
    return p


def load(name, default):
    p = private_dir() / f"{name}.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else default


def save(name, data):
    """쓰다가 꺼져도 원래 파일이 남게, 옆에 쓰고 바꿔 끼운다."""
    p = private_dir() / f"{name}.json"
    fd, tmp = tempfile.mkstemp(dir=p.parent, suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    os.replace(tmp, p)


def public(name):
    return json.loads((BIZ / "data" / f"{name}.json").read_text(encoding="utf-8"))


def now():
    return datetime.now(KST).strftime("%Y-%m-%d %H:%M")


NOT_HUMAN = ("claude", "클로드", "ai", "gpt", "자동", "봇", "bot", "system")


def human(name):
    """확인·승인 칸에는 사람 이름만. AI 이름이나 빈칸은 받지 않는다."""
    n = (name or "").strip()
    if len(n) < 2 or any(n.lower() == x or n.lower().startswith(x + " ") for x in NOT_HUMAN) or "claude" in n.lower() or "클로드" in n:
        raise ValueError("사람 이름을 적어 주세요. AI는 확인이나 승인을 할 수 없습니다.")
    return n[:40]
