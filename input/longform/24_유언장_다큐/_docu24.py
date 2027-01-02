"""24번 다큐 개선판 장면 목록(2027-01-01). 대본·목소리는 원본 그대로, 화면만 새로. 읽는 프로그램: scripts/make_docu.py
원칙: 판결문에 있는 사실은 '판결문 내용/원문', 만든 그림은 '재연 그림/이해를 돕는 그림', 숫자 예시는 '계산 예시(가정)', 우리 생각은 '제작진 의견'으로 화면에 구분한다."""
import hashlib, json, os
R = "C:/Users/dbswp/ShortsAutoRender/longform/"
NEW, OLD, STORY, DOC = R + "24_개선판_다큐/art/", R + "24_유언장빈칸5개/_work/images/", "C:/shorts_auto/input/story/", R + "24_개선판_다큐/docs/"
O = dict(stamp="c07553d89d8b", armchair="6dd735407b13", safebox="d16cecc1e926", family="1d7eed22face", chair="cfc70f816045", letter="e504760b505a", banker="61a488daab23", oldhand="384c3c6bff8b", roofs="acc8472af328", desk89="aa30c143a6a3",
         envback="9280bfd0a158", hallway="03e399ce5a7c", twopaper="c8f23e334b65", penwrite="eb85ea1aeab8", redev="37733d62ab35", freshpaper="f73dacba3cbe", sib4="63d9b7a724a5", hospbed="896b63903fb4", bedside="9f117057e51a",
         couple="b78c35d06d0b", drawer="b3129f4dafa5", phone="5b23c8a1b12d", scale="55bb40f13f7a", nightdesk="b3d9107cb91c", mother="1b6c75db8b1e", steps="2af6a39d5867", thumbred="7fb5ad1eeb09", check1="442fa488ea2b", check2="f8ffdc51858b")


def IMG(n):
    p = OLD + f"art_{O[n]}.png" if n in O else STORY + n if "/" in n else NEW + n + ".png"
    if not os.path.exists(p): raise SystemExit("그림이 없습니다: " + p)
    return p


E, ADDR, DATE, NAME, BODY = ["", "empty"], ["○○동 12-3, 101동 502호", "ok"], ["2027년 1월 3일", "ok"], ["○ ○ ○", "ok"], ["모든 재산을 …에게 준다", "ok"]
SEAL = ["", "seal"]
FULL = [SEAL, ADDR, DATE, NAME, BODY]
AMSA = [SEAL, ["암사동에서", "bad"], ["2005년 11월 2일", "ok"], ["○ ○ ○", "ok"], ["모든 재산을 아들에게", "ok"]]
C1, C1B, C2, C3, C4, C5, C6 = "대법원 2006다25103 · 2006. 9. 8. 선고", "1심 서울중앙지법 2003가합86119 등", "대법원 2012다71688 · 2014. 9. 26. 선고", "대법원 97다38510 · 1998. 6. 12. 선고", "대법원 2009다9768 · 2009. 5. 14. 선고", "대법원 2024다260146 · 2026. 6. 24. 선고", "대법원 2024다309430 · 2026. 4. 2. 선고"


def big(lines, at=0.0, **k): return dict(k="big", lines=lines if isinstance(lines, list) else [lines], at=at, **k)
def stp(text, at=0.0, **k): return dict(k="stamp", text=text, at=at, **k)
def chap(no, name): return dict(k="chap", no=no, name=name, at=0.1)
def case(text, at=0.3): return dict(k="case", text=text, at=at)
def opt(q, o, at=0.0, **k): return dict(k="opt", q=q, o=o, at=at, **k)
def vs(l, r, at=0.0, **k): return dict(k="vs", l=l, r=r, at=at, **k)
def it(s, at, **k): return dict(s=s, at=at, **k)
def pt(d, l, at, **k): return dict(d=d, l=l, at=at, **k)
def im(src, cam, tag="재연", **k): return dict(src=src, cam=cam, tag=tag, **k)


SHOTS = [
    # 0장: 15초 안에 갈등 — 123억, 도장 하나, 정반대 결과 두 개
    (0, None, "img", im("stamp", [.5, .45, 1.05, .42, .5, 1.32], tr="cut", ov=[big(["직접 쓴 {123억} 유언장"], 0.0, size=150, y=330), stp("무효", "무효가", y=590, size=230)])),
    (1, None, "paper", dict(rows=[["", "bad"], ["직접 씀", "ok"], ["직접 씀", "ok"], ["직접 씀", "ok"], ["전 재산을 대학에 기부", "ok"]], bg="bank_hall", focus=0, move=2.4, tag="설명", tr="zoom")),
    (2, None, "img", im("thumb", [.6, .55, 1.5, .45, .5, 1.15], dark=.8, tr="push", ov=[big("도장까지 찍었는데", 0.2, y=300, size=120), stp("무효", "무효가", y=560, size=200)])),
    (2, "반대로,", "img", im("envelope_back", [.45, .5, 1.1, .55, .5, 1.35], dark=.8, tr="push", ov=[big("주소가 빠진 줄 알았는데", 0.2, y=300, size=112), stp("유효", "살아난", y=560, size=200, col="green")])),
    (3, None, "split", dict(src_l="thumb", src_r="envelope_back", tag="재연", tr="zoom", ov=[big("무엇이 {갈랐을까요?}", 0.05, size=150)], dark=.5)),
    (3, "빈칸", "paper", dict(rows=[E, E, E, E, E], bg="shelf", tag="설명", focus=None)),
    (4, None, "img", im("check1", [.5, .5, 1.0, .68, .48, 1.22], None, tr="push")),
    # 1장: 도장
    (5, None, "img", im("armchair", [.35, .5, 1.25, .62, .55, 1.12], tr="fade", ov=[chap("첫 번째 칸", "도장"), case(C1, 2.0)])),
    (5, "세상을", "img", im("campus", [.6, .5, 1.05, .45, .45, 1.3])),
    (6, None, "img", im("vault_row", [.5, .5, 1.02, .5, .6, 1.55], ov=[big("은행 대여금고", 0.3, y=300, size=110)])),
    (7, None, "img", im("safebox", [.5, .5, 1.1, .55, .4, 1.6], tr="zoom")),
    (7, "본인이", "paper", dict(rows=[["", "empty"], ["직접 씀", "ok"], ["직접 씀", "ok"], ["직접 씀", "ok"], ["전 재산을 대학에 기부", "ok"]], bg="bank_hall", tag="판결", focus=4, move=1.8)),
    (8, None, "img", im("family", [.5, .45, 1.3, .5, .5, 1.05], ov=[big("예금 약 {#억 원}", "은행에", y=300, size=130, count=123)])),
    (9, None, "split", dict(src_l="family", src_r="campus", tag="판결", tr="push", cam_l=[.4, .4, 1.3, .45, .45, 1.5], cam_r=[.6, .5, 1.5, .55, .45, 1.3], dark=.5, ov=[vs(["유족", ["도장이 없으니", "무효다"], "red"], ["대학", ["본인의 뜻이니", "유효하다"], "green"], r_at="대학도", size=100)])),
    (10, None, "img", im("gavel_low", [.5, .5, 1.02, .5, .45, 1.4], dark=.85, ov=[big(["내가 {판사}라면?"], 0.1, size=170, y=430, end="본인")])),
    (10, "본인", "img", im("court_out", [.5, .6, 1.1, .5, .45, 1.3], None, dim=.55, ov=[opt(["내가 {판사}라면?"], ["본인 뜻이 분명 → 유효", "도장이 없다 → 무효"], 0.0, o_at=0.1, wait=True)])),
    (11, None, "img", im("gavel_low", [.5, .42, 1.9, .5, .42, 1.55], "판결", tr="cut", ov=[case(C1, 0), big("대법원의 답은", 0.0, y=270, size=100), stp("무효", "무효였습니다", y=540, size=260)])),
    (12, None, "doc", dict(doc="v25103", hl="맞더라도,", head=C1, bg="shelf", tag="원문", tr="fade")),
    (13, None, "img", im("chair", [.5, .5, 1.05, .5, .45, 1.25], dark=.9, ov=[big("왜 이렇게 {엄격}할까", "이유가", y=300, size=110)])),
    (14, None, "img", im("letter", [.4, .5, 1.1, .6, .5, 1.3])),
    (14, "이게", "img", im("armchair", [.62, .62, 1.7, .62, .5, 1.35], ov=[big(["물어볼 사람이", "{이제 없다}"], "물어볼", y=430, size=130)])),
    (15, None, "paper", dict(rows=[E, E, E, E, E], bg="gavel_low", tag="설명", focus=None, ov=[])),
    (16, None, "img", im("banker", [.35, .45, 1.1, .6, .45, 1.25], tr="push", ov=[big("더 안타까운 사실", 0.1, y=770, size=100, end="이분은")])),
    (16, "유언", "img", im("booklet", [.5, .5, 1.05, .45, .5, 1.3], ov=[big(["유언 쓰는 법", "{정리 자료}"], 0.1, pos="r", size=100, y=400)])),
    (17, None, "doc", dict(doc="guide", hl=0.7, head=C1B, bg="booklet", tag="원문")),
    (18, None, "split", dict(src_l="penwrite", src_r="stamp", tag="설명", tr="push", dark=.5, cam_r=[.45, .4, 1.3, .45, .45, 1.5], ov=[vs(["이름", ["직접 쓰기"], "gold"], ["도장", ["따로 찍기"], "gold"], r_at="도장은", size=120)])),
    (18, "없으면", "img", im("thumb", [.42, .48, 1.15, .42, .52, 1.55], ov=[case(C3, 0.3), big("{손도장}도 인정", "손도장도", y=310, size=130)])),
    (19, None, "paper", dict(rows=[SEAL, E, E, E, E], fill={0: "채웠습니다."}, bg="bank_hall", tag="설명", focus=0, tr="zoom")),
    # 2장: 주소
    (20, None, "img", im("oldhand", [.45, .5, 1.3, .55, .5, 1.1], ov=[chap("두 번째 칸", "주소"), case(C2, 1.6)])),
    (20, "2005년", "img", im("father_son", [.5, .5, 1.05, .45, .5, 1.25], tr="fade")),
    (21, None, "doc", dict(doc="amsa", hl="불협화음을", head=C2, bg="father_son", tag="원문")),
    (22, None, "paper", dict(rows=[SEAL, E, ["2005년 11월 2일", "ok"], ["○ ○ ○ (주민등록번호도 씀)", "ok"], ["모든 재산을 아들에게", "ok"]], fill={2: "날짜도,", 3: "이름도,", 0: "도장도,"}, bg="father_son", tag="판결", focus=None, tr="push")),
    (22, "그런데", "doc", dict(doc="amsa2", hl=1.0, head=C2, bg="alley_night", tag="원문")),
    (23, None, "img", im("alley_night", [.5, .55, 1.05, .5, .45, 1.45], tr="zoom", ov=[big('"암사동에서"', 0.1, size=190, y=400), big("이 {다섯 글자}", "다섯", size=100, y=600)])),
    (24, None, "img", im("hallway", [.6, .5, 1.3, .45, .5, 1.1], "판결", tr="push", ov=[case(C2, 0), vs(["2심", ["유효"], "green"], ["대법원", ["무효"], "red"], l_at=0.1, r_at="뒤집어요.", size=170)], dark=.55)),
    (25, None, "img", im("roofs", [.5, .6, 1.02, .5, .4, 1.5], tr="fade")),
    (25, "동네", "img", im("one_house", [.5, .5, 1.05, .6, .62, 1.7], ov=[big(["동네 이름만으로는", "{어느 집}인지 모른다"], 0.3, y=330, size=104)])),
    (26, None, "doc", dict(doc="addr", hl=0.3, head=C2, bg="roofs", tag="원문")),
    (27, None, "img", im("desk89", [.35, .5, 1.3, .6, .5, 1.1], tr="push", ov=[case(C3, 0.4), big("{1989년}에 쓴 유언장", "1989년에", y=310, size=116)])),
    (28, None, "doc", dict(doc="seoul", hl="서울에서,", head=C3, bg="desk89", tag="원문")),
    (28, "암사동보다", "img", im("city_dawn", [.5, .6, 1.3, .5, .5, 1.05], None, dim=.35, ov=[opt(['"{서울에서}"라고만 적었다'], ["유효", "무효"], 0.0, o_at="유효일까요,", wait=True)])),
    (29, None, "img", im("city_dawn", [.5, .5, 1.05, .5, .45, 1.15], "판결", tr="cut", dim=.35, ov=[case(C3, 0), big("답은", 0.0, y=270, size=100), stp("유효", "유효입니다.", y=540, size=260, col="green")])),
    (30, None, "img", im("envback", [.5, .5, 1.1, .5, .55, 1.5], tr="zoom")),
    (30, "뒷면에", "doc", dict(doc="envel", hl=0.3, head=C3, bg="envback", tag="원문")),
    (31, None, "img", im("envelope_back", [.5, .5, 1.35, .5, .5, 1.1], "판결", tr="push", ov=[big(["종이 + 봉투", "= {하나의 유언장}"], 0.4, y=400, size=140)])),
    (32, None, "split", dict(src_l="alley_night", src_r="envelope_back", tag="판결", dark=.5, tr="push", ov=[vs(['"암사동에서"', ["무효"], "red"], ['"서울에서" + 봉투 주소', ["유효"], "green"], size=170, l_at=0.2, r_at="결과는")])),
    (33, None, "img", im("steps", [.5, .6, 1.3, .5, .45, 1.05], ov=[big(["{재판}까지 가서야", "인정받았다"], "재판까지", y=380, size=120)])),
    (34, None, "img", im("doors", [.5, .5, 1.0, .5, .5, 1.5], "설명", ov=[big(["번지와 {호수}까지"], "번지와", y=330, size=140)])),
    (34, "제일", "paper", dict(rows=[SEAL, ADDR, E, E, E], fill={1: 0.5}, bg="doors", tag="설명", focus=1, tr="zoom", move=1.2)),
    # 3장: 날짜
    (35, None, "img", im("calendar", [.5, .5, 1.4, .5, .45, 1.1], ov=[chap("세 번째 칸", "날짜"), case(C4, 2.0)])),
    (35, "연도도", "img", im("magnifier", [.5, .55, 1.05, .55, .5, 1.35], None, dim=.45, ov=[opt(['"{2002년 12월}"', "이 날짜, 괜찮을까요?"], ["괜찮다", "안 된다"], 0.0, o_at=0.5, wait=True)])),
    (36, None, "paper", dict(rows=[E, E, ["2002년 12월", "bad"], E, E], bg="calendar", tag="판결", focus=2, tr="cut", move=1.0, ov=[stp("무효", "무효였습니다.", pos="r", y=640, size=190), case(C4, 0.3)])),
    (37, None, "img", im("certificate", [.5, .5, 1.1, .5, .5, 1.5], ov=[big(["나중에 붙인", "{인감증명서}도"], "인감증명서를", pos="l", y=350, size=104)])),
    (37, "그것도", "doc", dict(doc="date", hl=0.2, head=C4, bg="certificate", tag="원문")),
    (38, None, "img", im("hourglass", [.5, .5, 1.05, .5, .5, 1.25], "설명", tr="push", ov=[big("왜 {하루}까지?", 0.1, pos="l", y=430, size=140)])),
    (39, None, "img", im("twopaper", [.3, .5, 1.5, .7, .5, 1.35], "설명", ov=[vs(["먼저 쓴 것", ["부딪히면", "힘을 잃음"], "red"], ["나중에 쓴 것", ["이쪽을", "따른다"], "green"], l_at=0.4, r_at="나중에", size=110)], dark=.7)),
    (39, "날짜가", "img", im("twopaper", [.5, .5, 1.05, .5, .5, 1.25], "설명", dark=.6, ov=[big(["날짜가 없으면", "{순서를 알 수 없다}"], 0.2, y=420, size=124)])),
    (40, None, "img", im("penwrite", [.5, .5, 1.1, .45, .55, 1.5], "설명", ov=[big("몇 년 · 몇 월 · {며칠}", "몇", y=270, size=124)])),
    (41, None, "paper", dict(rows=[SEAL, ADDR, DATE, E, E], fill={2: 0.25}, bg="calendar", tag="설명", focus=2, tr="zoom", move=0.9)),
    # 4장: 이름 · 내용 전부
    (42, None, "paper", dict(rows=FULL, fill={3: "이름,", 4: "내용"}, bg="nightdesk", tag="설명", focus=3, focus0=2, move=1.4)),
    (42, "둘", "img", im("oldhand", [.55, .55, 1.15, .5, .5, 1.5], "설명", ov=[big(["둘 다 {직접 손으로}"], 0.1, y=270, size=130)])),
    (43, None, "img", im("typewriter", [.35, .5, 1.1, .55, .5, 1.35], "설명", tr="push", ov=[big("컴퓨터로 치고 이름만", 0.2, y=250, size=104), stp("안 됨", "안", y=520, size=170)])),
    (43, "복사한", "img", im("typewriter", [.8, .6, 2.0, .72, .6, 1.6], "판결", ov=[case(C3, 0.2), big("복사한 종이", 0.1, y=290, size=116), stp("안 됨", "인정되지", y=520, size=170)])),
    (44, None, "img", im("scissors", [.5, .5, 1.3, .45, .55, 1.05], "설명", tr="push", ov=[big(["다 썼는데", "{금액}을 고쳤다"], "다", y=380, size=130, end="이대로")])),
    (44, "새", "img", im("scissors", [.4, .6, 1.5, .45, .55, 1.7], None, dim=.5, ov=[opt(["두 줄 긋고 새로 쓰면 {끝?}"], ["이대로 끝", "더 할 일이 있다"], 0.0, o_at=0.4, wait=True)])),
    (45, None, "doc", dict(doc="a1066", hl=0.6, head="민법 제1066조 제2항 (고칠 때)", bg="scissors", tag="법", tr="fade")),
    (46, None, "img", im("magnifier", [.55, .5, 1.5, .5, .5, 1.2], "판결", ov=[case(C3, 0.3), big(["{뻔한 오타}는", "봐준 적 있음"], "오타를", y=400, size=120)])),
    (46, "하지만", "img", im("freshpaper", [.45, .55, 1.1, .5, .5, 1.35], "의견", ov=[big(["금액 · 받는 사람을 바꾼다면", "{새 종이에 처음부터}"], 0.3, y=330, size=108)])),
    (47, None, "paper", dict(rows=FULL, fill={4: "내용,", 2: "날짜,", 1: "주소,", 3: "이름,", 0: "도장."}, bg="nightdesk", tag="설명", focus=None, tr="zoom")),
    (47, "지금", "paper", dict(rows=FULL, bg="nightdesk", tag="설명", focus=None, tr="cut", ov=[])),
    # 5장: 다 채웠는데도 재판 — 반전
    (48, None, "img", im("redev", [.5, .5, 1.05, .5, .45, 1.35], tr="fade", ov=[dict(k="chap", no="그런데", name="다 채우고도 재판까지", at=0.1, hold=2.8)])),
    (49, None, "img", im("sib4", [.5, .5, 1.3, .5, .48, 1.05], "판결", ov=[case(C5, 0), dict(k="big", lines=["자녀 네 명, {서로 다른 비율}"], at="자녀", y=290, size=96), dict(k="big", lines=["35% · 35% · 19% · 11%"], at="서로", y=450, size=130), dict(k="big", lines=["판결문의 1.75/5 · 1.75/5 · 0.95/5 · 0.55/5를 %로 바꾼 값"], at="서로", y=580, size=50)])),
    (50, None, "img", im("excavator", [.4, .5, 1.1, .6, .5, 1.3], "판결", tr="push", ov=[dict(k="line", at=0.1, pts=[pt("2016년 11월", "유언장을 씀", 0.2), pt("2019년 3월", "8억 원에\n팔기로 계약", "8억", c="gold"), pt("19일 뒤", "세상을 떠남", "19일", c="red")])])),
    (51, None, "img", im("signing_sale", [.5, .5, 1.3, .5, .45, 1.05], None, dim=.5, ov=[opt(["적어 둔 재산을 팔았다", "{유언도 없던 일?}"], ["없던 일이 된다", "꼭 그렇진 않다"], 0.1, o_at="그럼", wait=True)])),
    (52, None, "img", im("judge_hands", [.5, .5, 1.1, .5, .5, 1.35], "판결", tr="push", dark=.5, ov=[case(C5, 0), vs(["2심", ["팔았으니", "거둔 것"], "red"], ["대법원 2026년 6월", ["다시", "살펴보라"], "green"], l_at=0.1, r_at="대법원은", size=120)])),
    (53, None, "doc", dict(doc="sold", hl=0.5, head=C5, bg="signing_sale", tag="원문")),
    (54, None, "img", im("keys_coins", [.3, .6, 1.5, .65, .55, 1.15], "의견", tr="push")),
    (54, "적은", "img", im("freshpaper", [.6, .5, 1.5, .45, .55, 1.15], "의견", ov=[big(["재산을 팔았다면", "{유언장도 새로}"], "팔았다면,", y=390, size=134)])),
    (55, None, "img", im("two_sib", [.5, .5, 1.05, .5, .5, 1.3])),
    # 6장: 말로 남긴 유언
    (56, None, "img", im("night_window", [.5, .5, 1.05, .6, .65, 1.6], ov=[dict(k="chap", no="손으로 쓸 수 없다면", name="말로 남긴 유언", at=0.1, hold=2.6)])),
    (56, "2021년,", "img", im("hospbed", [.4, .5, 1.05, .6, .55, 1.3], ov=[case(C6, 0.3)])),
    (56, "산소호흡기를", "img", im("oxygen", [.5, .5, 1.1, .5, .5, 1.45])),
    (57, None, "img", im("bedside", [.35, .5, 1.3, .5, .5, 1.1], tr="push", ov=[big("증인 1: {받아 적고 읽음}", 0.3, y=230, size=90, end="다른")])),
    (57, "다른", "img", im("bedside", [.85, .3, 2.0, .78, .35, 1.6], tr="fade", ov=[big("증인 2(변호사): {촬영}", 0.2, y=250, size=90)])),
    (58, None, "img", im("bus_stop_rain", [.5, .5, 1.3, .5, .5, 1.05], "판결", ov=[big("{사흘 뒤} 세상을 떠남", 0.2, y=250, size=110)])),
    (59, None, "img", im("recorder", [.5, .5, 1.05, .52, .5, 1.5], "판결", tr="push", ov=[case(C6, 0), big("2심: [인정 안 함]", 0.1, y=310, size=120), big('"녹음도 할 수 있었다"', "녹음으로", y=470, size=100)])),
    (59, "2026년", "doc", dict(doc="oral", hl="단정할", head=C6, bg="recorder", tag="원문")),
    (60, None, "img", im("hourglass", [.5, .55, 1.6, .5, .5, 1.1], "판결", ov=[big(["유언에서 대법원 판결까지", "{약 5년}"], 0.1, pos="c", y=420, size=130)])),
    (61, None, "doc", dict(doc="a1070", hl=0.8, head="민법 제1070조 제1항 (말로 남기는 유언)", bg="hospbed", tag="법")),
    (62, None, "img", im("two_chairs", [.5, .55, 1.3, .5, .5, 1.05], "법", tr="push", dark=.75, ov=[big(["증인 {2명 이상}"], "증인이", y=330, size=150)])),
    (62, "급한", "img", im("court_out", [.5, .4, 1.5, .5, .55, 1.1], "법", ov=[big(["급한 사정이 끝난 날부터", "{7일 안에} 법원에"], 0.2, y=380, size=120)])),
    (63, None, "img", im("couple", [.5, .45, 1.25, .5, .5, 1.05], "의견", ov=[big("{건강할 때} 쓰기", "건강하실", y=770, size=116)])),
    # 7장: 발견했다면
    (64, None, "img", im("drawer", [.4, .5, 1.05, .6, .55, 1.45], ov=[dict(k="chap", no="이번에는 반대로", name="유언장을 찾았다면", at=0.1, hold=2.8)])),
    (65, None, "img", im("phone", [.35, .5, 1.5, .5, .5, 1.1], tr="push", ov=[big(["사진부터 올리기 전에", "{먼저 할 일}"], "먼저", y=330, size=120)])),
    (66, None, "img", im("clerk", [.5, .5, 1.05, .5, .5, 1.35], "법", dark=.7, ov=[dict(k="list", at=0.0, y=460, items=[it("종이는 {그대로}", "그대로", m="1", c="gold"), it("지체 없이 {법원에}", "지체", m="2", c="gold"), it("확인받기 = {검인}", "검인이라고", m="3", c="gold")])])),
    (67, None, "img", im("magnifier", [.5, .5, 1.1, .5, .55, 1.4], "판결", tr="push", dark=.7, ov=[case(C3, 0.4), big(["검인을 받으면 [유효?]"], "검인을", y=300, size=130), stp("아닙니다", "아닙니다.", y=560, size=150)])),
    (67, "위조를", "img", im("clerk", [.5, .6, 1.6, .5, .5, 1.2], "설명", dark=.6, ov=[vs(["검인", ["지금 상태를", "확인해 둠"], "green"], ["유효 · 무효", ["따로", "다툰다"], "red"], l_at=0.1, r_at="유효한지는", size=110)])),
    (68, None, "img", im("hide", [.55, .5, 1.1, .5, .5, 1.4], "재연", tr="fade")),
    (68, "상속받을", "doc", dict(doc="a1004", hl=0.1, head="민법 제1004조 제5호 (상속인이 되지 못하는 사람)", bg="burn", tag="법")),
    # 8장: 완벽하게 써도 남는 두 가지
    (69, None, "paper", dict(rows=[SEAL, ADDR, DATE, NAME, ["전부 큰아이에게 준다", "ok"]], fill={4: "전부"}, bg="nightdesk", tag="예시", focus=4, focus0=1, move=2.6)),
    (69, "그럼", "img", im("outside_door", [.5, .5, 1.05, .5, .55, 1.3], ov=[big("그럼 {끝}일까요?", 0.0, y=300, size=140)])),
    (70, None, "img", im("scale", [.5, .5, 1.3, .5, .5, 1.05], "법", tr="push", ov=[big(["법이 지켜 주는 {최소한의 몫}"], "법이", y=230, size=100)])),
    (70, "원래", "img", im("coins_half", [.5, .5, 1.05, .5, .5, 1.35], "법", ov=[big(["원래 받을 몫의 {절반}"], 0.2, y=270, size=120)])),
    (71, None, "img", im("coins_half", [.5, .5, 1.5, .5, .5, 1.3], "예시", dark=.45, ov=[dict(k="coins", at=0.3, title="배우자 없음 · 빚 없음 · 미리 준 재산 없음", st=["원래", 99, 99], caps=["남긴 재산 {4억 원}, 자녀 둘", "원래 몫은 {2억 원}씩", "", ""])])),
    (72, None, "img", im("coins_half", [.5, .5, 1.3, .5, .5, 1.15], "예시", dark=.45, tr="cut", ov=[dict(k="coins", at=0.0, title="배우자 없음 · 빚 없음 · 미리 준 재산 없음", st=[-2, 0.15, "1억"], caps=["", "", "유언대로면 큰아이가 전부", "작은아이는 {1억 원}을 달라고 할 수 있다"])])),
    (73, None, "img", im("keys_coins", [.65, .55, 1.15, .7, .55, 1.6], "법", tr="push", ov=[big(["{2026년 3월 17일} 이후", "돌아가신 경우부터"], 0.2, y=360, size=116)])),
    (73, "지분이", "doc", dict(doc="a1115", hl=1.6, head="민법 제1115조 제1항 (2026. 3. 17. 시행)", bg="keys_coins", tag="법")),
    (74, None, "img", im("hourglass", [.5, .4, 1.5, .5, .55, 1.15], "법", tr="push", ov=[big(["안 날부터 {1년}"], 0.3, pos="l", y=330, size=140), big(["돌아가신 것과", "한쪽에 다 준 것을 안 날"], "돌아가신", pos="l", y=540, size=72)])),
    (75, None, "img", im("waiting_mother", [.35, .45, 1.05, .35, .42, 1.35], ov=[big(["부양을 {심하게} 저버린 자녀", "상속을 막고 싶다"], "부양을", pos="r", y=330, size=88, end="손으로")])),
    (75, "손으로", "img", im("waiting_mother", [.5, .5, 1.1, .5, .5, 1.25], None, dim=.55, ov=[opt(["{손으로 쓴} 유언장으로 될까?"], ["된다", "안 된다"], 0.0, o_at=0.3, wait=True)])),
    (76, None, "doc", dict(doc="a1004b", hl=0.9, head="민법 제1004조의2 제1항 (상속권 상실)", bg="press_seal", tag="법", tr="cut")),
    (76, "그리고", "img", im("gavel_low", [.5, .5, 1.5, .5, .5, 1.1], "법", ov=[big(["{공증 유언} + {법원 결정}"], 0.2, y=300, size=124)])),
    (77, None, "img", im("outside_door", [.5, .4, 1.6, .5, .5, 1.15], "법", tr="push", ov=[big(["유언이 없다면", "다른 상속인이 법원에"], 0.2, y=330, size=108)])),
    (77, "안", "img", im("calendar", [.5, .5, 1.05, .55, .45, 1.35], "법", ov=[big(["안 날부터 {6개월 안}"], 0.05, y=300, size=130)])),
    # 9장: 손글씨 · 공증
    (78, None, "split", dict(src_l="penwrite", src_r="press_seal", tag="설명", dark=.55, ov=[big("우리 집은 {어느 쪽?}", 0.1, size=130, y=420)])),
    (78, "손으로", "img", im("nightdesk", [.4, .5, 1.05, .35, .5, 1.35], "설명", ov=[big("손으로 쓰기", 0.0, y=220, size=110), dict(k="list", at=0.3, y=500, size=72, x=420, w=1080, items=[it("비용이 안 든다", "돈이"), it("오늘 밤에도 가능", "오늘"), it("한 칸만 비어도 무효", "칸", c="red", m="x")])])),
    (79, None, "img", im("notary2", [.5, .45, 1.05, .5, .45, 1.3], "설명", tr="push", dark=.7, ov=[big("공증받기", 0.0, y=180, size=110), dict(k="list", at=0.3, y=500, size=72, x=420, w=1080, items=[it("비용과 증인 2명 필요", "비용이", c="red", m="!"), it("공증인이 방식을 챙김", "공증인이"), it("나중에 검인이 필요 없음", "검인도")])])),
    (80, None, "img", im("consult", [.5, .5, 1.05, .5, .48, 1.25], "의견", tr="push", ov=[big("{공증}부터 알아볼 집", 0.3, y=770, size=116, end="한")])),
    (80, "한", "img", im("consult", [.3, .5, 1.5, .35, .5, 1.3], "의견", dark=.6, ov=[dict(k="list", at=0.0, y=460, items=[it("한 자녀에게 더 주고 싶다", 0.1), it("자녀 사이가 이미 안 좋다", "이미"), it("상속을 막고 싶은 사람이 있다", "상속을")])])),
    (81, None, "img", im("freshpaper", [.3, .6, 1.6, .4, .55, 1.3], "의견")),
    (81, "다섯", "img", im("couple", [.35, .5, 1.5, .5, .55, 1.25], "의견", ov=[big("다섯 칸이면 {훨씬 낫다}", "훨씬", y=770, size=110)])),
    (82, None, "img", im("witness", [.35, .5, 1.05, .35, .42, 1.45], ov=[big(["마지막 퀴즈"], 0.0, y=770, size=110, end="큰아들에게")])),
    (82, "큰며느리가", "img", im("witness", [.5, .5, 1.2, .5, .5, 1.05], None, dim=.5, ov=[opt(["큰아들에게 집을 준다는 공증 유언", "{큰며느리}가 증인?"], ["된다", "안 된다"], 0.0, o_at=0.3, wait=True)])),
    (83, None, "img", im("two_chairs", [.5, .5, 1.05, .5, .5, 1.25], "법", tr="cut", dark=.55, ov=[dict(k="list", at=0.0, y=480, title="증인이 될 수 없는 사람", items=[it("재산을 받는 사람", "재산을", c="red", m="x"), it("그 사람의 배우자", "배우자,", c="red", m="x"), it("그 사람의 부모 · 자녀", "부모와", c="red", m="x")])])),
    (83, "가족끼리", "img", im("family_table", [.5, .5, 1.25, .5, .5, 1.05])),
    # 10장: 정리
    (84, None, "paper", dict(rows=FULL, fill={4: "내용은", 2: "날짜는", 1: "주소는", 3: "이름.", 0: "도장."}, bg="nightdesk", tag="설명", focus=None, tr="fade")),
    (84, "하나만", "img", im("stamp_empty", [.5, .55, 1.05, .45, .5, 1.5], "재연", ov=[big(["하나만 비어도", "{123억}의 주인이 바뀌었다"], 0.1, y=380, size=120)])),
    (85, None, "img", im("mother", [.5, .5, 1.05, .5, .45, 1.3], "의견", tr="push", ov=[big(["둔 곳을 {한 사람}에게는"], "믿을", y=770, size=110)])),
    (85, "아무도", "img", im("drawer", [.55, .55, 1.6, .5, .5, 1.2], "의견", ov=[big("못 찾으면, [안 쓴 것과 같다]", 0.2, y=250, size=104)])),
    (86, None, "img", im("check2", [.5, .5, 1.0, .5, .5, 1.12], None, tr="push")),
    (87, None, "img", im("consult", [.7, .5, 1.5, .5, .5, 1.1], "의견", ov=[big(["쓰기 전에 {변호사 · 공증 사무소}"], "쓰기", y=770, size=100)])),
    (88, None, "paper", dict(rows=FULL, bg="family_table", tag="설명", focus=None, tr="push", ov=[])),
    (89, None, "img", im("pledge2", [.5, .5, 1.25, .5, .48, 1.05], "재연", ov=[dict(k="chap", no="다음 이야기", name="상속 포기 각서", at=0.2, hold=6.5)])),
    (89, "재판에서", "img", im("lone_winner", [.5, .5, 1.05, .5, .55, 1.35], "재연", tr="fade", ov=[big(["이긴 쪽은 {뜻밖의 사람}"], 0.3, y=250, size=116)])),
]

HUD = dict(at=[(19, "채웠습니다."), (34, "제일"), (41, 0.2), (42, "이름,"), (42, "내용")], show=[(5, 47), (84, 85)])
KEYS = ["123억 원의", "123억", "도장", "손도장", "무효", "유효", "주소", "날짜", "대법원", "2심", "며칠까지", "며칠", "봉투", "암사동에서", "서울에서", "체크리스트", "검인", "공증", "증인", "7일", "1년", "6개월", "절반", "1억 원", "2억 원", "4억 원", "8억 원", "새로 쓰세요", "인감증명서"]

