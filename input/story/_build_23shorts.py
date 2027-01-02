"""롱폼 23 다큐판과 같이 공개할 이야기형 쇼츠 3편(2027-01-02 사장님 "시작해") → input/story/04~06/meta.json. 그림·판결문 화면은 데스크톱 재료 폴더에서 복사한다."""
import json, os, re, shutil, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D, "..", "..", "scripts")); from google_voice import hangul  # noqa: E402
ART, DOC = "C:/Users/dbswp/ShortsAutoRender/story/23_그림/", "C:/Users/dbswp/ShortsAutoRender/longform/23_다큐_재료/docs/"
DAYS = [["24", "금"], ["25", "토"], ["26", "일"], ["27", "월"], ["28", "화"], ["29", "수"], ["30", "목"], ["1", "금"]]
say = lambda w: hangul(re.sub(r"(?<!\d)10월", "시월", re.sub(r"(?<!\d)6월", "유월", w)))
C = [.5, .45, 1.02, .5, .5, 1.18]; Z = [.5, .5, 1.3, .5, .52, 1.55]


def im(src, title=None, cam=C, at=None, how="whip", **k): return {**({"at": at} if at else {}), "kind": "img", "src": src + ".jpg", "in": how, "cam": cam, **({"title": title} if title else {}), **k}
def doc(name, head, title, at=None): return {**({"at": at} if at else {}), "kind": "doc", "src": "doc_" + name + ".png", "in": "whip", "head": head, "marks": name, "title": title}
def cal(marks, band=None): return dict(days=DAYS, head="2021년 9월 ~ 10월", marks=marks, **({"band": band} if band else {}))
def mk(i, l, at, c="gold", row=0): return dict(i=i, l=l, at=at, c=c, row=row)
def hm(l, d, at, **k): return dict(l=l, d=d, at=at, **k)
def sc(voice, em, shots, **k): return dict(voice=voice, em=em, shots=shots, **k)
NEXT = ["전체 이야기는", "{아래 영상}에서 계속"]


EP = {
"04_하루차이": ("하루 차이로 1억 3천만 원이 걸린 집", "2024두54560", "tower", [
    sc("집을 넘긴 다음 날 분양계약을 맺었습니다.", ["다음", "날", "분양계약을"], [im("keys", ["9월 30일", "{집을 넘겼다}"], label="실제 대법원 판결"), im("sign", ["다음 날", "{분양계약}"], at="분양계약을")]),
    sc("그런데 세금 1억 3,339만 원이 걸린 소송이 대법원까지 갔어요.", ["1억", "3,339만", "대법원까지"], [im("tower", ["하루에 걸린 돈", "{1억 3,339만 원}"], Z, how="punch"), im("bench", ["{대법원}까지 갔다"], at="소송이")]),
    sc("9월 24일 청약 당첨. 9월 30일 집을 넘김. 10월 1일 분양계약.", ["당첨.", "넘김.", "분양계약."], [im("phone", ["일주일 사이", "{세 가지 일}"], dim=.55, cal=cal([mk(0, "당첨", "당첨."), mk(6, "집 넘김", "넘김.", "green"), mk(7, "분양계약", "분양계약.", row=1)]))]),
    sc("세무서는 당첨된 날부터 분양권이 있었으니 세 채라고 했습니다.", ["당첨된", "날부터", "세", "채라고"], [im("phone", ["세무서", "[당첨된 날]부터"], Z, dim=.55, cal=cal([mk(0, "당첨", 0, "red"), mk(6, "집 넘김", 0, "green")], dict(i=0, c="red", at="날부터"))), im("tower", ["세무서", "이미 [세 채]"], at="세", how="punch", dim=.5, homes=dict(items=[hm("먼저 산 집", "", 0), hm("새 집", "", 0.1), hm("분양권", "", 0.2, c="red", ghost=True)]))]),
    sc("집주인은 계약한 날부터라 두 채라고 했고요.", ["계약한", "날부터라", "두", "채라고"], [im("sign", ["집주인", "{계약한 날}부터"], Z, dim=.5, cal=cal([mk(6, "집 넘김", 0, "green"), mk(7, "분양계약", "계약한", row=1)], dict(i=7, at="계약한"))), im("keys", ["집주인", "아직 {두 채}"], at="두", how="punch", dim=.5, homes=dict(items=[hm("먼저 산 집", "", 0, c="green"), hm("새 집", "", 0.1, c="green")]))]),
    sc("여러분이 판사라면요?", ["판사라면요?"], [im("bench", ["내가 {판사}라면?"], Z, how="punch")], pause=.35, hush=True),
    sc("대법원은 계약한 날을 골랐습니다.", ["계약한", "날을"], [im("bench", None, [.5, .5, 1.5, .5, .55, 1.8], how="cut"), im("sign", ["대법원의 답"], at="계약한", how="cut", stamp=True, word="계약한 날", word_c="green", dim=.3)], pause=.8),
    sc("법에 분양권은 공급계약을 통하여 얻는 지위라고 적혀 있거든요.", ["공급계약을", "통하여"], [doc("a88", "소득세법 제88조 제10호", ["당첨이 아니라", "{계약}이라고 적혀 있다"])]),
    sc("그럼 내 집을 판 날도 계약한 날일까요?", ["판", "날도", "계약한"], [im("keys", ["그럼 내 집을", "{판 날}은?"], [.5, .5, 1.35, .5, .5, 1.1]), im("sign", ["판 날도", "{계약한 날}일까?"], Z, at="계약한")]),
    sc("그건 다릅니다. 영상에서 이어집니다.", ["다릅니다."], [im("tower", ["그건 {다르다}"], how="punch", next=NEXT)], tail=1.1)]),
"05_두채인데": ("두 채뿐이었는데 왜 세금을 냈을까", "2024두55426", "couple", [
    sc("팔 때 집은 두 채뿐이었습니다. 새 집을 산 지 3년도 안 됐고요.", ["두", "채뿐이었습니다.", "3년도"], [im("couple", ["팔 때", "{두 채}뿐"], label="실제 대법원 판결"), im("keys", ["새 집 산 지", "{3년 안} 됐다"], at="새")]),
    sc("그런데 이 부부는 대법원에서 졌습니다.", ["대법원에서", "졌습니다."], [im("rain", ["대법원에서", "[졌다]"])]),
    sc("2015년 첫 집, 2017년 두 번째 집, 2019년 세 번째 집.", ["첫", "두", "세"], [im("houses", ["집 {세 채}"], dim=.5, homes=dict(items=[hm("첫 집", "2015", "첫"), hm("둘째 집", "2017", "두"), hm("셋째 집", "2019", "세", c="red")]))]),
    sc("2021년에 첫 집을 정리하고, 같은 해 두 번째 집을 팔았어요.", ["정리하고,", "팔았어요."], [im("lift", ["2021년", "다시 {두 채}"], dim=.5, homes=dict(items=[hm("첫 집", "정리", 0, out="집을"), hm("둘째 집", "", 0), hm("셋째 집", "", 0)])), im("keys", ["같은 해", "{둘째 집을 팔다}"], Z, at="같은")]),
    sc("부부는 일시적 2주택이니 세금이 없어야 한다고 했죠.", ["일시적", "2주택이니", "없어야"], [im("couple", ["부부의 주장", "{일시적 2주택}"], Z, how="punch"), im("tower", ["그러니", "{세금 없음}"], at="세금이")], pause=.35, hush=True),
    sc("대법원은 아니라고 했습니다.", ["아니라고"], [im("bench", None, [.5, .5, 1.5, .5, .55, 1.8], how="cut"), im("rain", ["대법원의 답"], at="아니라고", how="cut", stamp=True, word="아니다", dim=.3)], pause=.8),
    sc("그 규정은 한 채에서 잠깐 두 채가 된 사람을 위한 것이라고요.", ["한", "채에서", "두", "채가"], [im("keys", ["이 규정은", "{한 채 → 두 채}"], dim=.55, homes=dict(items=[hm("먼저 산 집", "", "한", c="green"), hm("새 집", "", "두", c="green")]))]),
    sc("이 부부는 두 채에서 세 채를 거쳐 다시 두 채가 됐습니다.", ["세", "채를", "다시"], [doc("two", "대법원 2024두55426 판결문", ["이 부부는", "[대상이 아니다]"]), im("lift", ["이 부부는", "[2 → 3 → 2]"], [.5, .55, 1.3, .5, .5, 1.1], at="거쳐", how="punch")]),
    sc("몇 채인지보다, 어떤 순서로 됐는지를 본 거예요.", ["어떤", "순서로"], [im("houses", ["몇 채인지보다", "{어떤 순서}였는지"], [.5, .5, 1.05, .5, .55, 1.3])]),
    sc("우리 집 순서는 어떤가요?", ["순서는"], [im("couple", ["우리 집", "{순서는?}"], [.5, .5, 1.3, .5, .5, 1.05], next=NEXT)], tail=1.3)]),
"06_서류이혼": ("이혼하고 집 팔고, 다시 혼인신고", "2016두35083", "rings", [
    sc("이혼하고 여덟 달 뒤 집을 넘기고, 약 넉 달 뒤 다시 혼인신고를 했습니다.", ["이혼하고", "다시", "혼인신고를"], [im("rings", ["{이혼}하고", "집을 넘겼다"], label="실제 대법원 판결"), im("sunrise", ["약 넉 달 뒤", "{다시 혼인신고}"], at="약")]),
    sc("전 배우자 앞으로는 아파트가 여덟 채.", ["여덟", "채."], [im("windows", ["전 배우자 앞으로", "[아파트 여덟 채]"], dim=.45, homes=dict(y=720, items=[hm("", "", .1 + .14 * i, c="red") for i in range(8)]))]),
    sc("세무서는 사실상 부부였다며 세율 60퍼센트를 매겼어요.", ["사실상", "부부였다며", "60퍼센트를"], [im("table2", ["세무서", "[사실상 부부]였다"]), doc("eight", "대법원 2016두35083 판결문", ["그래서", "[세율 60%]"], at="세율")], pause=.35, hush=True),
    sc("그런데 대법원은 집주인의 손을 들어줬습니다.", ["집주인의", "손을"], [im("bench", None, [.5, .5, 1.5, .5, .55, 1.8], how="cut"), im("rings", ["대법원은"], at="집주인의", how="cut", stamp=True, word="집주인 편", word_c="green", dim=.3)], pause=.8),
    sc("그때 법으로는, 배우자는 법률상 배우자만 뜻했거든요.", ["법률상", "배우자만"], [doc("spouse", "대법원 2016두35083 판결문", ["그때 법은", "{법률상 배우자}만"])]),
    sc("그럼 지금도 될까요? 안 됩니다.", ["지금도", "안", "됩니다."], [im("table2", ["지금도 {될까?}"], Z, how="punch"), im("book", ["지금은"], at="안", how="cut", word="안 된다", dim=.3)]),
    sc("바로 다음 해 시행된 법에 한 줄이 들어갔어요.", ["다음", "해", "한", "줄이"], [im("book", ["다음 해 {2018년}", "법이 달라졌다"], [.5, .5, 1.3, .5, .5, 1.05])]),
    sc("서류로 이혼했어도, 생계를 같이 하는 등 사실상 이혼으로 보기 어려우면 배우자로 본다.", ["사실상", "어려우면", "배우자로"], [doc("a88f", "소득세법 제88조 제6호", ["서류로 이혼해도", "{사실상 부부}라면"]), im("sunrise", ["서류로 이혼해도", "{사실상 부부}라면"], Z, at="어려우면", how="punch", word="배우자", dim=.4)]),
    sc("옛날 판결만 보고 따라 하면 안 되는 이유입니다.", ["옛날", "안", "되는"], [im("rings", ["옛날 판결만 보고", "[따라 하면 안 된다]"], [.5, .5, 1.35, .5, .5, 1.1], next=NEXT)], tail=1.3)]),
}
if __name__ == "__main__":
    from PIL import Image
    sys.path.insert(0, os.path.join(D, "..", "longform", "23_집팔까_다큐")); import _build23d as B
    for (k, e), ok in zip(EP.items(), B.SHORTS): assert " ".join(x["voice"] for x in e[3]) == ok[3], k + ": 사장님이 본 대본과 다름"
    for k, (title, no, bg, scenes) in EP.items():
        d = os.path.join(D, k); os.makedirs(d, exist_ok=True); used = {s["src"] for x in scenes for s in x["shots"]} | {bg + ".jpg"}
        for f in used:
            if f.endswith(".jpg"): Image.open(ART + f[:-4] + ".png").convert("RGB").save(os.path.join(d, f), quality=92)
            else:
                g = Image.open(DOC + f[4:-4] + "/clip.png"); g.crop((0, 0, g.width, int(g.height * (6 / 7 if "eight" in f else 1)))).save(os.path.join(d, f))  # eight는 마지막 줄을 빼 자막과 안 겹치게
        for x in scenes:
            for s in x["shots"]:
                if s["kind"] == "doc": s["marks"] = json.load(open(DOC + s["marks"] + "/info.json", encoding="utf-8"))["mask"]
        words = [w for x in scenes for w in x["voice"].split()]; n = sum(len(x["voice"]) + 1 for x in scenes)
        m = dict(format="story", version=2, status="사장님 확인 전, 업로드 금지", title=title, rate="+12%", voice_style="google:Enceladus", say={w: say(w) for w in words if re.search(r"\d", w)}, doc_bg=bg + ".jpg", source=[f"https://www.law.go.kr/판례/({no})"], ai_images="jpg는 모두 AI 그림 → 올릴 때 AI 표시 켜기", related_longform="23_집팔까_다큐", scenes=scenes)
        json.dump(m, open(os.path.join(d, "meta.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1); print(k, n, "자")
