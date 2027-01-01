"""카드형 쇼츠 meta.json 검사기(표준 라이브러리만 — 클라우드에서도 돈다). 사용: python scripts/validate_card_meta.py <meta.json>
ERROR가 있으면 종료코드 1. 규칙은 docs/script_template_card.md. 글자 폭은 어림값이고, 정확한 검사는 make_card_short.py가 한다."""
import glob
import json
import os
import re
import sys
from datetime import datetime, timedelta, timezone

sys.stdout.reconfigure(encoding="utf-8")
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def units(s):
    return sum(0.28 if c == " " else 1.0 if "가" <= c <= "힣" else 0.62 for c in s.replace("{", "").replace("}", ""))


def check(m, folder="."):
    e = []
    if m.get("format") != "card":
        e.append('format은 "card"')
    if "approved" in m:
        e.append("approved는 사장님 확인 뒤에만 넣는다 — 지울 것")
    for k in ("youtube_title", "youtube_description", "tags", "linked_longform", "answer", "answer_quote", "sources"):
        if not m.get(k):
            e.append(f"{k} 누락")
    c = m.get("card") or {}
    t, rows = c.get("title") or [], c.get("rows") or []
    if len(t) != 2:
        e.append("card.title은 2줄")
    if not 1 <= len(rows) <= 3:
        e.append("card.rows는 1~3줄")
    for ln in t:
        if units(ln) > 8.4:
            e.append(f"제목 줄이 김({units(ln):.1f}/8.4): {ln}")
    big = 70  # 렌더러가 긴 금액을 이 크기 근처까지 줄인다
    for r in rows:
        if len(r) < 2 or 46 * units(r[0]) + big * units(r[1]) > 800:
            e.append(f"비교 줄이 김: {r}")
    bar, cta, ev = c.get("bar") or "", c.get("cta") or "", c.get("evidence")
    if ev:  # 증거형(12/30): 빨간 줄 대신 국가법령정보센터 실제 화면. 답은 반드시 가린다
        if not os.path.exists(os.path.join(folder, str(ev.get("image")))):
            e.append("evidence.image 파일이 항목 폴더에 없음(scripts/capture_law.mjs로 찍는다)")
        for k in ("mask", "mask_label", "underline", "hint", "url", "text"):
            if not ev.get(k):
                e.append(f"evidence.{k} 누락")
        if units(ev.get("hint") or "") > 19:
            e.append("evidence.hint가 김(19자 안팎)")
        if "law.go.kr" not in str(ev.get("url")) or "국가법령정보센터 화면(" not in " ".join(c.get("notes") or []):
            e.append("증거형은 law.go.kr 화면만, notes에 '국가법령정보센터 화면(찍은 날)'을 적는다")
        if re.sub(r"\s", "", str(m.get("answer"))) not in re.sub(r"\s", "", str(ev.get("text"))):
            e.append("가린 답(answer)이 찍은 조문 안에 없음")
        if bar:
            e.append("증거형에는 card.bar를 넣지 않는다")
    elif not isinstance(bar, str) or not bar or units(bar) > 13:
        e.append("card.bar는 짧은 한 문장(13자 안팎)")
    if not cta or units(cta) > 15 or "아래 영상" not in cta:
        e.append("card.cta는 '아래 영상'을 넣은 짧은 한 문장(예: '답은 아래 영상을 누르세요') — 이 말이 있어야 화살표가 나온다")
    if c.get("share"):
        e.append("card.share는 쓰지 않는다 — 부탁은 '아래 영상 누르기' 하나만(12/27)")
    head = " ".join(t).replace("{", "").replace("}", "")
    if re.search(r"전에|보세요|하세요|확인|총정리|알아야|꼭 ", head):
        e.append(f"제목이 안내문 같음: '{head}' — '똑같은데 왜 다르지?'처럼 말이 안 맞아 궁금해지는 상황으로 쓸 것(12/27: 안내문 제목 145는 85%가 바로 넘김)")
    if len(rows) < 2:
        e.append("비교할 두 줄이 있어야 궁금해진다(card.rows 2줄 이상)")
    notes = c.get("notes") or []
    if not 1 <= len(notes) <= 2 or any(units(n) > 27 for n in notes):
        e.append("card.notes는 1~2줄, 한 줄 27자 안팎(가정·기준) — 왼쪽에 화살표가 들어간다")
    shown = " ".join([*t, *(" ".join(map(str, r[:2])) for r in rows), str(bar), str((ev or {}).get("hint") or "")])
    nums = {re.sub(r"\s", "", x) for x in re.findall(r"\d[\d,.]*[조억천백만]*(?:\s?\d[\d,.]*[억천백만]+)*", shown)} - {"0"}  # "2억 2천만"은 하나로 센다
    if len(nums) > 3 or "%" in shown:
        e.append("큰 글자에 숫자가 너무 많거나 %가 있음")
    ans = str(m.get("answer") or "").strip()
    if ans and ans in shown + cta + str(m.get("youtube_title")) + str(m.get("youtube_description")):
        e.append("가려야 할 답(answer)이 화면·제목·설명에 나옴")
    d = str(m.get("youtube_description") or "")
    vid = str(m.get("linked_longform") or "")
    if vid and f"youtu.be/{vid}" not in d:
        e.append("설명에 연결할 롱폼 주소가 없음")
    if "구독하고 놓치지 마세요." not in d or "팔로우" in d:
        e.append("설명에 '구독하고 놓치지 마세요.' 필요, '팔로우' 금지")
    if "가정" not in d:
        e.append("설명에 '가정' 조건 안내 필요")
    with open(os.path.join(BASE, "docs", "longform_list.md"), encoding="utf-8") as f:
        row = next((x for x in f if vid and f"`{vid}`" in x), "")
    start = re.search(r"\((\d{4}-\d\d-\d\d)부터\)", row)
    today = datetime.now(timezone(timedelta(hours=9))).date().isoformat()
    if re.search("점검표|체크리스트", json.dumps([c, m.get("youtube_title"), d], ensure_ascii=False)) and "점검표 있음" not in row:
        e.append("점검표 이야기는 docs/longform_list.md에 '점검표 있음'이라고 적힌 롱폼에만 쓴다(없는 것을 준다고 하면 거짓말)")
    if "사용 가능" not in row or (start and start.group(1) > today):
        e.append("linked_longform이 docs/longform_list.md에서 지금 '사용 가능'한 롱폼이 아님")
    folder = row.split("|")[1].strip() if row else "없음"
    q = re.sub(r"\s+", "", str(m.get("answer_quote") or ""))
    text = "".join(re.sub(r"\s+", "", str(s.get("voice") or "")) for p in glob.glob(os.path.join(BASE, "input", "longform", folder, "meta.json"))
                   for ch in json.load(open(p, encoding="utf-8")).get("chapters", []) for s in ch.get("scenes", []))
    if q and q not in text:
        e.append("answer_quote가 연결할 롱폼 대본에 그대로 있지 않음(답이 롱폼에 실제로 있어야 한다)")
    elif q:
        pos = text.index(q) / len(text)
        if pos > 0.5:
            e.append(f"답이 롱폼의 {pos:.0%} 지점에 나옴 — 눌러도 한참 찾아야 한다. 앞쪽 절반(앞일수록 좋다)에서 답이 나오는 질문을 고를 것")
        if "바로" in cta and pos > 0.05:
            e.append(f"답이 {pos:.0%} 지점이라 cta에 '바로'를 쓰면 거짓말이 된다")
    return e


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as fh:
        errs = check(json.load(fh), os.path.dirname(os.path.abspath(sys.argv[1])))
    for x in errs:
        print("ERROR", x)
    print(f"ERROR {len(errs)}개")
    sys.exit(1 if errs else 0)
