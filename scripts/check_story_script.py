"""이야기형 대본 검사기 (2026-12-31). 표준 라이브러리만 쓴다.

  python scripts/check_story_script.py docs/growth/FIRST_10_SHORTS.md          # 쇼츠
  python scripts/check_story_script.py docs/growth/FIRST_3_LONGFORMS.md --long # 롱폼

보는 것: 길이, 첫 문장, 금지 표현, 출처, 서로 닮은 대본(찍어낸 느낌), 같은 말끝 반복. 오류가 있으면 종료코드 1.
사실이 맞는지는 이 도구가 모른다. 판결문·법령 원문 확인은 사람이나 Claude가 따로 한다."""
import difflib, re, sys
if (sys.stdout.encoding or "").lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")
BANNED = ["안녕하세요", "알아보겠습니다", "알아볼까요", "충격", "소름", "무조건", "100%", "구독과 좋아요", "지금 바로", "놀랍게도", "결론적으로", "다양한", "꼭 기억하세요"]
CPS = 6.1  # 우리 채널 실측: 쇼츠 254~289자가 약 43초(+15%), 롱폼 18번 3,054자가 약 8분(+30%)
n = lambda s: len(re.findall(r"[가-힣0-9A-Za-z]", s))


def parse(text):
    out, heads = [], [(m.start(), m.group(1)) for m in re.finditer(r"^#{2,3} (\d+[^\n]*)", text, re.M)]
    for m in re.finditer(r"```대본\n(.*?)```", text, re.S):
        title = [t for p, t in heads if p < m.start()][-1]
        prev = text.rfind("```", 0, m.start())
        out.append((title, text[prev + 3 if prev >= 0 else 0:m.start()], m.group(1)))
    return out


def main():
    long = "--long" in sys.argv
    items = parse(open([a for a in sys.argv[1:] if not a.startswith("--")][0], encoding="utf-8").read())
    bodies, bad = [], 0
    for title, meta, raw in items:
        body = re.sub(r"\[예시\]", "", raw); body = re.sub(r"\[[^\]]*\]", "", body)
        sents = [s.strip() for s in re.split(r"(?<=[.?!])\s+", body.strip()) if s.strip()]
        c, sec = n(body), n(body) / CPS; err, warn = [], []
        lo, hi = (450, 660) if long else (30, 60)  # 쇼츠 30~60초는 사장님 기획서 기준
        if not lo <= sec <= hi: err.append(f"길이 {sec:.0f}초 (목표 {lo}~{hi})")
        if not long and n(sents[0]) > 32: err.append(f"첫 문장이 김 ({n(sents[0])}자)")
        err += [f"금지 표현 '{b}'" for b in BANNED if b in body]
        urls = set(re.findall(r"https?://[^\s,]+", meta))
        if not any("law.go.kr" in u for u in urls): err.append("법령·판결 원문 출처 없음")
        if "⚠️" in meta: warn.append("원문 미확인 표시가 남아 있음 — 만들기 전에 확인")
        longs = [s for s in sents if n(s) > 60]
        if longs: warn.append(f"긴 문장 {len(longs)}개: {longs[0][:30]}…")
        ends = [re.sub(r"[.?!]", "", s)[-3:] for s in sents]
        for i in range(len(ends) - 3):
            if len(set(ends[i:i + 4])) == 1: warn.append(f"같은 말끝 4번 연속 '{ends[i]}'"); break
        for t2, b2 in bodies:
            r = difflib.SequenceMatcher(None, body, b2, autojunk=False).ratio()
            if r > 0.45: err.append(f"'{t2[:14]}'와 너무 닮음 {r:.0%}")
        bodies.append((title, body)); bad += bool(err)
        print(f"{'오류' if err else '통과'} | {title[:34]} | {c}자, 약 {sec:.0f}초, {len(sents)}문장" + "".join(f"\n   오류: {e}" for e in err) + "".join(f"\n   참고: {w}" for w in warn))
    print(f"\n{len(items)}편 중 오류 {bad}편"); sys.exit(1 if bad or not items else 0)


main()
