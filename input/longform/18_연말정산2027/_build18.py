"""롱폼 18 — 2027 연말정산(2026년 귀속) 달라지는 점 (v9 이야기형, 금 12/18 18:00). 12/9 노트북 작성.
고칠 땐 이 파일을 고치고 다시 실행 → meta.json 생성."""
import hashlib, glob, json, os, sys
sys.stdout.reconfigure(encoding='utf-8')
BASE = r'C:\shorts_auto\input\longform'
OUT = os.path.join(BASE, '18_연말정산2027')
os.makedirs(OUT, exist_ok=True)

# 롱폼 11~17에서 이미 만든 그림 프롬프트(앞부분으로 찾아 그대로 재사용 → 무료 한도 절약)
_OLD = []
for _n in ('11_올해안하면후회', '12_자녀증여세금폭탄', '13_금리인상대출이자', '14_종부세고지서확인', '17_재건축부담금'):
    _m = json.load(open(os.path.join(BASE, _n, 'meta.json'), encoding='utf-8'))
    _OLD += [s['image_prompt'] for c in _m['chapters'] for s in c['scenes'] if s['kind'] == 'art']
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


SRC_STORY = '출처: 소득세법·조세특례제한법 · 인물과 금액은 이해를 돕는 가정'
SRC_CHILD = '출처: 소득세법 제59조의2·부칙(2026 개정) · 연말정산 안내 자료 종합'
SRC_CARD = '출처: 조세특례제한법 제126조의2(2025.12 개정) · 연말정산 안내 자료 종합'
SRC_EDU = '출처: 소득세법 제59조의4(교육비 세액공제, 2026년 귀속부터) · 연말정산 안내 자료 종합'
SRC_MARRY = '출처: 조세특례제한법(결혼세액공제, 2024~2026 혼인신고) · 연말정산 안내 자료 종합'
SRC_RENT = '출처: 조세특례제한법 제95조의2·시행령(2026년 지급분부터) · 뉴시스(2026.1.16) 보도'
SRC_DEC = '출처: 조세특례제한법(연금계좌·고향사랑기부금) · 연말정산 안내 자료 종합'
SRC_2027 = '출처: 국회 본회의 의결 세법 개정안(2026.12.2) · 아시아경제·이투데이·파이낸셜뉴스 보도'

OFFICE_DUSK = 'a korean office worker in his fifties walking out of an office building lobby at dusk'

chapters = [
    ch('인트로', '세 사람', '같은 회사, [세 사람]', 'Three Colleagues', SRC_STORY, [
        A(R('a glass office tower in seoul at night'),
          '작년엔 받았던 자녀 공제 25만 원이, 올해는 0원이 됩니다. 아이가 한 살 더 먹었을 뿐인데요. 내년 1월 연말정산, 같은 회사 세 사람 이야기로 풀어 볼게요.'),
        A(R('a middle-aged korean man sitting alone at a desk at night with a calculator'),
          '첫 번째, 마흔셋 이 과장이에요. 아홉 살 아들과 일곱 살 딸을 키워요. 아내가 집에서 아이들을 돌봐서 공제는 이 과장이 다 받아요.'),
        A('a young korean couple in their early thirties saying goodbye on a busy train station platform, the husband holding a small suitcase, seen from the side, soft evening light, no signs, no text',
          '두 번째, 서른둘 박 대리예요. 올봄에 결혼했는데 아내는 대전에서 일해요. 둘 다 회사 근처 원룸에 월세로 살고, 주말에만 만나는 주말부부예요.'),
        A(R('a korean office worker in his fifties walking out of an office building lobby at dusk'),
          '세 번째, 쉰여섯 최 선배예요. 첫 직장에서 정년을 채우고 이 회사에 다시 들어왔어요. 대학생 딸이 하나 있어요.'),
        Q('퀴즈', '이 과장의 [아홉 살] 아들\n작년엔 자녀세액공제 25만 원\n올해는 얼마일까요?', '3초 드릴게요',
          '퀴즈 하나 드릴게요. 이 과장의 아들은 작년에 자녀세액공제 25만 원을 받았어요. 올해 아홉 살이 됐는데, 올해는 얼마일까요? 3초 드릴게요.'),
        A(R('a korean family of three having a simple dinner at a small apartment table'),
          '정답은 0원이에요. 왜 그런지, 그리고 그 25만 원을 어디서 되찾는지, 세 사람이 각자 놓치기 쉬운 돈까지 차례로 볼게요. 인물과 금액은 이해를 돕기 위한 가정이에요.'),
    ]),
    ch('1월의 성적표', '성적표', '1월의 [성적표]', 'The January Report Card', SRC_STORY, [
        A(R('an empty office desk at dawn on a cold january morning'),
          '연말정산은 1년 동안 월급에서 미리 뗀 세금을 다시 계산하는 거예요. 더 냈으면 돌려받고, 덜 냈으면 더 내요. 그래서 13월의 월급이라고도 하고, 세금 폭탄이라고도 하죠.'),
        C('2026년 귀속 연말정산, 이렇게 바뀌었어요', [('자녀세액공제', '[9세 이상]으로 · 2017년생은 제외', 'red'),
                                            ('카드 공제 한도', '자녀 1명당 {+50만 원}', 'green'),
                                            ('초등 1·2학년', '예체능 학원비 {15%} 공제', 'green'),
                                            ('주말부부', '월세 공제 {각자}', 'navy'),
                                            ('대학생 자녀', '알바 소득 있어도 {등록금 공제}', 'navy'),
                                            ('결혼세액공제', '올해 혼인신고가 [마지막]', 'orange')],
          '올해 일한 몫, 그러니까 내년 1월에 하는 연말정산부터 바뀌는 게 여섯 가지예요. 하나는 줄고, 다섯은 늘어요. 줄어드는 하나가 바로 이 과장 이야기예요.'),
        A(R('a korean woman in her fifties at a dining table with reading glasses pushed up on her head'),
          '대부분 회사는 1월 중순에 국세청 간소화 자료가 열리면 서류를 모아서 2월 월급에 정산해요. 그런데 결과를 바꿀 수 있는 날은 사실 올해 12월 31일까지예요. 카드도, 연금저축도, 기부도 올해 안에 낸 돈만 들어가거든요.'),
    ]),
    ch('이 과장의 반전', '반전', '아홉 살의 [반전]', 'The Twist at Nine', SRC_CHILD, [
        A('a korean boy about nine years old with a school backpack walking out of an elementary school gate in autumn, seen from behind, warm afternoon light, no signs, no text',
          '이 과장의 아들은 2017년생이에요. 작년엔 여덟 살이라 자녀세액공제 25만 원을 받았어요. 그때 기준이 여덟 살 이상이었거든요.'),
        TL('자녀세액공제 받는 나이 (해마다 한 살씩 올라가요)', [('2025년 귀속', '8세 이상', 'navy'), ('2026년', '9세 이상', 'red', True),
                                                ('2027년', '10세 이상', 'orange'), ('2030년~', '13세 이상', 'orange')],
           '그런데 올해부터 기준이 아홉 살 이상으로 올라갔어요. 아동수당 받는 나이가 늘어나면서, 두 혜택이 겹치지 않게 해마다 한 살씩 올려서 2030년엔 열세 살 이상이 돼요.'),
        Q('함정', '아홉 살이면 기준을 넘었는데…\n2017년생은 [따로 빠졌어요]', '개정 소득세법 부칙',
          '여기서 함정이 있어요. 아홉 살이면 기준을 넘었잖아요. 그런데 2017년생은 법 부칙에서 따로 빠졌어요. 아동수당을 계속 받는 나이라서, 당분간 자녀세액공제는 없어요.'),
        A(R('a korean man in his thirties at a desk at night calculating on a calculator with a worried look'),
          '이 과장은 계산기를 두드렸어요. "애가 한 살 먹었는데 공제가 사라져?" 다행히 1인당 150만 원 기본공제는 그대로예요. 사라지는 건 세금에서 바로 빼 주는 25만 원이에요.'),
        CMP('이 과장네 자녀세액공제 (가정)', ('작년 (2025년 귀속)', ['아들 2017년생 · 8세', '{25만 원}'], 'green'),
            ('올해 (2026년 귀속)', ['아들 9세 · 2017년생 제외', '[0원]'], 'red'),
            '정리하면 작년엔 25만 원, 올해는 0원이에요. 딸은 일곱 살이라 아직 대상이 아니고요.'),
        A(R('a korean couple in their fifties sitting at a kitchen table at night looking worried at a smartphone'),
          '이 과장네만의 일이 아니에요. 2017년생 아이를 둔 집은 모두 똑같아요. 1월에 환급이 작년보다 적게 나온다면, 이 25만 원 때문일 수 있어요.'),
    ]),
    ch('25만 원 되찾기', '되찾기', '25만 원 [되찾기]', 'Getting It Back', SRC_EDU, [
        A('a korean girl about seven years old in a white taekwondo uniform bowing in a bright gym class, seen from the side, warm light, no signs, no text',
          '그런데 이 과장이 놓치고 있던 게 있어요. 일곱 살 딸은 올해 초등학교에 들어가서 태권도와 피아노 학원에 다녀요.'),
        N('초등 1·2학년 예체능 학원비', 15, '%', '세액공제 (9세 미만 또는 초2 이하)', '초등학생 1명당 연 300만 원 한도 · 다른 교육비와 합산', 'green',
          '작년까지 학원비는 학교 들어가기 전 아이만 공제됐어요. 올해부터는 아홉 살 미만이거나 초등학교 2학년 이하면 태권도, 피아노 같은 예체능 학원비도 15% 공제돼요.'),
        A(R('a glass jar slowly filling with gold coins on a sunny windowsill'),
          '한 달 30만 원씩 1년이면 360만 원이에요. 한도 300만 원의 15%, 최대 45만 원이 돌아와요. 아들 몫 25만 원을 잃고 딸 몫으로 더 찾는 셈이죠.'),
        CMP('신용카드 등 소득공제 한도 (총급여 7천만 원 이하)', ('작년', ['자녀 수와 상관없이', '[300만 원]'], 'navy'),
            ('올해', ['자녀 1명 350만 원', '2명 이상 {400만 원}'], 'green'),
            '하나 더 있어요. 카드 공제 한도가 자녀 한 명당 50만 원씩 늘었어요. 이 과장처럼 아이가 둘이면 300만 원에서 400만 원이 돼요. 총급여 7천만 원이 넘으면 한 명당 25만 원씩 늘고요.'),
        A(R('a korean family living room at night with warm light and a smartphone lying face down'),
          '아이 키우는 집은 카드 쓸 일이 많잖아요. 한도에 걸려 못 받던 집이라면, 늘어난 100만 원은 세율 15% 구간 기준으로 세금 16만 원쯤이에요. 단, 이건 카드를 충분히 썼을 때 얘기예요.'),
    ]),
    ch('카드 25%의 문턱', '25%', '카드 [25%]의 문턱', 'The 25% Threshold', SRC_CARD, [
        N('연봉 5천만 원이면 카드 공제가 시작되는 선', 1250, '만 원', '총급여의 25%', '이만큼 쓴 뒤부터 공제 시작', 'orange',
          '카드 공제에는 문턱이 있어요. 총급여의 25%를 넘게 써야 그다음부터 공제돼요. 연봉 5천만 원이면 1,250만 원까지는 아무리 써도 공제가 없어요.'),
        C('문턱을 넘은 뒤 공제율', [('신용카드', '15%', 'navy'), ('체크카드·현금영수증', '{30%}', 'green'),
                             ('전통시장·대중교통', '{40%}', 'green')],
          '문턱을 넘은 뒤엔 결제 수단에 따라 공제율이 달라요. 신용카드는 15%, 체크카드와 현금영수증은 30%, 전통시장과 대중교통은 40%예요.'),
        A(R('close-up of a hand putting a plain bank card into a leather wallet'),
          '그래서 순서가 중요해요. 문턱까지는 혜택 많은 신용카드로, 문턱을 넘었다면 남은 2주는 체크카드로. 올해 이미 1,250만 원을 넘게 썼는지는 카드사 앱에서 1월부터 지금까지 쓴 돈을 보면 돼요.'),
    ]),
    ch('박 대리의 마지막 기회', '마지막', '결혼공제 [마지막] 해', 'The Last Year', SRC_MARRY, [
        A(R('a young korean couple at a district office counter submitting a marriage registration form'),
          '이제 박 대리 차례예요. 박 대리는 올해 5월에 구청에 가서 혼인신고를 했어요.'),
        N('결혼세액공제', 50, '만 원', '1명당 · 부부 합쳐 100만 원', '2024~2026년 혼인신고 · 평생 한 번', 'green',
          '2024년부터 2026년까지 혼인신고를 하면 한 사람에 50만 원씩 세금에서 바로 빼 줘요. 부부가 둘 다 일하면 100만 원이에요. 평생 한 번이고요.'),
        A(R('a young korean bride and groom holding hands outside a wedding hall'),
          '박 대리 부부는 둘 다 회사에 다니니까 100만 원을 다 받아요. 결혼식 날이 아니라 혼인신고 날짜가 기준이라, 1월 연말정산 때 그 날짜만 확인하면 돼요.'),
        A(R('a desk calendar showing december with one date circled in red'),
          '그런데 이 제도는 지금 법으로는 올해 혼인신고까지예요. 결혼식은 했는데 혼인신고를 미뤄 둔 부부라면, 12월 31일이 지나면 대상이 아니에요. 자녀 결혼을 앞둔 부모님들도 한 번 챙겨 보세요.'),
    ]),
    ch('주말부부의 월세', '월세', '주말부부의 [월세]', 'Rent for Two Homes', SRC_RENT, [
        A(R('a young korean couple unpacking moving boxes in a small rented apartment'),
          '박 대리네는 집이 두 채예요. 물론 둘 다 월세 원룸이죠. 박 대리는 서울에서 월 60만 원, 아내는 대전에서 월 50만 원을 내요.'),
        CMP('주말부부 월세 세액공제 (무주택 · 서로 다른 시·군·구)', ('작년까지', ['세대주 한 사람만', '[한 집]만 공제'], 'navy'),
            ('올해부터', ['부부가 {각자} 공제', '두 사람 합쳐 연 1,000만 원까지'], 'green'),
            '작년까지는 세대주 한 사람만 월세 공제를 받을 수 있었어요. 올해부터는 부부가 서로 다른 시·군·구에 살면 각자 받을 수 있어요. 두 사람 합쳐서 1년에 1,000만 원까지예요.'),
        N('부부 합산 월세 1,000만 원이면', 170, '만 원', '돌려받는 세금 (공제율 17% 가정)', '총급여 5,500만 원 이하 17% · 초과 15% · 8천만 원 이하만', 'green',
          '박 대리네는 1년 월세가 1,320만 원이라 한도 1,000만 원을 꽉 채워요. 둘 다 총급여 5,500만 원 이하라면 17%, 170만 원이에요. 집은 무주택이어야 하고, 국민주택 규모나 기준시가 4억 원 이하여야 해요.'),
    ]),
    ch('최 선배의 퀴즈', '퀴즈 2', '최 선배의 [퀴즈]', 'The Second Quiz', SRC_EDU, [
        A(R('a korean mother in her fifties handing a lunch box to her college student daughter'),
          '마지막은 최 선배예요. 대학생 딸은 방학마다 카페 아르바이트를 해서 올해 600만 원을 벌었어요.'),
        Q('퀴즈 2', '대학생 딸이 알바로 [600만 원]을 벌었어요\n딸 등록금, 아빠가 공제받을 수 있을까요?', '3초 드릴게요',
          '두 번째 퀴즈예요. 딸이 알바로 600만 원을 벌었어요. 딸 등록금, 최 선배가 공제받을 수 있을까요? 3초 드릴게요.'),
        A(R('a korean man in his fifties at a kitchen table early in the morning writing on a small notepad'),
          '정답은 올해부터 됩니다예요. 작년까지는 자녀가 근로소득으로 500만 원 넘게 벌면 등록금 공제도 못 받았어요. 올해부터 교육비 공제는 자녀 소득과 상관없이 돼요.'),
        N('대학생 자녀 교육비 세액공제', 900, '만 원', '1명당 연 한도 · 공제율 15%', '등록금 800만 원이면 120만 원 (가정)', 'green',
          '대학생은 한 명당 1년에 900만 원까지, 15%예요. 등록금이 800만 원이면 120만 원이죠. 다만 150만 원 기본공제는 여전히 소득 기준이 있어서, 딸 몫 기본공제는 안 돼요. 대학원 등록금도 대상이 아니고요.'),
    ]),
    ch('12월 31일 전에', '12월', '12월 31일 [전에]', 'Before December 31', SRC_DEC, [
        A(R('a large old wall clock in a dark living room with its hands almost at midnight'),
          '최 선배가 진짜 아쉬워한 건 따로 있어요. 노후 준비를 하겠다면서 연금저축을 아직 한 푼도 안 넣었거든요.'),
        N('연금저축 + IRP 세액공제 한도', 900, '만 원', '연금저축은 이 중 600만 원까지', '총급여 5,500만 원 이하면 16.5% → 최대 148만 5천 원', 'green',
          '연금저축과 IRP를 합쳐 1년에 900만 원까지 세액공제가 돼요. 총급여 5,500만 원 이하면 16.5%, 최대 148만 5천 원이에요. 올해 입금분만 들어가니까, 마지막 날 은행 마감 시간에 쫓기지 말고 며칠 여유를 두세요.'),
        A(R('a man dropping coins one by one into a tall glass jar on a dark table'),
          '최 선배는 이번 주에 연금저축에 600만 원, IRP에 300만 원을 넣기로 했어요. 그러면 내년 2월에 148만 5천 원이 돌아와요. 다만 이 돈은 쉰다섯 이후 연금으로 받는 돈이라, 중간에 깨면 공제받은 세금을 다시 내야 해요.'),
        A(R('a small traditional korean country house with a tiled roof on a hillside in autumn'),
          '하나 더, 최 선배는 고향에 기부를 하기로 했어요. 고향사랑기부금은 10만 원까지는 전액이 돌아오고, 올해부터 10만 원에서 20만 원 사이 구간은 공제율이 44%로 올랐어요.'),
        CMP('고향사랑기부 20만 원 하면 (지방소득세 포함)', ('세금에서 빼 줘요', ['10만 원 전액 + 10만 원의 44%', '{14만 4천 원}'], 'green'),
            ('답례품', ['기부액의 30%', '{6만 원}어치'], 'orange'),
            '20만 원을 기부하면 세금에서 14만 4천 원을 빼 주고, 6만 원어치 지역 특산품 답례품도 받아요.'),
    ]),
    ch('2027년부터 바뀌는 것', '내년', '내년부터 [또] 바뀐다', 'What Changes in 2027', SRC_2027, [
        A(R('a korean city hall building and a national government building'),
          '12월 2일 국회를 통과한 세법으로, 내년에 쓰는 돈부터 또 바뀌는 게 있어요. 2028년 초 연말정산에 들어가는 내용이에요.'),
        CMP('월세 세액공제 한도', ('지금 (2026년 지급분까지)', ['연 1,000만 원'], 'navy'),
            ('2027년 지급분부터', ['연 {1,400만 원}', '청년(15~34세)은 2029년까지 17%'], 'green'),
            '월세 공제 한도가 1,000만 원에서 1,400만 원으로 늘어요. 정부안은 1,200만 원이었는데 국회에서 더 올렸어요. 2027년 1월부터 내는 월세부터예요.'),
        A(R('a korean grandfather walking with his grandson to a school gate in autumn'),
          '자녀세액공제 나이는 내년에 열 살 이상으로 한 살 더 올라가요. 아이가 아직 어린 집이라면 이 공제는 몇 년 뒤의 일이 되는 거죠.'),
    ]),
    ch('세 사람의 결정', '결정', '세 사람의 [결정]', 'Three Decisions', SRC_STORY, [
        A(R('a korean office worker in his early fifties at his desk in the evening checking an app on his phone with a relieved expression'),
          '세 사람은 어떻게 했을까요? 이 과장은 딸 학원 영수증부터 챙겼어요. 카드사 앱을 보니 이미 문턱을 넘어서, 남은 2주는 체크카드로 바꿨고요.'),
        A(R('a young korean couple sitting on the floor of an empty apartment at night'),
          '박 대리는 아내 몫 월세 계약서와 이체 내역을 따로 챙겼어요. 월세 공제는 계약서 주소에 주민등록이 돼 있어야 하거든요.'),
        A(R('a korean man in his fifties putting a small envelope into a wooden drawer'),
          '최 선배는 연금저축 계좌를 열고 이번 주 안에 넣기로 했어요. 딸 등록금 납입 증명서도 학교 홈페이지에서 받아 두고요.'),
        CL('12월 31일 전에 확인할 4가지', [dict(text='카드 사용액이 총급여 25%를 넘었나', right='체크카드', right_color='green'),
                                    dict(text='연금저축·IRP 올해 입금액', right='900만', right_color='green'),
                                    dict(text='올해 혼인신고 했나 (마지막 해)', right='50만', right_color='orange'),
                                    dict(text='학원비·월세·등록금 영수증', right='서류', right_color='navy')],
           '정리하면 올해 안에 볼 건 네 가지예요. 카드 25% 문턱, 연금저축 입금, 혼인신고 날짜, 그리고 학원비, 월세, 등록금 서류예요.'),
    ]),
    ch('흔한 착각 4가지', '착각', '흔한 [착각] 4가지', 'Four Common Myths', SRC_STORY, [
        CL('연말정산, 흔한 착각', [dict(text='아홉 살이면 자녀공제를 받는다', mark='x'), dict(text='카드는 쓴 만큼 다 공제된다', mark='x'),
                             dict(text='결혼공제는 내년 혼인신고도 된다', mark='x'), dict(text='자녀가 알바하면 등록금 공제 끝', mark='x')],
           '흔한 착각 네 가지예요. 2017년생은 아홉 살이어도 자녀공제가 없어요. 카드는 총급여 25%를 넘은 뒤부터예요. 결혼공제는 지금 법으로는 올해 혼인신고까지예요. 그리고 자녀가 알바를 해도 올해부터 등록금은 공제돼요.'),
        A(R('a korean couple in their sixties sitting together at a dining table looking at a paper'),
          '하나 더요. 여기 나온 금액은 모두 이해를 돕기 위한 가정이에요. 실제 환급액은 소득과 가족 상황에 따라 달라지니, 1월 간소화 자료가 열리면 꼭 직접 확인해 보세요.'),
    ]),
    ch('마무리', '마무리', '도장은 [천천히]', 'Facts First', SRC_STORY, [
        Q('여러분의 선택', '세 사람 중 누구와 가장 비슷하세요?\n1. 이 과장 (아이 둘)\n2. 박 대리 (신혼·월세)\n3. 최 선배 (대학생 자녀·노후)', '번호로 남겨 주세요',
          '여러분은 세 사람 중 누구와 가장 비슷하세요? 1번 이 과장, 2번 박 대리, 3번 최 선배. 번호로 댓글 남겨 주시면, 1월 연말정산 때 그 사람 이야기로 한 번 더 정리해 드릴게요.'),
        dict(kind='title', title='다음 영상\n{매주 화·금 저녁 6시}', sub='구독하고 놓치지 마세요 · 도장찍기전에',
             voice='도장찍기전에는 매주 화요일과 금요일 저녁 6시에 새 영상으로 찾아옵니다. 도장은 천천히, 팩트는 먼저.'),
    ]),
]

meta = {
    'format': 'long', 'rate': '+30%', 'voice_style': 'M1', 'field': 'money', 'card_theme': 'dark',
    'script_version': 'v9 이야기형 (12/9 사장님 "다음주 롱폼 지금 만들어", 검색 수요 달력 1번 연말정산 · 세 사람 이야기·퀴즈 2개·반전 2개)',
    'privacy': 'private',
    'fact_check': (
        '2026-12-09 확인. 대부분 블로그·계산기 사이트(법조문 인용)와 언론 보도 교차 확인, 두 곳 이상 일치하는 것만 씀. '
        '[자녀세액공제] 2026년 귀속 9세 이상(2025년 귀속 8세 이상), 2017년생은 개정 소득세법 부칙(법률 제21548호 제2조)으로 제외, 아동수당과 중복 방지, '
        '2027 10세·2028 11세·2029 12세·2030 13세(jptcalc·make2t·kbthink 계열 일치). 2017년생 복귀 시점은 자료마다 2029년까지 제외/2030년 귀속부터로 표현 → 대본은 \'당분간\'. '
        '기본공제 150만 원은 유지(make2t). 금액 1명 25만·2명 55만·3명 95만(여러 곳 일치). '
        '[카드] 조특법 126조의2 개정: 총급여 7천만 이하 기본한도 300→자녀 1명 350·2명 이상 400, 초과 250→275·300(jptcalc 조문 인용, taxcut·futurechosun·tossbank·아주경제 수치 일치). '
        '문턱 총급여 25%, 신용 15%·체크/현금영수증 30%·전통시장/대중교통 40%. 100만 원 × 15%세율 × 1.1 = 16.5만 → \'16만 원쯤\'(가정). '
        '[학원비] 과세기간 종료일 9세 미만 또는 초2 이하 예능학원·체육시설 15%, 초등 1인 300만 한도 내 합산(jptcalc 소득세법 59조의4 인용, taxcut·futurechosun·make2t 일치). 2019년생 = 2026년 초1(가정). 300만×15% = 45만. '
        '[대학생 교육비] 자녀 소득요건 폐지, 대학생 900만·15%, 대학원 제외, 기본공제 소득요건은 유지(make2t·futurechosun). 근로소득만 있으면 총급여 500만 원 이하가 기본공제 소득 기준(jptcalc) → 600만 원 알바 예시. 800만×15%=120만. '
        '[결혼] 2024.1.1~2026.12.31 혼인신고, 1인 50만(부부 100만), 생애 1회, 2026년이 마지막(taxcut·futurechosun·tossbank). \'지금 법으로는\' 표현. '
        '[주말부부 월세] 2026년부터 세대주와 다른 시·군·구 사는 무주택 배우자도 공제, 부부 합산 1,000만 한도, 총급여 8천만 이하, 국민주택규모 또는 기준시가 4억 이하, 공제율 17%(5,500만 이하)/15%(뉴시스 2026.1.16 시행령 기사·jptcalc·taxcut·futurechosun). 60+50만×12 = 1,320만 → 1,000만×17% = 170만(가정, 둘 다 5,500만 이하). '
        '[연금] 연금저축 600·IRP 합산 900, 16.5%/13.2%, 최대 148만 5천 원(아주경제 2026.11.19·taxcut). '
        '[고향사랑] 10만 원 이하 전액(100/110), 10만 초과~20만 이하 국세 40%(지방세 포함 44%), 20만 기부 시 14만 4천 원, 답례품 30% 6만 원(taxcut·futurechosun·tilnote). 일부 자료는 \'기부분부터\', 일부는 \'2026년 귀속\' → 대본 \'올해부터\'. '
        '[간소화] 1월 중순(taxcut 1.15 예정, tossbank 1월 중순) → \'1월 중순\'. 미리보기 12/18 종료라 영상 공개일(12/18 저녁)엔 언급 안 함. '
        '[2027] 월세 한도 1,000→1,400만(정부안 1,200만, 국회 수정), 2027.1.1 이후 지급분, 청년 15~34세 2029년 말까지 17%(아시아경제 12/1·이투데이 12/3·파이낸셜 11/30, 12/2 본회의 통과). 자녀공제 2027년 귀속 10세 이상(부칙 단계 상향). '
        '[안 씀] 6세 이하 보육수당 월 20만 비과세(출처 1곳 나이 조건만), 우리아이자립펀드·주택담보 이자 실거주 요건(아시아경제 1곳), 수영장·헬스장 30%(2025년 귀속 변화), 고향사랑 비수도권 55%(정부안 단계).'),
    'thumbnail': {'style': 'v8', 'scene_prompt': R('a korean family of three having a simple dinner at a small apartment table'),
                  'lines': ['"아홉 살 아들"', '자녀공제 {0원}?'], 'tag': '2027 연말정산'},
    'thumbnail_b': {'style': 'v8', 'scene_prompt': R('a glass office tower in seoul at night'),
                    'lines': ['"같은 연봉인데"', '환급이 {갈린다}'], 'tag': '1월 연말정산'},
    'upload': {
        'title': '2027 연말정산 달라지는 점, 작년엔 받던 자녀공제 25만 원이 0원? (2017년생·카드 한도·결혼공제 마지막·주말부부 월세)',
        'hook': ('아이가 한 살 더 먹었을 뿐인데, 작년엔 받던 자녀세액공제 25만 원이 올해는 0원이 됩니다.\n'
                 '같은 회사 세 사람(아이 둘 이 과장·신혼 주말부부 박 대리·대학생 딸 둔 최 선배) 이야기로, 내년 1월 연말정산에서 바뀌는 여섯 가지와 12월 31일 전에 할 일을 정리했습니다(인물·금액은 가정).'),
        'covers': ['같은 회사 세 사람 — 아홉 살 아들 자녀공제는 얼마?',
                   '1월의 성적표 — 올해 바뀌는 여섯 가지',
                   '아홉 살의 반전 — 9세 이상으로, 2017년생은 제외',
                   '25만 원 되찾기 — 초1·2 예체능 학원비 15%, 카드 한도 자녀당 50만 원',
                   '카드 25%의 문턱 — 신용 15%, 체크 30%, 전통시장·대중교통 40%',
                   '결혼공제 마지막 해 — 2026년 혼인신고까지 1인 50만 원',
                   '주말부부의 월세 — 부부 각자, 합쳐 1,000만 원',
                   '최 선배의 퀴즈 — 알바하는 대학생 딸 등록금 공제',
                   '12월 31일 전에 — 연금저축·IRP 900만 원, 고향사랑기부 20만 원',
                   '내년부터 또 바뀐다 — 월세 공제 1,400만 원',
                   '세 사람의 결정',
                   '흔한 착각 4가지'],
        'as_of': '2026년 12월 9일 기준 (2026년 귀속 연말정산 · 12월 2일 국회 통과 세법 개정안 반영)',
        'sources': ['소득세법 제59조의2·제59조의4 및 부칙(2026 개정) · 조세특례제한법 제95조의2·제126조의2',
                    '국회 본회의 의결 세법 개정안(2026.12.2) — 아시아경제(12.1) · 이투데이(12.3) · 파이낸셜뉴스(11.30) 보도',
                    '뉴시스(2026.1.16) 세법 시행령 개정 보도 · 아주경제(2026.11.19) 연말정산 절세 전략 보도'],
        'comment_question': '세 사람 중 누구와 가장 비슷하세요? 1. 이 과장(아이 둘) 2. 박 대리(신혼·월세) 3. 최 선배(대학생 자녀·노후) — 번호로 남겨 주세요.',
        'hashtags': ['#연말정산', '#2027연말정산', '#연말정산달라지는점', '#자녀세액공제', '#신용카드소득공제', '#결혼세액공제',
                     '#월세세액공제', '#교육비세액공제', '#연금저축', '#IRP', '#고향사랑기부제', '#13월의월급', '#직장인', '#5060', '#재테크'],
        'tags': ['연말정산', '2027 연말정산', '연말정산 달라지는 점', '2026년 귀속 연말정산', '자녀세액공제', '자녀세액공제 9세',
                 '2017년생 자녀세액공제', '신용카드 소득공제 한도', '카드 공제 자녀', '예체능 학원비 공제', '초등 학원비 세액공제',
                 '대학생 교육비 공제', '결혼세액공제', '혼인신고 세액공제', '주말부부 월세 세액공제', '월세 세액공제 1400만원',
                 '연금저축 세액공제', 'IRP 세액공제', '고향사랑기부금 세액공제', '13월의 월급', '연말정산 꿀팁', '5060 재테크', '도장찍기전에'],
        'publish_slot': '18:00 KST'},
    'chapters': chapters,
}
json.dump(meta, open(os.path.join(OUT, 'meta.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump(sorted(set(REUSED)), open(os.path.join(OUT, '_reused_prompts.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

# 재사용 그림을 이 컴퓨터의 다른 롱폼 렌더 폴더에서 새 렌더 폴더로 복사(같은 문구 = 같은 파일 이름)
R_ROOT = os.path.join(os.environ.get('SHORTS_RENDER_DIR', os.path.join(os.path.expanduser('~'), 'ShortsAutoRender')), 'longform')
IMG = os.path.join(R_ROOT, '18_연말정산2027', '_work', 'images')
os.makedirs(IMG, exist_ok=True)
have = {}
for f in glob.glob(os.path.join(R_ROOT, '*', '_work', 'images', 'art_*.png')):
    have.setdefault(os.path.basename(f), f)
scenes = [s for c in chapters for s in c['scenes']]
arts = [s['image_prompt'] for s in scenes if s['kind'] == 'art']
need, copied = [], 0
for p in dict.fromkeys(arts + [meta['thumbnail']['scene_prompt'], meta['thumbnail_b']['scene_prompt']]):
    name = 'art_' + hashlib.md5(p.encode('utf-8')).hexdigest()[:12] + '.png'
    dst = os.path.join(IMG, name)
    if os.path.exists(dst):
        continue
    if name in have:
        import shutil
        shutil.copy2(have[name], dst)
        copied += 1
    else:
        need.append(p[:70])
chars = sum(len(s['voice']) for s in scenes)
print(f'chapters {len(chapters)} scenes {len(scenes)} art {len(arts)} chars {chars} (~{chars/8.1/60:.1f}분 @8.1자/초)')
print(f'그림 복사 {copied}장 · 새로 만들 그림 {len(need)}장:', *need, sep='\n  ')
print('title len', len(meta['upload']['title']))
