"""롱폼 20 — 1월 1일부터 달라지는 돈 2027 (v9 이야기형, 금 12/25 18:00). 12/11 노트북 작성.
고칠 땐 이 파일을 고치고 다시 실행 → meta.json 생성 + 재사용 그림을 렌더 폴더로 복사."""
import hashlib, glob, json, os, shutil, sys
sys.stdout.reconfigure(encoding='utf-8')
BASE = r'C:\shorts_auto\input\longform'
NAME = '20_1월1일달라지는돈'
OUT = os.path.join(BASE, NAME)
os.makedirs(OUT, exist_ok=True)
R_ROOT = os.path.join(os.environ.get('SHORTS_RENDER_DIR', os.path.join(os.path.expanduser('~'), 'ShortsAutoRender')), 'longform')
HAVE = {}
for f in glob.glob(os.path.join(R_ROOT, '*', '_work', 'images', 'art_*.png')):
    HAVE.setdefault(os.path.basename(f), f)


def _h(p):
    return 'art_' + hashlib.md5(p.encode('utf-8')).hexdigest()[:12] + '.png'


# 이 컴퓨터에 그림 파일이 있는 옛 롱폼 프롬프트만 재사용 후보로(무료 한도 절약)
_OLD = []
for _p in sorted(glob.glob(os.path.join(BASE, '*', 'meta.json'))):
    if NAME in _p:
        continue
    _m = json.load(open(_p, encoding='utf-8'))
    _OLD += [s['image_prompt'] for c in _m.get('chapters', []) for s in c['scenes'] if s.get('kind') == 'art' and _h(s['image_prompt']) in HAVE]
REUSED = []


def R(prefix):
    hits = [p for p in _OLD if p.startswith(prefix)]
    assert hits, prefix
    REUSED.append(hits[0])
    return hits[0]


def A(p, v, **k):
    return dict(kind='art', image_prompt=p, voice=v, **k)


def Q(h, t, c, v):
    return dict(kind='quote', heading=h, text=t, cite=c, voice=v)


def N(h, amt, unit, label, note, color, v):
    return dict(kind='number', heading=h, amount=amt, unit=unit, label=label, note=note, color=color, voice=v)


def C(h, cards, v):
    return dict(kind='cards', heading=h, cards=[dict(title=t, body=b, color=c) for t, b, c in cards], voice=v)


def CMP(h, l, r, v):
    return dict(kind='compare', heading=h, left=dict(title=l[0], lines=l[1], color=l[2]),
                right=dict(title=r[0], lines=r[1], color=r[2]), voice=v)


def CL(h, items, v):
    return dict(kind='checklist', heading=h, items=items, voice=v)


def TL(h, pts, v):
    out = []
    for p in pts:
        d = dict(date=p[0], label=p[1], color=p[2])
        if len(p) > 3 and p[3]:
            d['active'] = True
        out.append(d)
    return dict(kind='timeline', heading=h, points=out, voice=v)


def ch(title, tag, art_title, en, source, scenes):
    return dict(title=title, tag=tag, art_title=art_title, art_en=en, source=source, scenes=scenes)


SRC_STORY = '출처: 각 제도 근거 법령·정부 발표 · 인물과 금액은 이해를 돕는 가정'
SRC_NPS = '출처: 국민연금법 개정(2025.3 국회 통과) · 2027년 보험료율 10%(2033년 13%까지 해마다 0.5%p)'
SRC_HI = '출처: 보건복지부 건정심(2026.9.8) 2027 건강보험료율 동결 · 장기요양위원회(2026.10.30) 의결'
SRC_MW = '출처: 고용노동부 2027년 최저임금 고시(2026.8.5)'
SRC_COIN = '출처: 소득세법 개정안 국회 본회의 통과(2026.12.2) · 파이낸셜뉴스·메트로신문(12.3) 보도'
SRC_RENT = '출처: 조세특례제한법 개정(2026.12.2 본회의) · 아시아경제(12.1)·이투데이(12.3) 보도'
SRC_BP = '출처: 2027 예산 국회 통과(2026.12.2) · 기초연금법 개정안 복지위 통과(12.7, 본회의 전) · 이투데이·SBS 보도'
SRC_CHILD = '출처: 아동수당법 개정 국회 본회의 통과(2026.3.1) · 소득세법 부칙(자녀세액공제 연령)'
SRC_HOUSE = '출처: 소득세법·조세특례제한법 개정안 국회 본회의 통과(2026.12.2)'

NEW_STUDENT = 'a korean college student in his early twenties working at a convenience store counter at night, seen from the side, warm light, no readable signs, no logos, no text'
NEW_FLOWER = 'a korean woman in her late forties arranging flowers in her small flower shop in the morning, warm soft light, no readable signs, no text'
NEW_STUDIO = 'a young korean woman in her mid twenties sitting in a small studio apartment in seoul at night looking at her laptop, the screen facing away, warm lamp light, no text'

chapters = [
    ch('인트로', '1월 1일', '1월 1일, [한 가족]의 통장', 'One Family on New Year', SRC_STORY, [
        A(R('a snowy city street at night on new year'),
          '1월 1일이 되면 달력만 바뀌는 게 아니에요. 월급에서 빠지는 돈, 통장에 들어오는 돈이 한꺼번에 바뀌어요. 오늘은 한 가족 이야기로 그걸 하나씩 볼게요.'),
        A(R('a korean family of three generations sitting around a dining table at a holiday dinner'),
          '마흔아홉 한 차장네예요. 한 차장은 회사원, 아내 윤 사장은 동네 꽃집을 해요. 딸은 서울에서 혼자 월세 사는 2년 차 직장인, 아들은 편의점 알바를 하는 대학생이고요.'),
        A(R('an elderly korean couple living in a small rural house with a vegetable garden'),
          '그리고 시골에 사시는 부모님이 있어요. 아버지 일흔여덟, 어머니 일흔다섯. 두 분은 기초연금을 받으세요. 이 여섯 명에게 1월 1일 무슨 일이 생기는지 따라가 볼게요. 인물과 금액은 이해를 돕기 위한 가정이에요.'),
        Q('퀴즈', '한 차장 월급 [400만 원]\n1월부터 국민연금, 한 달에 얼마 더 뗄까요?', '3초 드릴게요',
          '먼저 퀴즈예요. 한 차장 월급이 400만 원이에요. 1월부터 국민연금으로 한 달에 얼마나 더 뗄까요? 3초 드릴게요.'),
        A(R('a korean man in his fifties in a white shirt sitting at a kitchen table at night looking at his salary statement'),
          '정답은 만 원이에요. 1년이면 12만 원이죠. 크지 않아 보이지만, 이게 앞으로 7년 동안 해마다 조금씩 더 올라요. 왜 그런지부터 볼게요.'),
        A(R('a golden coupon shaped ticket resting on a windowsill at sunrise with snow outside'),
          '그리고 하나 더 궁금한 게 있어요. 이 여섯 명 중 1월 1일에 가장 크게 웃는 사람은 누굴까요? 의외의 사람이에요. 끝까지 보시면 알 수 있어요.'),
    ]),
    ch('월급에서 더 빠지는 돈', '국민연금', '월급에서 [더] 빠지는 돈', 'The Pension Step-Up', SRC_NPS, [
        TL('국민연금 보험료율 (월급 대비)', [('2025년', '9%', 'navy'), ('2026년', '9.5%', 'orange'), ('2027년', '{10%}', 'red', True),
                                   ('2033년', '[13%]까지', 'red')],
           '작년 연금개혁으로 국민연금 보험료가 해마다 조금씩 올라요. 올해 한 번 올랐고, 1월에 또 올라요. 2033년까지 이 계단이 이어져요.'),
        CMP('월급 400만 원 한 차장 (본인 몫, 가정 계산)', ('2026년', ['월 19만 원'], 'navy'), ('2027년', ['월 {20만 원}', '+1만 원 · 1년 +12만 원'], 'red'),
            '회사원은 회사와 절반씩 내요. 쉽게 말해 월급 만 원마다 475원 떼던 게 500원이 되는 거예요.'),
        A(R('a korean man in his fifties at a kitchen table early in the morning writing on a small notepad'),
          '한 차장이 투덜댔어요. "또 올라?" 이유는 연금 기금이 바닥나는 때를 늦추기 위해서예요. 한꺼번에 올리면 부담이 크니, 계단처럼 한 칸씩 올리는 거죠. 회사도 똑같이 한 칸씩 더 내고요.'),
        A(NEW_FLOWER,
          '아내 윤 사장은 사정이 달라요. 꽃집 사장님이라 회사가 반을 내 주지 않거든요. 소득 만 원마다 950원 내던 걸 천 원 내요. 오르는 폭이 회사원의 두 배예요.'),
        A(R('a stack of coins split into two neat piles on a wooden table'),
          '꽃집처럼 혼자 내는 분들은 1월 고지서에서 바로 느껴요. 회사원은 명세서 한 줄이라 지나치기 쉽고요. 1월이나 2월 월급 명세서에서 국민연금 줄을 한번 비교해 보세요.'),
        A(R('a calm older korean man in a cardigan smiling slightly while putting away his phone'),
          '대신 받는 쪽도 바뀌었어요. 같은 개혁으로 올해부터 쌓는 가입 기간은 나중에 받을 연금을 계산하는 비율이 조금 올라갔어요. 더 내는 만큼 조금 더 받는 구조예요.'),
    ]),
    ch('건강보험은 그대로', '건강보험', '건강보험은 [그대로]', 'Health Insurance Frozen', SRC_HI, [
        A(R('a korean office worker in his early fifties at his desk in the evening checking an app on his phone with a relieved expression'),
          '그나마 반가운 소식도 있어요. 건강보험료율은 내년에도 올리지 않기로 했어요. 2년째 그대로예요.'),
        CMP('2027년 건강보험', ('건강보험료율', ['7.19% {동결}'], 'green'), ('장기요양보험료', ['조금 [오름]', '세대당 월평균 +1,100원 예상'], 'orange'),
            '다만 건강보험료에 붙어 나가는 장기요양보험료는 조금 올라요. 한 집에 한 달 천백 원쯤이에요. 커피 한 잔도 안 되는 돈이지만, 명세서에 숫자가 바뀌는 이유가 이거예요.'),
        A(R('a korean office worker on a subway platform in the early morning'),
          '하나 헷갈리면 안 되는 게 있어요. 요율이 그대로라는 거지, 금액이 그대로라는 건 아니에요. 월급이 오르면 건강보험료도 그만큼 같이 늘어요. 4월쯤 작년 월급으로 다시 정산하는 것도 그대로고요.'),
    ]),
    ch('아들의 시급', '최저임금', '아들의 [시급]', 'Minimum Wage', SRC_MW, [
        A(NEW_STUDENT,
          '이제 아들 한결이예요. 주말마다 편의점에서 알바를 해요. 1월 1일부터 최저임금이 올라요.'),
        N('2027년 최저임금', '10,700', '원', '시간당 (2026년보다 +380원, 3.7%)', '주 40시간 꽉 채우면 월 223만 6,300원', 'green',
          '시간당 만 칠백 원이에요. 쉽게 말해 만 원 받던 일이 만 370원쯤 되는 거예요. 주 40시간을 꽉 채우는 직장인 기준으로는 한 달 223만 원대예요.'),
        A(R('a busy family restaurant counter with staff serving customers efficiently'),
          '하나 더 있어요. 일주일에 15시간 넘게 일하면 하루치를 더 쳐 주는 주휴수당이 붙는데, 이것도 시급을 따라 같이 올라요. 사장님 입장에선 그만큼 인건비가 늘고요.'),
        A(R('a korean mother in her fifties handing a lunch box to her college student daughter'),
          '한결이 입장에선 한 달에 치킨 한 마리 값쯤 더 생기는 셈이에요. 그런데 한결이가 정작 신경 쓰는 건 따로 있었어요. 작년부터 조금씩 사 둔 코인이요.'),
    ]),
    ch('코인 세금의 반전', '코인', '코인 세금의 [반전]', 'The Crypto Tax Twist', SRC_COIN, [
        Q('퀴즈 2', '한결이가 내년에 코인으로 [300만 원]을 벌면\n세금은 얼마일까요?', '3초 드릴게요',
          '두 번째 퀴즈예요. 한결이가 내년에 코인으로 300만 원을 벌면 세금은 얼마일까요? 3초 드릴게요.'),
        A(R('a rocket made of stacked gold coins launching into the night sky'),
          '정답은 0원이에요. 원래 법대로라면 1월 1일부터 코인 세금이 시작될 예정이었어요. 그런데 12월 2일 국회에서 2029년으로 또 미뤘어요. 벌써 네 번째예요.'),
        C('코인 세금, 이렇게 바뀌었어요', [('시작', '2027년 → [2029년]', 'red'), ('기본공제', '1년 {250만 원}까지 세금 없음', 'green'),
                                   ('세율', '넘는 부분 22% (지방세 포함)', 'navy'), ('새로 생김', '손실은 3년 동안 이월 공제', 'green')],
          '2029년부터는 1년에 코인으로 번 돈이 250만 원을 넘으면, 넘는 부분에 세금이 붙어요. 만 원 벌면 2,200원꼴이에요. 대신 손해 본 해가 있으면 3년 동안 빼 주는 규칙이 새로 생겼고요.'),
        A(R('a korean office worker in his thirties looking at his phone on a city bus at night'),
          '한결이는 안도했어요. "그럼 2년은 세금 걱정 없네?" 맞아요. 다만 지금 산 코인을 2029년 이후에 팔면, 그때 번 돈엔 세금이 붙을 수 있어요. 미뤄진 거지, 없어진 건 아니에요.'),
        A(R('a middle aged korean woman showing her phone to her adult son in a cozy living room'),
          '엄마가 웃었대요. "그래도 2년 뒤엔 내는 거야. 지금부터 기록은 남겨 둬." 거래소는 내년부터 거래 자료를 국세청에 내야 하거든요.'),
    ]),
    ch('딸의 월세', '월세', '딸의 [월세]', 'The Rent Credit', SRC_RENT, [
        A(NEW_STUDIO,
          '딸 한별이는 서울 오피스텔에 월세로 살아요. 한 달 100만 원이요. 연봉은 4천만 원이고요. 월세는 연말정산에서 일부를 돌려받을 수 있어요.'),
        CMP('월세 세액공제 한도', ('지금 (올해 낸 월세까지)', ['1년 1,000만 원'], 'navy'), ('2027년 낸 월세부터', ['1년 {1,400만 원}'], 'green'),
            '그런데 그 한도가 1년 천만 원이었어요. 한별이는 1년에 1,200만 원을 내니까, 200만 원어치는 인정을 못 받았죠. 이 한도가 내년 1월에 낸 월세부터 1,400만 원으로 늘어요.'),
        N('한별이가 더 돌려받는 돈 (가정 계산)', '34', '만 원', '200만 원 × 17% (총급여 5,500만 원 이하)', '2028년 1월 연말정산에서', 'green',
          '한별이는 연봉이 5,500만 원 이하라 낸 월세의 17%를 돌려받아요. 만 원 내면 1,700원이요. 그래서 34만 원을 더 받아요.'),
        CL('월세 세액공제 받으려면', [dict(text='총급여 8천만 원 이하', mark='o'), dict(text='무주택', mark='o'),
                                dict(text='전용 85㎡ 이하 또는 기준시가 4억 원 이하', mark='o'), dict(text='주소 이전(전입신고)', mark='o')],
           '조건도 있어요. 연봉이 8천만 원 이하여야 하고, 집이 없어야 하고, 너무 크거나 비싼 집이 아니어야 해요. 한별이 오피스텔은 조건 안에 들어서 다행이었죠.'),
        A(R('a desk calendar showing december with one date circled in red'),
          '여기서 반전이 하나 있어요. 이 돈은 다음 달 연말정산이 아니라, 2028년 1월 연말정산에서 들어와요. 내년에 낸 월세부터 적용되거든요. 그리고 전입신고가 돼 있어야 하고요.'),
        A(R('a young korean woman in her thirties at a bank window receiving a printed account statement'),
          '한별이가 물었어요. "집주인한테 말해야 돼?" 아니에요. 집주인 동의 없이도 받을 수 있어요. 계약서와 월세 이체 기록만 잘 챙겨 두면, 회사 연말정산 때 내면 돼요.'),
    ]),
    ch('부모님의 4월', '기초연금', '부모님의 [4월]', 'The April Pension', SRC_BP, [
        A(R('an elderly korean couple looking at a pension statement envelope at their dining table'),
          '이제 시골 부모님이에요. 두 분은 기초연금을 받는데, 내년 4월부터 기초연금이 처음으로 세 가지 금액으로 나뉘어요. 소득이 적을수록 더 받는 방식이에요.'),
        C('기초연금 차등 지급 (2027년 4월부터, 1인 기준)', [('소득 하위 30%', '월 {38만 원}', 'green'),
                                                ('30~45%', '월 35만 9천 원', 'orange'),
                                                ('45~70%', '월 34만 9,700원 (지금과 같음)', 'navy')],
          '가장 어려운 쪽 분들이 한 달 3만 원쯤 더 받아요. 중간은 조금 오르고, 나머지는 지금과 같아요.'),
        A(R('a korean grandmother sitting by a window in a modest apartment holding a cup of tea'),
          '그런데 여기서 반전이에요. 부모님은 혼자보다 부부라서 더 많이 늘어요. 지금은 부부가 같이 받으면 둘 다 20%씩 깎는데, 소득 하위 45%까지는 이게 10%로 줄거든요.'),
        CMP('소득 하위 30% 부부 (합계)', ('지금', ['월 약 56만 원'], 'navy'), ('2027년 4월부터', ['월 {68만 4천 원}', '+12만 원 넘게'], 'green'),
            '그래서 혼자 받는 분이 만 원 늘 때, 이 부부는 4만 원 넘게 늘어요. 아버지가 전화로 그러셨대요. "같이 늙은 덕을 이제야 보네."'),
        A(R('an elderly korean woman smiling while talking on the phone in her bright living room'),
          '아버지는 국민연금도 조금 받으세요. 국민연금은 해마다 1월, 작년에 물가가 오른 만큼 같이 올라요. 장바구니 값이 오른 만큼 연금도 따라가는 거죠. 정확한 비율은 1월에 발표돼요.'),
        A(R('a korean grandmother in her seventies at a bank counter smiling slightly'),
          '혹시 부모님이 만 65세가 넘었는데 아직 기초연금을 안 받고 계시다면, 생일 달 한 달 전부터 주민센터나 국민연금공단, 복지로에서 신청할 수 있어요. 신청을 해야 받는 돈이에요.'),
        Q('주의', '예산은 [국회 통과] (12월 2일)\n법은 상임위 통과, 본회의 [남음] (12월 11일 기준)', '어느 구간인지 기준 금액은 발표 전',
          '단, 이 내용은 아직 확정 전이에요. 돈은 12월 2일 예산으로 통과됐고, 법은 12월 7일 상임위를 넘어 본회의만 남았어요. 우리 부모님이 어느 구간인지 기준 금액도 아직 발표 전이에요.'),
    ]),
    ch('아이 있는 집', '아이', '아이 있는 [집]', 'Families with Kids', SRC_CHILD, [
        A(R('a korean boy about nine years old with a school backpack walking out of an elementary school gate'),
          '한 차장 동생네엔 초등학생 조카가 있어요. 아동수당은 받는 나이가 해마다 한 살씩 늘고 있어요. 내년에는 열 살이 되기 전까지 받아요.'),
        TL('아동수당 받는 나이 (해마다 한 살씩)', [('2026년', '9세 미만', 'navy'), ('2027년', '{10세 미만}', 'green', True),
                                     ('2030년', '13세 미만까지', 'green')],
           '2030년엔 열세 살 전까지로 늘어요. 대신 연말정산의 자녀세액공제는 아동수당 끝나는 나이부터 시작하도록 같이 밀려요. 둘을 겹쳐 받지 않게 한 거예요.'),
        A(R('a korean grandfather walking with his grandson to a school gate in autumn'),
          '동생이 물었대요. "그럼 우리 애는 언제부터 연말정산 공제를 받아?" 아동수당이 끝나는 나이가 되면 그때부터 자녀세액공제가 이어받는 구조예요. 아이가 초등학생이라면 이 두 가지를 같이 챙겨 보세요.'),
    ]),
    ch('집 가진 분들', '집', '집 가진 [분들]', 'Homeowners', SRC_HOUSE, [
        A(R('a dense seoul cityscape at dusk under heavy clouds'),
          '집 가진 분들 소식도 있어요. 서울 같은 조정대상지역에서 두 채 이상인 분이 집을 팔 때 덧붙는 세금이, 내년 한 해 가장 많이 깎여요. 2년 이상 가진 집이어야 하고요.'),
        A(R('a desk calendar showing december with one date circled in red'),
          '그래서 판 날, 그러니까 잔금 날짜가 올해냐 내년이냐가 중요해요. 이건 지난 화요일 영상에서 자세히 다뤘으니, 집 정리 계획이 있다면 꼭 같이 보세요.'),
        A(R('a small traditional korean country house with a tiled roof on a hillside in autumn'),
          '반가운 연장도 있어요. 인구감소지역에 두 번째 집을 사도 한 채로 쳐 주는 세컨드홈 특례가 올해 끝날 예정이었는데, 2029년 말까지 늘었어요. 은퇴 뒤 시골 집을 생각하던 분들은 서두르지 않아도 돼요.'),
    ]),
    ch('한 가족의 1월 가계부', '가계부', '한 가족의 [가계부]', 'The Family Ledger', SRC_STORY, [
        CL('한 차장네, 1월 1일부터 달라지는 돈 (가정)', [dict(text='한 차장 국민연금', right='월 +1만 원', right_color='red'),
                                           dict(text='건강보험료율', right='동결', right_color='green'),
                                           dict(text='아들 알바 시급', right='+380원', right_color='green'),
                                           dict(text='아들 코인 세금', right='2029년까지 0원', right_color='green'),
                                           dict(text='딸 월세 공제', right='+34만 원 (2028.1)', right_color='green'),
                                           dict(text='부모님 기초연금', right='월 +12만 원 (4월~, 확정 전)', right_color='green')],
           '한 차장네 가계부를 정리해 보면 이래요. 나가는 돈은 국민연금 만 원이 늘고, 들어오는 돈은 아들 시급, 딸 월세 공제, 부모님 기초연금에서 늘어요.'),
        A(R('a family dinner table with grown up children visiting their parents'),
          '한 차장이 웃으며 말했대요. "내 월급에서 만 원 더 나가는데, 우리 집 전체로는 더 들어오네." 제도 하나하나는 작아도, 가족으로 묶으면 그림이 달라져요.'),
        A(R('an elderly korean couple having tea on a sunny balcony'),
          '처음에 드린 질문, 1월 1일에 가장 크게 웃는 사람은 누구였을까요? 바로 시골 부모님이에요. 두 분이 함께 받는 기초연금이 가족 중에서 가장 많이 늘거든요. 물론 법이 최종 통과된다면요.'),
    ]),
    ch('1월 전에 할 일', '할 일', '1월 전에 [할 일]', 'Before January', SRC_STORY, [
        CL('12월 31일 전에 챙길 것', [dict(text='월세 사는 자녀: 전입신고·계약서·이체 기록', right='월세 공제', right_color='green'),
                                dict(text='코인 하는 가족: 거래 기록 보관', right='2029 대비', right_color='navy'),
                                dict(text='부모님: 4월 기초연금 안내 확인', right='차등 지급', right_color='orange'),
                                dict(text='월급 명세서: 1월·2월 공제액 비교', right='국민연금', right_color='red')],
           '그래서 연말에 챙길 건 네 가지예요. 월세 사는 자녀는 전입신고와 이체 기록, 코인은 거래 기록, 부모님은 4월 안내문, 그리고 1월 명세서에서 국민연금 줄을 확인하는 거예요.'),
        A(R('a son helping his elderly mother with something on her smartphone on a sofa'),
          '특히 부모님 기초연금은 직접 확인하시기 어려운 경우가 많아요. 내년 봄에 자녀분이 한 번 같이 봐 드리면 좋아요.'),
        A(R('a korean man in his fifties putting a small envelope into a wooden drawer'),
          '그리고 한 차장 본인은 12월 31일이 또 하나의 마감이에요. 연금저축이나 IRP에 넣은 돈은 올해 안에 넣은 것만 올해 세금에서 빠지거든요. 이건 지난주 연말정산 영상에서 자세히 다뤘어요.'),
    ]),
    ch('흔한 착각 4가지', '착각', '흔한 [착각] 4가지', 'Four Common Myths', SRC_STORY, [
        CL('1월 1일 돈, 흔한 착각', [dict(text='국민연금은 올해만 오른다', mark='x'), dict(text='내년부터 코인 수익에 세금이 붙는다', mark='x'),
                               dict(text='월세 공제 늘어난 건 다음 달 연말정산부터', mark='x'), dict(text='기초연금 차등은 이미 확정됐다', mark='x')],
           '흔한 착각 네 가지예요. 국민연금은 2033년까지 계속 올라요. 코인 세금은 2029년으로 미뤄졌어요. 월세 공제 한도는 내년에 낸 월세부터예요. 그리고 기초연금 차등은 본회의가 남아 있어요.'),
        A(R('an older korean woman comparing two papers side by side at a kitchen table'),
          '특히 첫 번째가 중요해요. 국민연금은 내년 한 번으로 끝나는 게 아니라, 2033년까지 해마다 한 칸씩 올라요. 그러니 내년 명세서를 보고 놀라지 마시고, 앞으로 몇 년은 계속 조금씩 오른다고 생각해 두세요.'),
        A(R('an older korean man carefully reading a document with a magnifying glass'),
          '오늘 가족 이야기의 금액은 모두 이해를 돕기 위한 가정이에요. 우리 집에 딱 맞는 숫자는 명세서와 안내문으로 꼭 확인하세요.'),
    ]),
    ch('마무리', '마무리', '도장은 [천천히]', 'Facts First', SRC_STORY, [
        Q('여러분의 선택', '1월 1일, 우리 집에 가장 큰 변화는?\n1. 국민연금 인상\n2. 기초연금 차등\n3. 월세 공제 한도', '번호로 남겨 주세요',
          '여러분 집에는 어떤 변화가 가장 크세요? 1번 국민연금 인상, 2번 기초연금 차등, 3번 월세 공제 한도. 번호로 댓글 남겨 주세요.'),
        dict(kind='title', title='다음 영상\n{매주 화·금 저녁 6시}', sub='구독하고 놓치지 마세요 · 도장찍기전에',
             voice='도장찍기전에는 매주 화요일과 금요일 저녁 6시에 새 영상으로 찾아옵니다. 도장은 천천히, 팩트는 먼저.'),
    ]),
]

meta = {
    'format': 'long', 'rate': '+30%', 'voice_style': 'M1', 'field': 'money', 'card_theme': 'dark',
    'script_version': 'v9 이야기형 (12/11 사장님 주제 선택 "1월 1일부터 달라지는 돈", 3대 한 가족·퀴즈 2개·반전 3개)',
    'privacy': 'private',
    'fact_check': (
        '2026-12-11 확인. [국민연금] 2025 개정 국민연금법: 보험료율 2026 9.5%→2027 10%, 매년 0.5%p 올라 2033 13%, 직장 본인 절반, 지역 전액(make2t·finda·tilnote·여러 자료 일치), 소득대체율 2026년부터 43%(2025.3 개혁). 400만×4.75%=19만→×5%=20만, +1만/월·12만/년. 만 원당 475→500원, 지역 950→1,000원. '
        '[건강보험] 2027 건강보험료율 7.19% 동결(복지부 건정심 2026.9.8, korea.kr·etnews·ddaily), 장기요양 소득 대비 0.9448→0.9994%, 건보료 대비 13.90%, 세대당 월평균 19,029→20,129원(+1,100원, 장기요양위원회 10.30, korea.kr·서울신문). '
        '[최저임금] 2027 시간급 10,700원(+380원, 3.7%), 월 209시간 2,236,300원, 8.5 고시(고용노동부·taxnet·wikitree·kbthink). 만 원→10,370원. '
        '[코인] 가상자산 과세 2027.1.1→2029.1.1 유예 소득세법 개정 12.2 본회의 통과(파이낸셜·메트로·koreancenter), 기본공제 250만 유지, 기타소득 20%(지방세 포함 22%), 손실 3년 이월공제, 사업자 거래자료 내년부터 제출. 4번째 유예. 만 원당 2,200원. '
        '[월세] 한도 1,000→1,400만, 2027.1.1 이후 지급분(12.2 본회의, 아시아경제 12.1·이투데이 12.3·파이낸셜 11.30, 롱폼 18 fact_check), 공제율 17%(총급여 5,500만 이하)/15%(8,000만 이하), 국민주택규모 또는 기준시가 4억 이하, 무주택(롱폼 18). 가정: 월 100만×12=1,200만, 올해 1,000만 한도 → 내년 1,200만 전부, 차이 200만×17%=34만, 2028년 1월 연말정산. 오피스텔 기준시가 4억 이하 가정. '
        '[기초연금] 2027 예산 25조 7,539억 12.2 본회의 확정, 기초연금법 개정안 11.25 법안소위·12.7 복지위 여야 합의 가결, 법사위·본회의 남음(이투데이·SBS·fnnews, 12.11 검색 기준 본회의 미확인). 하위 30% 38만·30~45% 35.9만·45~70% 34.97만, 2027.4 시행, 하위 45% 부부감액 20→10%. 하위 30% 부부 349,700×2×0.8=559,520(약 56만)→380,000×2×0.9=684,000, +124,480; 단독 +30,300 → 4.1배 ‘만 원 늘 때 4만 원 넘게’. 구간 소득 기준액 미발표(롱폼 07). ※공개(12/25) 전 본회의 결과 다시 확인할 것. '
        '[아동수당] 아동수당법 개정 2026.3.1 본회의 통과: 2026 9세 미만, 2027 10세 미만 … 2030 13세 미만(뉴시스·서울경제·일간투데이). 자녀세액공제 대상 연령 같이 상향(2027 귀속 10세 이상, 롱폼 18). '
        '[집] 조정대상지역 다주택 중과 2027 양도 +5%p/+10%p(2년 이상 보유), 롱폼 19와 동일. '
        '[월세 동의] 임대인 동의 불필요, 계약서·이체 내역(국세청 안내 일반). [기초연금 신청] 생일 달 한 달 전부터 행정복지센터·국민연금공단·복지로(롱폼 07). [세컨드홈] 2029년 말 연장 12.2 본회의(이투데이 12.3, 롱폼 19). [주휴] 주 15시간 이상 주휴수당(근로기준법). [국민연금 물가] 매년 1월 전년 소비자물가 변동률만큼 연금액 조정. [연금저축] 해당 연도 납입분만 세액공제(롱폼 18). [제외] 고용보험 실업급여 요율 1.8→2.0%(9.1 고용보험위원회 방안, 고시 미확인) → 안 씀. 아동기본수당 개편(7월 예정, 법 미확정) → 안 씀. '
        '[가정] 한 차장 가족 6명·월급·월세·코인 금액은 모두 가정(인트로에서 밝힘).'),
    'thumbnail': {'style': 'v8', 'scene_prompt': R('a snowy city street at night on new year'),
                  'lines': ['"1월 1일부터"', '월급에서 {더} 빠진다?'], 'tag': '2027 달라지는 돈'},
    'thumbnail_b': {'style': 'v8', 'scene_prompt': R('an elderly korean couple looking at a pension statement envelope at their dining table'),
                    'lines': ['"부부라서 더 받는다?"', '기초연금 {4월}부터'], 'tag': '2027 달라지는 돈'},
    'upload': {
        'title': '2027년 달라지는 것, 1월 1일부터 월급에서 더 빠지는 돈·더 받는 돈 (국민연금 10%·최저임금·기초연금·월세공제·코인세금)',
        'hook': ('1월 1일부터 국민연금은 더 떼고, 최저임금·월세 공제·기초연금은 늘어납니다. 코인 세금은 또 미뤄졌고요.\n'
                 '3대 한 가족(회사원 아빠·꽃집 엄마·월세 사는 딸·알바하는 아들·기초연금 받는 부모님) 이야기로 우리 집에 생기는 변화를 정리했습니다(인물·금액은 가정).'),
        'covers': ['1월 1일, 한 가족의 통장 — 국민연금 얼마 더?',
                   '월급에서 더 빠지는 돈 — 국민연금 10%, 2033년 13%까지',
                   '건강보험은 그대로 — 7.19% 동결, 장기요양만 조금',
                   '아들의 시급 — 최저임금 10,700원',
                   '코인 세금의 반전 — 2029년으로 연기',
                   '딸의 월세 — 공제 한도 1,400만 원(2027년 낸 월세부터)',
                   '부모님의 4월 — 기초연금 세 가지 금액·부부감액 완화(확정 전)',
                   '아이 있는 집 — 아동수당 10세 미만',
                   '집 가진 분들 — 다주택 중과 완화',
                   '한 가족의 1월 가계부',
                   '1월 전에 할 일',
                   '흔한 착각 4가지'],
        'as_of': '2026년 12월 11일 기준 (기초연금 차등 지급은 국회 본회의 전 · 금액은 정부안)',
        'sources': ['국민연금법(2025 개정) · 고용노동부 2027 최저임금 고시 · 보건복지부 건정심·장기요양위원회 의결',
                    '소득세법·조세특례제한법 개정안 국회 본회의 통과(2026.12.2) · 아동수당법 개정(2026.3.1)',
                    '기초연금법 개정안 국회 보건복지위원회 통과(2026.12.7) · 2027 예산(12.2)'],
        'comment_question': '1월 1일, 우리 집에 가장 큰 변화는? 1. 국민연금 인상 2. 기초연금 차등 3. 월세 공제 한도 — 번호로 남겨 주세요.',
        'hashtags': ['#2027년달라지는것', '#국민연금', '#국민연금보험료', '#최저임금', '#기초연금', '#월세세액공제', '#가상자산과세',
                     '#건강보험료', '#아동수당', '#새해달라지는것', '#5060', '#재테크', '#도장찍기전에'],
        'tags': ['2027년 달라지는 것', '2027 달라지는 제도', '1월 1일부터 달라지는 것', '국민연금 보험료율 2027', '국민연금 10%',
                 '최저임금 2027', '2027 최저시급', '기초연금 2027', '기초연금 차등지급', '기초연금 부부감액', '월세 세액공제 한도',
                 '월세 공제 1400만원', '가상자산 과세 유예', '코인 세금 2029', '건강보험료율 2027', '장기요양보험료',
                 '아동수당 10세', '새해 달라지는 돈', '5060 재테크', '도장찍기전에'],
        'publish_slot': '18:00 KST'},
    'chapters': chapters,
}
json.dump(meta, open(os.path.join(OUT, 'meta.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump(sorted(set(REUSED)), open(os.path.join(OUT, '_reused_prompts.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

IMG = os.path.join(R_ROOT, NAME, '_work', 'images')
os.makedirs(IMG, exist_ok=True)
scenes = [s for c in chapters for s in c['scenes']]
arts = [s['image_prompt'] for s in scenes if s['kind'] == 'art']
need, copied = [], 0
for p in dict.fromkeys(arts + [meta['thumbnail']['scene_prompt'], meta['thumbnail_b']['scene_prompt']]):
    dst = os.path.join(IMG, _h(p))
    if os.path.exists(dst):
        continue
    if _h(p) in HAVE:
        shutil.copy2(HAVE[_h(p)], dst)
        copied += 1
    else:
        need.append(p[:70])
chars = sum(len(s['voice']) for s in scenes)
print(f'chapters {len(chapters)} scenes {len(scenes)} art {len(arts)} chars {chars} (~{chars/8.1/60:.1f}분 @8.1자/초)')
print(f'그림 복사 {copied}장 · 새로 만들 그림 {len(need)}장:', *need, sep='\n  ')
print('title len', len(meta['upload']['title']))
