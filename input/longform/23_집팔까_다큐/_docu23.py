"""23번 다큐판 장면 목록(2027-01-02). 읽는 프로그램: scripts/make_docu.py
이 편만의 장치: 한 주 달력(cal) · 집 세기(homes) · 오른쪽 위 '새 집 생긴 날 / 잔금 날 / 순서'. 사실은 '판결문 내용/원문', 만든 그림은 '재연 그림', 숫자 예시는 '계산 예시(가정)'로 구분한다."""
import hashlib, os
R = "C:/Users/dbswp/ShortsAutoRender/longform/"
ART, OLD, DOC = R + "23_다큐_재료/art/", R + "23_집팔까기다릴까/_work/images/", R + "23_다큐_재료/docs/"
CHK = {"check1": "checklist notice early, own artwork made by 점검표/_scene.py, do not generate", "check2": "checklist notice, own artwork made by 점검표/_scene.py, do not generate"}


def IMG(n):
    p = OLD + "art_" + hashlib.md5(CHK[n].encode("utf-8")).hexdigest()[:12] + ".png" if n in CHK else ART + n + ".png"
    if not os.path.exists(p): raise SystemExit("그림이 없습니다: " + p)
    return p


C1, C0, C2, C3 = "대법원 2024두54560 · 2026. 3. 12. 선고", "1심 수원지법 2022구단12085", "대법원 2024두55426 · 2025. 2. 13. 선고", "대법원 2016두35083 · 2017. 9. 7. 선고"
NTS = "국세법령정보시스템"
DAYS = [["24", "금"], ["25", "토"], ["26", "일"], ["27", "월"], ["28", "화"], ["29", "수"], ["30", "목"], ["1", "10월 · 금"]]


def big(lines, at=0.0, **k): return dict(k="big", lines=lines if isinstance(lines, list) else [lines], at=at, **k)
def stp(text, at=0.0, **k): return dict(k="stamp", text=text, at=at, **k)
def chap(no, name, **k): return dict(k="chap", no=no, name=name, at=0.1, **k)
def case(text, at=0.3): return dict(k="case", text=text, at=at)
def opt(q, o, at=0.0, **k): return dict(k="opt", q=q, o=o, at=at, **k)
def vs(l, r, at=0.0, **k): return dict(k="vs", l=l, r=r, at=at, **k)
def it(s, at, **k): return dict(s=s, at=at, **k)
def pt(d, l, at, **k): return dict(d=d, l=l, at=at, **k)
def im(src, cam, tag="재연", **k): return dict(src=src, cam=cam, tag=tag, **k)
def mk(i, l, at, c="gold"): return dict(i=i, l=l, at=at, c=c)
def cal(marks, band=None, at=0.0): return dict(k="cal", days=DAYS, head="2021년 9월 ~ 10월", marks=marks, band=band, at=at)
def hm(l, d, at, **k): return dict(l=l, d=d, at=at, **k)
def homes(items, at=0.0, **k): return dict(k="homes", items=items, at=at, **k)
def doc(name, hl, head, bg, tag="원문", **k): return dict(doc=name, hl=hl, head=head, bg=bg, tag=tag, **k)


WIN, SOLD, SIGN = mk(0, "당첨", 0), mk(6, "집 넘김", 0, "green"), mk(7, "분양계약", 0)
SHOTS = [
    # 0장: 15초 안에 하루 차이와 반대 결과
    (0, None, "img", im("keys_over", [.5, .5, 1.05, .5, .5, 1.3], tr="cut", ov=[big(["{9월 30일}", "집을 넘겼다"], 0.0, size=150, y=400)])),
    (1, None, "img", im("seal_press", [.45, .5, 1.1, .5, .55, 1.4], tr="push", ov=[big(["{10월 1일}", "분양계약"], 0.1, size=150, y=400)])),
    (2, None, "img", im("calendar_blank", [.5, .5, 1.05, .5, .5, 1.2], "판결", tr="zoom", dim=.45, ov=[cal([mk(6, "집 넘김", 0.1, "green"), mk(7, "분양계약", 0.5)])])),
    (2, "그런데", "img", im("coins_stack", [.45, .5, 1.05, .5, .5, 1.3], "판결", tr="push", ov=[big(["세금 {1억 3,339만 원}"], "세금", y=330, size=140)])),
    (2, "소송이", "img", im("court_wide", [.5, .6, 1.05, .5, .42, 1.35], tr="push", ov=[case(C1, 0.2), big("{대법원}까지 갔다", "대법원까지", y=330, size=140)])),
    (3, None, "img", im("stairs_down", [.55, .5, 1.1, .5, .55, 1.35], tr="push", ov=[big("팔 때 {두 채}뿐이었는데", 0.3, y=310, size=116), stp("패소", "피하지", y=560, size=190)])),
    (4, None, "img", im("crossroad", [.5, .5, 1.05, .5, .55, 1.3], tr="fade", ov=[big(["지금 {팔까?}", "{기다릴까?}"], "집을", y=390, size=140)])),
    (4, "값보다", "split", dict(src_l="calendar_blank", src_r="third_house", tag=None, tr="push", dark=.55, ov=[big("값보다 먼저", 0.1, y=270, size=90), vs(["하나", ["날짜"], "gold"], ["둘", ["순서"], "gold"], l_at="날짜와", r_at="순서입니다.", size=170)])),
    (5, None, "img", im("check1", [.5, .5, 1.0, .5, .5, 1.05], None, tr="push")),
    # 1장: 일주일 사이에 생긴 일
    (6, None, "img", im("gunpo_dawn", [.4, .5, 1.05, .55, .5, 1.25], tr="fade", ov=[chap("사건 1", "일주일 사이에 생긴 일"), case(C1, 2.0)])),
    (6, "집주인이", "img", im("old_apt", [.4, .5, 1.1, .55, .5, 1.3], ov=[big(["{2019년 8월}", "첫 번째 집"], 0.1, y=380, size=120)])),
    (7, None, "img", im("second_apt", [.5, .6, 1.05, .5, .4, 1.3], tr="push", ov=[big(["{2021년 4월}", "두 번째 집"], 0.2, y=380, size=120)])),
    (7, "이제", "img", im("bridge_two", [.5, .5, 1.2, .5, .5, 1.05], "판결", dim=.3, ov=[homes([hm("먼저 산 집", "2019. 8", 0), hm("새 집", "2021. 4", 0.3)])])),
    (8, None, "img", im("moving_boxes", [.5, .5, 1.05, .55, .5, 1.3], "설명", tr="fade", ov=[big(["잠깐 {두 채}"], 0.3, y=330, size=140, end="정해진")])),
    (8, "정해진", "img", im("hourglass", [.5, .5, 1.05, .5, .55, 1.35], "설명", tr="push", ov=[big(["기간 안에", "먼저 산 집을 팔면", "{세금 없음}"], 0.1, pos="l", y=430, size=100)])),
    (8, "일시적", "img", im("truck", [.55, .5, 1.05, .6, .5, 1.25], "설명", ov=[big("{일시적 2주택}", 0.0, y=400, size=180)])),
    (9, None, "img", im("handshake", [.5, .5, 1.05, .5, .55, 1.25], tr="push", ov=[big("{5억 4,500만 원}", "5억", y=330, size=150)])),
    (9, "넘긴", "img", im("key_table", [.5, .5, 1.05, .55, .55, 1.4], ov=[big(["{2021년 9월 30일}", "집을 넘긴 날"], 0.2, y=380, size=124)])),
    (10, None, "img", im("empty_room", [.5, .5, 1.05, .55, .5, 1.2], tr="fade", ov=[big("문제가 {없어 보이죠?}", 0.3, y=380, size=130)])),
    (10, "그런데", "img", im("rain_window", [.5, .45, 1.35, .5, .45, 1.1], "판결", tr="zoom", dim=.45, ov=[cal([mk(6, "집 넘김", 0, "green"), mk(0, "?", "일이", "red")])])),
    (11, None, "img", im("phone_win", [.5, .5, 1.05, .5, .45, 1.25], tr="push", dark=.8, ov=[big(["{9월 24일}", "청약 당첨"], 0.1, pos="l", y=400, size=130)])),
    (11, "판교의", "img", im("pangyo", [.4, .5, 1.05, .6, .5, 1.25], ov=[])),
    (12, None, "doc", doc("facts", "10월", C1, "contract_room", tr="fade")),
    (13, None, "img", im("desk_dark", [.5, .5, 1.05, .5, .5, 1.15], "판결", tr="zoom", dim=.45, ov=[cal([mk(0, "당첨", 0.1), mk(6, "집 넘김", "집", "green"), mk(7, "분양계약", "계약.")])])),
    (14, None, "img", im("tax_office", [.5, .55, 1.05, .5, .6, 1.35], tr="push", ov=[big(["{세 채}로 계산한 세금"], "세", y=320, size=120)])),
    (14, "1억", "doc", doc("tax", 0.3, C1, "coins_stack")),
    (15, None, "img", im("registry", [.45, .5, 1.05, .6, .55, 1.3], tr="push", ov=[big(["낸 세금을", "{전부 돌려 달라}"], "세무서에", y=380, size=130)])),
    (16, None, "img", im("contract_room", [.5, .5, 1.05, .5, .55, 1.3], "판결", dim=.35, ov=[homes([hm("먼저 산 집", "", 0), hm("새 집", "", 0.15), hm("분양권", "10월 1일부터", "내", ghost=True, c="white")], title="집주인: 넘긴 날에는 {두 채}")])),
    # 2장: 내가 판사라면
    (17, None, "img", im("counter", [.5, .5, 1.05, .5, .55, 1.3], tr="fade", ov=[chap("내가 판사라면?", "당첨된 날 · 계약한 날"), stp("거절", "거절했습니다.", y=400, size=190, end="당첨된")])),
    (17, "당첨된", "doc", doc("refuse", 0.5, C1, "counter")),
    (18, None, "img", im("wall_shadow", [.5, .5, 1.1, .5, .5, 1.2], "판결", tr="zoom", dim=.45, ov=[cal([mk(6, "집 넘김", 0, "green"), mk(0, "당첨", "당첨된", "red")], dict(i=0, l="분양권 있음", at="세면,", c="red"))])),
    (18, "이미", "img", im("three_models", [.5, .5, 1.05, .6, .5, 1.25], "판결", dim=.4, ov=[homes([hm("먼저 산 집", "", 0), hm("새 집", "", 0.1), hm("분양권", "", 0.2, ghost=True, c="red")], title="세무서: 이미 [세 채]")])),
    (19, None, "img", im("coins_stack", [.55, .45, 1.5, .45, .5, 1.15], "설명", tr="push", ov=[big(["세 채부터", "[+30%p]"], "세", y=390, size=160)])),
    (20, None, "img", im("desk_dark", [.5, .5, 1.2, .5, .5, 1.1], "판결", tr="push", dim=.45, ov=[cal([mk(6, "집 넘김", 0, "green"), mk(7, "분양계약", 0.2)], dict(i=7, l="분양권", at="세면,", c="gold"))])),
    (20, "아직", "img", im("two_homes_night", [.5, .5, 1.05, .5, .5, 1.25], "판결", dim=.3, ov=[homes([hm("먼저 산 집", "", 0, c="green"), hm("새 집", "", 0.1, c="green")], title="집주인: 아직 <두 채>")])),
    (21, None, "img", im("scale_days", [.5, .5, 1.05, .5, .45, 1.25], "설명", tr="push", ov=[big("{하루}에 1억 3천만 원", 0.1, y=270, size=130)])),
    (22, None, "img", im("notice_drawer", [.5, .5, 1.05, .55, .5, 1.3], tr="fade", ov=[big(["세무서에 {유리한 문구}"], 0.3, y=300, size=116)])),
    (22, "국세청이", "img", im("rule_book", [.5, .55, 1.05, .5, .6, 1.35], "판결", ov=[big(['"아파트당첨권은', '{당첨일}"'], "아파트당첨권은", y=360, size=130), big("국세청 기본통칙(대법원 판결문에 나온 문구)", 0.3, y=640, size=50)])),
    (23, None, "img", im("judge_chair", [.5, .55, 1.05, .5, .45, 1.4], tr="push", ov=[big(["내가 {판사}라면?"], 0.1, size=170, y=430)])),
    (23, "당첨된", "img", im("gavel_sound", [.5, .5, 1.05, .5, .5, 1.2], None, dim=.5, ov=[opt(["분양권은 {언제부터} 내 것?"], ["당첨된 날", "계약한 날"], 0.0, o_at=0.1, wait=True)])),
    # 3장: 판사들이 고른 날
    (24, None, "img", im("court_corridor", [.5, .5, 1.05, .5, .55, 1.3], tr="fade", ov=[chap("판사들이 고른 날", "1심 · 2심 · 대법원"), case(C0, 1.5)])),
    (24, "날짜는", "img", im("court_door", [.55, .5, 1.5, .5, .5, 1.2], "판결", tr="push", ov=[case(C0, 0), big("1심의 답", 0.0, y=250, size=90), stp("당첨된 날", "당첨된", y=500, size=180)])),
    (25, None, "img", im("bench_papers", [.5, .5, 1.1, .5, .5, 1.3], "판결", tr="cut", ov=[case(C0, 0), big("그런데도 세금은", 0.0, y=250, size=100), stp("취소", "취소하라고", y=520, size=230, col="green")])),
    (25, "집주인이", "img", im("rain_window", [.5, .5, 1.05, .5, .5, 1.15], "판결", tr="zoom", dim=.45, ov=[cal([mk(0, "당첨", 0), mk(6, "집 넘김", 0.1, "green")]), big("세 채였던 기간은 {6일}", "겨우", y=790, size=84)])),
    (25, "새", "img", im("sleeping_bed", [.5, .5, 1.05, .55, .5, 1.25], "판결", ov=[vs(["투기", ["아님"], "red"], ["이사", ["맞음"], "green"], l_at="투기가", r_at="이사로", size=150)], dark=.7)),
    (26, None, "img", im("old_clock", [.5, .45, 1.05, .5, .4, 1.35], tr="push", ov=[big(["{7일}만 일찍 넘겼더라면"], "7일만", y=300, size=120)])),
    (26, "세금이", "doc", doc("first", 0.2, C0, "old_clock", site=NTS)),
    (27, None, "img", im("law_shelf", [.5, .5, 1.05, .5, .5, 1.4], tr="push", ov=[big("세무서, {다시 상급심으로}", 0.2, y=300, size=116)])),
    (27, "2심과", "img", im("court_wide", [.5, .5, 1.35, .5, .55, 1.1], ov=[big(["{날짜}부터", "다르게 봤다"], "날짜부터", y=380, size=130)])),
    (28, None, "img", im("judge_chair", [.5, .45, 1.7, .5, .48, 1.45], "판결", tr="cut", ov=[case(C1, 0), big("대법원이 고른 날은", 0.0, y=260, size=100), stp("계약한 날", "계약한", y=530, size=210, col="green")])),
    (29, None, "doc", doc("contract", 0.2, C1, "judge_chair", tr="fade")),
    (29, "소득세법은", "doc", doc("a88", "공급계약을", "소득세법 제88조 제10호", "rule_book", "법")),
    (29, "당첨이", "img", im("seal_press", [.5, .55, 1.5, .45, .5, 1.15], "설명", ov=[vs(["당첨", ["아님"], "red"], ["계약", ["맞음"], "green"], l_at=0.0, r_at="계약인", size=150)], dark=.55)),
    (30, None, "img", im("phone_win", [.75, .45, 1.9, .7, .5, 1.6], "설명", tr="push", dark=.55, ov=[big(["이유 ② 당첨만으로는", "{아직 내 것이 아니다}"], 0.3, pos="l", y=400, size=90)])),
    (30, "기간을", "doc", doc("status", 0.2, C1, "phone_win")),
    (31, None, "img", im("notice_drawer", [.55, .5, 1.4, .5, .5, 1.1], "설명", tr="push", ov=[big("이유 ③ 국세청 {통칙}은?", 0.1, y=300, size=116)])),
    (31, "대법원은", "doc", doc("rule", "국민을", C1, "notice_drawer")),
    (32, None, "img", im("four_years", [.3, .5, 1.1, .7, .5, 1.1], "설명", tr="fade", ov=[big(["결론까지 {4년 넘게}"], "4년이", y=330, size=140)])),
    (33, None, "img", im("note_pen", [.45, .5, 1.05, .4, .55, 1.3], "의견", tr="zoom", ov=[big("첫 번째 날짜", 0.3, y=260, size=90), big("{새 집이 생긴 날}", "새", y=430, size=160)])),
    (33, "분양회사와", "img", im("contract_room", [.5, .55, 1.4, .5, .5, 1.1], "의견", dark=.6, ov=[vs(["분양권", ["당첨된 날"], "red"], ["분양권", ["계약한 날"], "green"], l_at="당첨된", r_at="계약한", size=120, title="분양회사와 계약한 분양권")])),
    # 4장: 집을 판 날
    (34, None, "img", im("seal_press", [.5, .5, 1.05, .45, .5, 1.3], tr="fade", ov=[chap("그럼", "집을 판 날은 언제일까"), big("도장 찍은 날? ", "도장", y=330, size=140)])),
    (35, None, "img", im("bank_transfer", [.5, .5, 1.05, .5, .5, 1.25], "설명", tr="cut", ov=[stp("아닙니다", 0.05, y=400, size=190)])),
    (35, "잔금을", "doc", doc("a98", 0.1, "소득세법 제98조", "bank_transfer", "법")),
    (36, None, "img", im("apt_door", [.6, .55, 1.4, .5, .5, 1.1], "설명", tr="push", ov=[big(["등기를 먼저 넘겼다면", "{등기 접수한 날}"], "등기를", y=390, size=120)])),
    (37, None, "split", dict(src_l="contract_room", src_r="bank_transfer", tag="설명", tr="push", dark=.5, ov=[vs(["분양권", ["계약한 날"], "gold"], ["파는 집", ["잔금 받은 날"], "green"], l_at="분양권은", r_at="파는", size=118)])),
    (38, None, "img", im("hourglass", [.5, .55, 1.4, .5, .5, 1.1], "설명", tr="fade", ov=[big("이 날이 왜 중요할까?", 0.1, y=300, size=110, end="예를")])),
    (38, "예를", "img", im("two_people_doors", [.5, .5, 1.05, .5, .5, 1.2], "예시", ov=[big(["똑같이 {2억 원}을 남겼다"], "똑같이", y=280, size=120)])),
    (39, None, "img", im("two_people_doors", [.5, .5, 1.2, .5, .5, 1.3], "예시", tr="cut", dark=.55, ov=[vs(["앞사람", ["2년 꽉 채움"], "green"], ["뒷사람", ["1년 11개월"], "red"], l_at="2년을", r_at="1년", size=110, title="산 날부터 잔금까지")])),
    (40, None, "img", im("two_people_doors", [.5, .5, 1.3, .5, .5, 1.1], "예시", tr="cut", dark=.5, ov=[vs(["2년 꽉 채움", ["세금 없음"], "green"], ["1년 11개월", ["약 1억", "3천만 원"], "red"], l_at=0.1, r_at="뒷사람은", size=130), big("집 한 채 · 판 값 12억 원 이하 · 거주 요건 충족 · 지방소득세 포함 가정", 0.3, y=770, size=44)])),
    (41, None, "img", im("dominoes", [.35, .5, 1.1, .6, .5, 1.25], "설명", tr="push", ov=[big(["한 채라도", "2년을 못 채우면"], 0.2, y=370, size=120, end="1년은")])),
    (41, "1년은", "img", im("dominoes", [.6, .5, 1.4, .7, .45, 1.6], "설명", ov=[big(["1년 이상 2년 미만", "세율 [60%]"], 0.1, y=390, size=140)])),
    (42, None, "img", im("sleeping_bed", [.55, .55, 1.35, .5, .5, 1.1], "설명", tr="push", ov=[big(["살 때 조정대상지역이었다면"], 0.3, y=260, size=92), big(["갖고 2년 + {살고 2년}"], "2년을", y=430, size=140)])),
    (42, "그", "doc", doc("d154", 0.1, "소득세법 시행령 제154조 제1항", "sleeping_bed", "법")),
    (43, None, "img", im("hand_write", [.6, .45, 1.4, .5, .5, 1.1], "의견", tr="zoom", ov=[big("두 번째 날짜", 0.1, y=260, size=90), big("{잔금 받는 날}", "잔금", y=430, size=170)])),
    # 5장: 두 채뿐이었는데 진 부부
    (44, None, "img", im("harbor_city", [.5, .5, 1.05, .6, .5, 1.25], tr="fade", ov=[chap("사건 2", "두 채뿐이었는데 진 부부"), case(C2, 2.0)])),
    (45, None, "img", im("couple_back", [.5, .5, 1.25, .5, .5, 1.05], tr="push", dark=.7, ov=[homes([hm("첫 집", "2015. 12", "2015년"), hm("둘째 집", "2017. 4", "2017년")])])),
    (46, None, "img", im("third_house", [.55, .5, 1.05, .6, .5, 1.3], tr="push", ov=[big(["{2019년 4월}", "세 번째 집"], 0.2, y=290, size=100)])),
    (46, "집까지", "img", im("couple_back", [.5, .5, 1.05, .5, .5, 1.2], "판결", dim=.4, ov=[homes([hm("첫 집", "2015. 12", 0), hm("둘째 집", "2017. 4", 0), hm("셋째 집", "2019. 4", 0.1, c="red")], title="이제 [세 채]")])),
    (47, None, "img", im("removing_house", [.5, .5, 1.05, .5, .45, 1.3], tr="push", ov=[big(["{2021년 1월}", "첫 집 정리"], 0.2, y=290, size=100, end="다시")])),
    (47, "다시", "img", im("removing_house", [.5, .5, 1.3, .5, .5, 1.1], "판결", dim=.45, ov=[homes([hm("첫 집", "2021. 1 정리", 0, out=0.3), hm("둘째 집", "", 0), hm("셋째 집", "", 0)], title="다시 {두 채}")])),
    (48, None, "img", im("handshake", [.55, .55, 1.35, .5, .5, 1.1], ov=[big(["{2021년 11월}", "둘째 집을 팔다"], 0.2, y=380, size=120)])),
    (49, None, "img", im("couple_table", [.5, .5, 1.05, .5, .55, 1.25], tr="push", ov=[dict(k="list", at=0.1, y=430, size=84, items=[it("새 집 산 지 3년 안 됨", "3년이"), it("팔 때 집은 두 채뿐", "두")])])),
    (49, "그럼", "img", im("couple_table", [.5, .55, 1.25, .5, .5, 1.35], None, dim=.5, ov=[opt(["{일시적 2주택}일까?"], ["맞다 → 세금 없음", "아니다 → 세금"], 0.0, o_at=0.3, wait=True)])),
    (50, None, "img", im("stairs_down", [.5, .55, 1.4, .5, .5, 1.15], "판결", tr="cut", ov=[case(C2, 0), stp("패소", "패소였습니다.", y=490, size=230)])),
    (51, None, "img", im("moving_boxes", [.55, .5, 1.3, .5, .5, 1.05], "판결", tr="push", dim=.35, ov=[homes([hm("먼저 산 집", "", "한", c="green"), hm("새 집", "", "새", c="green")], title="이 규정은 <1채 → 2채>")])),
    (52, None, "doc", doc("two", "한", C2, "third_house")),
    (53, None, "img", im("dominoes", [.4, .5, 1.3, .6, .5, 1.1], "판결", tr="push", dark=.55, ov=[vs(["적용되는 순서", ["1 → 2"], "green"], ["부부의 순서", ["2 → 3 → 2"], "red"], l_at=0.2, r_at="어떤", size=150)])),
    (53, "순서로", "doc", doc("order", 0.1, C2, "couple_table")),
    (54, None, "img", im("note_home", [.4, .55, 1.3, .5, .5, 1.1], "의견", tr="zoom", ov=[big("세 번째", 0.1, y=260, size=90), big("{사고판 순서}", "집을", y=430, size=170)])),
    # 6장: 서류로만 이혼하면
    (55, None, "img", im("rings", [.5, .5, 1.05, .5, .5, 1.3], tr="fade", ov=[chap("사건 3", "서류로만 이혼하면 될까"), case(C3, 1.5)])),
    (56, None, "img", im("hallway_apart", [.5, .5, 1.05, .5, .55, 1.25], tr="push", ov=[big(["{2008년 1월}", "협의이혼 신고"], 0.2, y=380, size=124)])),
    (56, "약", "img", im("city_hall", [.5, .55, 1.05, .5, .5, 1.25], ov=[big(["약 {여덟 달} 뒤", "집을 서울시에 넘김"], 0.1, y=330, size=112)])),
    (57, None, "img", im("new_year", [.55, .5, 1.05, .6, .5, 1.3], tr="push", ov=[big(["{2009년 1월 2일}", "다시 혼인신고"], 0.2, y=380, size=124)])),
    (58, None, "img", im("eight_windows", [.5, .5, 1.05, .5, .5, 1.25], "판결", tr="push", dim=.3, ov=[homes([hm("", "", 0.1 + 0.16 * i, c="red") for i in range(8)], z=0.55, title="전 배우자 앞으로 [아파트 여덟 채]")])),
    (59, None, "img", im("one_table_two", [.5, .5, 1.05, .5, .55, 1.25], tr="push", ov=[big(["이혼한 {뒤에도}"], "이혼한", y=290, size=130)])),
    (59, "사실상", "doc", doc("eight", 0.1, C3, "one_table_two")),
    (60, None, "img", im("scale_night", [.45, .5, 1.3, .5, .5, 1.05], "판결", tr="cut", ov=[case(C3, 0), vs(["2심", ["부부로 본다"], "red"], ["대법원", ["따로 본다"], "green"], l_at=0.1, r_at="집주인의", size=130)], dark=.6)),
    (60, "그때", "doc", doc("spouse", "법률상", C3, "scale_night")),
    (61, None, "img", im("crossroad", [.5, .55, 1.4, .5, .5, 1.1], "설명", tr="push", ov=[big("이 방법, 쓰면 되겠네?", 0.1, y=310, size=116, end="잠깐만요."), stp("잠깐", "잠깐만요.", y=420, size=230)])),
    (61, "지금은", "img", im("law_change", [.5, .5, 1.05, .5, .55, 1.3], "설명", ov=[big("지금은 {법이 다르다}", 0.0, y=320, size=140)])),
    (62, None, "img", im("law_shelf", [.5, .5, 1.4, .5, .5, 1.1], "설명", tr="fade", ov=[dict(k="line", at=0.0, pts=[pt("2017년 9월", "대법원 판결", 0.1), pt("2018년 1월", "바뀐 법 시행", "2018년에", c="red")])])),
    (63, None, "doc", doc("a88f", "사실상", "소득세법 제88조 제6호 (지금 법)", "law_change", "법")),
    (64, None, "img", im("rings", [.5, .5, 1.5, .5, .5, 1.1], "의견", tr="push", ov=[big(["옛날 판결만 보고", "[따라 하면 안 된다]"], 0.1, y=390, size=124)])),
    # 7장: 지금 팔까 기다릴까
    (65, None, "img", im("four_roads", [.5, .5, 1.05, .5, .5, 1.3], "설명", tr="fade", ov=[chap("우리 집은?", "지금 팔까, 기다릴까")])),
    (66, None, "img", im("old_clock", [.45, .4, 1.5, .5, .5, 1.1], "의견", tr="push", ov=[big("① 기다릴 집", 0.1, y=250, size=100), big(["한 채 · 아직 {2년 전}"], "한", y=420, size=140, end="잔금")])),
    (66, "잔금", "img", im("note_home", [.55, .5, 1.4, .5, .5, 1.1], "의견", ov=[big(["잔금 날을", "{2년 뒤로}"], 0.1, y=390, size=150)])),
    (67, None, "img", im("hourglass", [.5, .5, 1.2, .5, .5, 1.4], "의견", tr="push", ov=[big("② 마감이 있는 집", 0.1, y=240, size=100), big(["잠깐 {두 채}"], "새", y=420, size=150, end="보통")])),
    (67, "보통", "doc", doc("d155", "3년", "소득세법 시행령 제155조 제1항", "hourglass", "법")),
    (68, None, "img", im("bridge_two", [.5, .5, 1.3, .5, .5, 1.05], "법", tr="push", dark=.6, ov=[vs(["보통", ["3년"], "green"], ["둘 다 조정대상지역", ["2년"], "red"], l_at=0.1, r_at="2년으로", size=170)])),
    (69, None, "img", im("three_models", [.45, .5, 1.3, .55, .5, 1.05], "의견", tr="push", ov=[big("③ 순서가 먼저인 집", 0.1, y=250, size=100), big(["세 채 이상 · 분양권"], "세", y=400, size=120, end="언제")])),
    (69, "언제", "img", im("removing_house", [.5, .45, 1.5, .5, .5, 1.15], "의견", ov=[big(["언제보다", "{무엇부터 팔지}"], 0.1, y=290, size=116)])),
    (70, None, "img", im("big_apt", [.5, .6, 1.05, .5, .45, 1.3], "의견", tr="push", ov=[big("④ 12억 원이 넘는 {한 채}", 0.1, y=270, size=110)])),
    (70, "이", "img", im("dusty_room", [.5, .5, 1.05, .5, .5, 1.25], "설명", ov=[big(["얼마나 {살았는지}"], 0.3, y=300, size=130, end="공제"), dict(k="line", at="공제", pts=[pt("2027년", "지금 계산법", "공제"), pt("2028년", "한 번 바뀜", "2028년과"), pt("2029년", "또 바뀜", "2029년에", c="red")])])),
    (71, None, "img", im("big_apt", [.5, .4, 1.5, .5, .5, 1.15], "예시", tr="push", ov=[big(["{10억} → {20억}"], "10억", y=330, size=170), big(["10년 보유 · 2년 거주"], "10년", y=540, size=100)])),
    (72, None, "img", im("coins_stack", [.45, .5, 1.4, .5, .5, 1.1], "예시", tr="push", dark=.55, ov=[vs(["2027년", ["약 6,400만 원"], "green"], ["2029년", ["약 1억", "1,800만 원"], "red"], l_at=0.1, r_at="2029년에는", size=116), big("집 한 채 · 비용 0원 · 지방소득세 포함 가정(2026. 12. 22. 공포된 법 기준)", 0.3, y=770, size=44)])),
    (73, None, "img", im("dusty_room", [.5, .5, 1.3, .5, .55, 1.1], "의견", tr="fade", ov=[big(["갖고만 있던 집은", "{기다릴수록 늘 수 있다}"], 0.3, y=390, size=116)])),
    # 8장: 정리
    (74, None, "img", im("note_pen", [.5, .5, 1.05, .45, .5, 1.25], "의견", tr="fade", ov=[chap("정리", "도장 찍기 전에 적을 것")])),
    (75, None, "img", im("hand_write", [.45, .5, 1.25, .45, .5, 1.35], "의견", tr="cut", dim=.35, ov=[dict(k="list", at=0.0, y=430, size=92, items=[it("새 집이 생긴 날", "새", m="1", c="gold"), it("잔금 받는 날", "잔금", m="2", c="gold"), it("집을 사고판 순서", "집을", m="3", c="gold")])])),
    (76, None, "img", im("couple_table", [.5, .5, 1.3, .5, .5, 1.05], "의견", tr="push", ov=[big(["+ {누구 집}까지 세는지"], "누구", y=270, size=124)])),
    (77, None, "img", im("wall_shadow", [.5, .5, 1.05, .5, .5, 1.15], "판결", tr="zoom", dim=.45, ov=[cal([mk(0, "당첨", 0.1), mk(6, "집 넘김", 0.3, "green"), mk(7, "분양계약", 0.5)])])),
    (77, "1억", "img", im("scale_days", [.5, .45, 1.35, .5, .5, 1.1], "판결", ov=[big("{1억 3천만 원}을 갈랐다", 0.1, y=270, size=124)])),
    (78, None, "img", im("check2_docu", [.5, .5, 1.0, .5, .5, 1.05], None, tr="push")),
    (78, "우리", "img", im("crossroad", [.5, .5, 1.1, .5, .5, 1.35], "설명", ov=[vs(["우리 집은", ["기다릴 집?"], "green"], ["우리 집은", ["서두를 집?"], "red"], l_at=0.1, r_at="서두를", size=120)], dark=.7)),
    (79, None, "img", im("consult_back", [.5, .5, 1.05, .5, .5, 1.25], "설명", tr="push", ov=[big(["계약 전에 {세무사 확인}"], "계약", y=250, size=116)])),
    (80, None, "img", im("four_roads", [.5, .5, 1.3, .5, .5, 1.05], "의견", tr="push", dim=.4, ov=[dict(k="list", at=0.0, y=440, size=78, title="우리 집은 몇 번?", items=[it("기다릴 집", 0.2, m="1"), it("마감이 있는 집", 0.4, m="2"), it("순서가 먼저인 집", 0.6, m="3"), it("12억 원 넘는 한 채", 0.8, m="4")])])),
    (81, None, "img", im("old_letter", [.5, .5, 1.05, .5, .5, 1.3], tr="fade", ov=[big("다음 영상", 0.0, y=230, size=80), big(["{상속 포기 각서}"], "상속", y=390, size=160)])),
    (81, "부모님이", "img", im("old_letter", [.5, .5, 1.4, .52, .5, 1.7], ov=[big(["도장까지 찍었는데", "{효력이 있을까?}"], "과연", y=380, size=130)])),
]
HUD = dict(names=["새 집 생긴 날", "잔금 날", "사고판 순서"], w=226, at=[(33, "생긴"), (43, "잔금"), (54, "순서입니다.")], show=[(33, 33), (43, 43), (54, 54), (74, 77)])
KEYS = ["9월 30일", "10월 1일", "9월 24일", "하루", "1억 3,339만", "1억 3천만 원", "대법원", "1심", "2심", "세 채", "두 채", "한 채", "당첨된 날", "계약한 날", "잔금", "분양권", "일시적 2주택", "2년", "3년", "순서", "6일", "7일", "4년", "패소", "이혼", "배우자", "무료 점검표", "12억 원", "6,400만 원", "1억 1,800만 원", "상속 포기 각서", "60퍼센트", "30퍼센트포인트", "여덟 채"]
