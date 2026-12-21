"""롱폼 21 — 설 전에 부모님 집: 물려받을 때 vs 미리 받을 때 세금 (14번 실용형, 화 12/29 18:00). 12/21 노트북 작성.
고칠 땐 이 파일을 고치고 다시 실행 → meta.json 생성 + 재사용 그림을 렌더 폴더로 복사."""
import hashlib, glob, json, os, shutil, sys
sys.stdout.reconfigure(encoding='utf-8')
BASE = r'C:\shorts_auto\input\longform'
NAME = '21_상속vs증여설전에'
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


SRC_LAW = '출처: 상속세 및 증여세법 제18조~제23조의2(상속공제)·제53조(증여재산공제)·제26조·제56조(세율)'
SRC_EX = '출처: 상속세 및 증여세법 세율·공제 · 금액은 이해를 돕는 가정'
SRC_LIVE = '출처: 상속세 및 증여세법 제23조의2(동거주택 상속공제)'
SRC_GIFT = '출처: 상속세 및 증여세법 제13조(사전증여 합산)·제47조·제53조·제53조의2(혼인·출산)·제57조'
SRC_ACQ = '출처: 지방세법 제10조의2(과세표준)·제11조·제13조의2(증여 중과) · 2026.1.1 이후 취득분'
SRC_SELL = '출처: 소득세법 제97조의2(이월과세)·시행령 제155조·제163조 · 상증법 시행령 제49조(평가기간)'
SRC_REFORM = '출처: 기획재정부 유산취득세 도입 방안(2025.3) · 헤럴드경제·네이트(2025.11 기재위 보류) · 국회 본회의(2026.12.2) 보도'
SRC_FILE = '출처: 상속세 및 증여세법 제67조·제68조·제69조·제70조 · 국세기본법 제47조의2·제47조의4'

chapters = [
    ch('인트로', '설 전에', '설 전에 [부모님 집]', 'Before the New Year Holiday', SRC_EX, [
        A(R('a korean family of three generations sitting around a dining table at a holiday'),
          '설에 가족이 모이면 꼭 한 번은 나오는 이야기가 있어요. "이 집은 나중에 어떻게 하지?" 미리 받는 게 나을지, 나중에 물려받는 게 나을지요.'),
        A(R('a brass balance scale on a wooden table with two identical small house models on'),
          '같은 집인데 어느 쪽을 고르느냐에 따라 세금이 하나도 없을 수도, 집값의 4분의 1 가까이 나갈 수도 있어요. 그래서 설 전에 이 다섯 가지만 확인해 두시면 좋아요.'),
        C('설 전에 확인할 5가지', [('① 재산 전체 크기', '공제선 아래인가', 'green'), ('② 같은 집, 두 가지 계산', '상속 vs 증여', 'orange'),
                              ('③ 같이 산 자녀', '10년 동거 공제', 'green'), ('④ 미리 줘야 유리한 집', '10년 단위', 'orange'),
                              ('⑤ 취득세', '2.8% vs 3.5%·12%', 'red')],
          '첫째, 재산 전체가 공제선 아래인지. 둘째, 같은 집을 두 가지로 계산해 보기. 셋째, 같이 산 자녀가 있는지. 넷째, 미리 주는 게 유리한 경우. 다섯째, 취득세예요.'),
        A(R('a calm korean couple in their sixties sitting at a tax consultant'),
          '오늘 나오는 금액은 모두 이해를 돕기 위한 가정이에요. 우리 집에 맞는 답은 재산 구성에 따라 달라지니, 큰 결정 전에는 꼭 세무사와 계산해 보세요.'),
        A(R('a korean father in his sixties and his daughter in her late twenties looking at'),
          '왜 하필 설이냐면, 형제자매가 한자리에 모이는 날이 1년에 몇 번 없거든요. 이런 이야기는 누구 한 명이 몰래 정하면 나중에 꼭 탈이 나요. 다 같이 들을 때 꺼내는 게 좋아요.'),
    ]),
    ch('두 세금, 같은 점과 다른 점', '같은 점', '같은 세율, [다른] 공제', 'Same Rates, Different Deductions', SRC_LAW, [
        A(R('two identical gift boxes on a dark wooden table, one glowing warm gold'),
          '먼저 기본부터요. 돌아가신 뒤 받는 게 상속, 살아 계실 때 받는 게 증여예요. 놀랍게도 두 세금은 세율표가 똑같아요.'),
        C('상속세·증여세 세율 (같은 표)', [('1억 이하', '10%', 'green'), ('5억 이하', '20%', 'green'), ('10억 이하', '30%', 'orange'),
                                    ('30억 이하', '40%', 'red'), ('30억 초과', '50%', 'red')],
          '받는 금액이 클수록 세율이 계단처럼 올라가요. 맨 아래 칸은 열 중 하나, 맨 위 칸은 절반이에요. 이 표는 상속이든 증여든 같아요.'),
        CMP('그럼 뭐가 다를까?', ('상속 (돌아가신 뒤)', ['공제 {크다}', '재산 전체에 한 번', '신고 6개월'], 'green'),
            ('증여 (살아 계실 때)', ['공제 [작다]', '받는 사람마다 · 10년 단위', '신고 3개월'], 'orange'),
            '다른 건 빼 주는 공제예요. 상속은 재산 전체에서 크게 한 번 빼 주고, 증여는 받는 사람마다 10년에 조금씩 빼 줘요. 이 차이가 결과를 완전히 바꿔요.'),
        A(R('an hourglass with gold sand running out on a dark wooden desk next to a stack of'),
          '신고 기한도 달라요. 상속은 돌아가신 달 말일부터 6개월, 증여는 받은 달 말일부터 3개월이에요. 기한 안에 신고하면 둘 다 세금을 조금 깎아 줘요.'),
    ]),
    ch('확인 1: 재산 전체가 공제선 아래인가', '확인 1', '확인 1: [공제선]', 'Check 1: The Deduction Line', SRC_LAW, [
        A(R('a single large sturdy wooden chest in an empty attic'),
          '첫째, 부모님 재산 전체가 얼마인지 대략 보세요. 집만이 아니라 예금, 보험, 땅까지 다 합친 금액이에요. 빚은 빼 주고요.'),
        A(R('a korean woman in her fifties at a dining table with reading glasses pushed up o'),
          '집값은 공시가격이 아니라 시세로 봐요. 아파트라면 같은 단지 비슷한 집이 최근에 얼마에 팔렸는지가 기준이 돼요. 그래서 생각보다 재산이 크게 잡히는 집이 많아요.'),
        N('어머니(아버지)가 계시면', 10, '억 원', '이 금액까지 상속세 0원', '일괄공제 5억 + 배우자 상속공제 최소 5억 (다른 공제·빚 별도)', 'green',
          '두 분 중 한 분이 먼저 돌아가시고 배우자가 계시면, 공제가 두 개 겹쳐요. 기본 공제와 배우자 공제를 합쳐서, 대략 10억 원까지는 상속세가 없어요.'),
        N('두 분 다 안 계시면', 5, '억 원', '이 금액까지 상속세 0원', '일괄공제 5억 (자녀 수·나이에 따라 인적공제가 더 크면 그쪽)', 'orange',
          '그런데 남은 한 분마저 돌아가시면 배우자 공제가 사라져요. 그때는 공제선이 절반으로 내려가요. 같은 집이라도 두 번째 상속에서 세금이 생기는 이유예요.'),
        C('공제선에 더해지는 것', [('금융재산 공제', '예금 등 순금융재산의 20% · 최대 2억', 'green'),
                               ('동거주택 공제', '10년 같이 산 자녀 · 최대 6억', 'green'),
                               ('배우자 공제', '실제 받은 만큼 · 최대 30억', 'green')],
          '여기에 예금이 있으면 금융재산 공제가 조금 더 붙고, 같이 산 자녀가 있으면 동거주택 공제가 붙어요. 배우자가 실제로 많이 받으면 배우자 공제도 커지고요.'),
        A(R('a calculator, reading glasses and a cup of barley tea on a wooden table under a'),
          '그래서 첫 번째 질문은 이거예요. 우리 집 재산이 이 공제선 아래인가, 위인가. 아래라면 굳이 미리 받을 이유가 거의 없어요. 왜 그런지 바로 계산해 볼게요.'),
    ]),
    ch('확인 2: 같은 집, 두 가지 계산', '확인 2', '확인 2: [두 가지] 계산', 'Check 2: Two Ways to Count', SRC_EX, [
        A(R('a seoul apartment complex at golden hour'),
          '예를 들어 볼게요. 어머니와 아버지가 시세 10억 원짜리 서울 아파트 한 채를 갖고 계시고, 다른 재산은 없다고 가정할게요. 자녀는 한 명이에요.'),
        CMP('시세 10억 집 (가정)', ('아버지가 돌아가신 뒤 물려받으면', ['상속세 {0원}', '어머니 계심 → 공제 10억'], 'green'),
            ('지금 자녀에게 미리 주면', ['증여세 약 [2억 2천만 원]', '+ 취득세 3.5% (약 3,500만 원)'], 'red'),
            '어머니가 계신 상태에서 물려받으면 상속세는 0원이에요. 그런데 지금 자녀에게 미리 주면, 증여세에 취득세까지 집값의 4분의 1 가까이 나가요.'),
        N('지금 미리 줄 때 (성인 자녀 · 10년 내 첫 증여)', 2.2, '억 원', '증여세 (신고 3% 공제 후)', '(10억 - 5천만) × 30% - 6천만 = 2억 2,500만 → 약 2억 1,800만 · 가정', 'red',
          '왜 이렇게 차이 날까요? 증여는 자녀 한 명당 10년에 빼 주는 금액이, 상속 공제의 20분의 1밖에 안 되거든요. 나머지 전부에 세율이 붙어요.'),
        N('두 분 다 안 계신 뒤 물려받으면', 8700, '만 원', '상속세 (신고 3% 공제 후)', '(10억 - 5억) × 20% - 1천만 = 9천만 → 약 8,700만 · 가정', 'orange',
          '두 분 다 안 계신 뒤 물려받으면 공제가 5억 원뿐이라 상속세가 생겨요. 그래도 미리 줄 때보다 훨씬 적어요. 대략 미리 줄 때의 40% 정도예요.'),
        A(R('an older korean man carefully reading a document with a magnifying glass'),
          '그러니까 재산이 공제선 근처라면, 미리 주는 게 오히려 세금을 키울 수 있어요. "미리 줘야 아낀다"는 말은 재산이 꽤 큰 집 이야기예요.'),
        A(R('a calm korean woman in her fifties at a home desk with a laptop open'),
          '우리 집 숫자로 직접 해 보고 싶다면, 국세청 홈택스의 세금 모의계산 메뉴를 써 보세요. 재산 금액과 가족 관계만 넣으면 증여세와 상속세를 대략 계산해 줘요.'),
    ]),
    ch('확인 3: 10년 같이 산 자녀', '확인 3', '확인 3: 같이 산 [10년]', 'Check 3: Ten Years Together', SRC_LIVE, [
        A(R('a korean adult daughter sitting beside her elderly father at a dining table'),
          '셋째, 부모님과 한집에서 오래 산 자녀가 있는지 보세요. 동거주택 상속공제라는 게 있어요. 조건이 맞으면 집값에서 최대 6억 원을 더 빼 줘요.'),
        CL('동거주택 상속공제 조건 (모두 충족)', [dict(text='부모님과 10년 이상 한집에서 계속 함께 살았다', right='10년', right_color='green'),
                                     dict(text='그 10년 동안 집이 계속 한 채였다', right='1세대 1주택', right_color='green'),
                                     dict(text='물려받는 자녀가 집이 없다 (또는 부모님과 공동 소유)', right='무주택', right_color='orange'),
                                     dict(text='그 집을 그 자녀가 물려받는다', right='상속인', right_color='orange')],
           '조건은 네 가지예요. 10년 넘게 한집에 같이 살았고, 그동안 집이 한 채였고, 물려받는 자녀가 집이 없고, 그 자녀가 그 집을 물려받아야 해요.'),
        N('두 분 다 안 계신 뒤 · 10억 집 · 동거 자녀가 상속 (가정)', 0, '원', '상속세', '일괄공제 5억 + 동거주택 공제 최대 6억 → 과세 대상 없음', 'green',
          '아까 두 분 다 안 계셔서 세금이 생겼던 경우요. 같이 산 무주택 자녀가 그 집을 물려받으면, 동거주택 공제가 더해져서 상속세가 사라질 수 있어요.'),
        A(R('an old photo album open on a table showing family photos taken in the same apart'),
          '조심할 건 "같이 살았다"를 증명하는 방법이에요. 주민등록상 같은 주소여야 하고, 중간에 따로 살았던 기간이 있으면 계산이 달라져요. 등본 이력을 미리 떼어 보세요.'),
    ]),
    ch('확인 4: 미리 줘야 유리한 경우', '확인 4', '확인 4: [미리] 줄 때', 'Check 4: When Giving Early Wins', SRC_GIFT, [
        A(R('a young tree being planted in a garden by an older man'),
          '넷째, 그럼 언제 미리 주는 게 유리할까요? 재산이 공제선보다 훨씬 커서, 어차피 높은 세율 칸까지 올라가는 집이에요.'),
        C('미리 받으면 빼 주는 금액 (받는 사람 기준)', [('성인 자녀', '10년마다 5천만 원', 'green'), ('미성년 자녀', '10년마다 2천만 원', 'orange'),
                                            ('혼인·출산', '평생 1억 원 추가', 'green'), ('배우자', '10년마다 6억 원', 'green')],
          '미리 줄 때 빼 주는 금액은 받는 사람마다 따로예요. 성인 자녀는 10년에 5천만 원, 결혼하거나 아이를 낳으면 평생 1억 원이 더 붙어요. 자녀가 여럿이면 그만큼 늘고요.'),
        A(R('a glass jar slowly filling with coins on a windowsill over many days'),
          '그래서 재산이 큰 집은 10년 단위로 나눠서 조금씩 주는 게 기본이에요. 한 번에 큰 칸으로 올라가지 않게, 낮은 칸에서 여러 번 끊는 거예요.'),
        N('성인 자녀 2명 · 10년마다 5천만 원씩 · 30년 (가정)', 3, '억 원', '세금 없이 옮길 수 있는 금액', '5천만 원 × 2명 × 3번 (지금·10년 뒤·20년 뒤)', 'green',
          '예를 들어 자녀 둘에게 10년마다 공제만큼씩 주면, 30년 동안 세 번 줄 수 있어요. 세금 한 푼 없이 꽤 큰 돈이 옮겨 가는 셈이에요. 일찍 시작할수록 횟수가 늘어요.'),
        A(R('two wedding rings resting on a closed white envelope'),
          '결혼과 출산 공제도 기억하세요. 혼인신고 전후 2년, 아이가 태어난 뒤 2년 안에 받으면 1억 원을 더 빼 줘요. 양가 부모님에게 받은 걸 합쳐서 평생 1억 원이에요.'),
        A(R('an elderly korean man handing a small envelope to his teenage grandson at the fr'),
          '손주에게 바로 주는 방법도 있어요. 세금이 열 중 셋만큼 더 붙지만, 자녀를 거쳐 두 번 세금을 내는 것보다 나을 때가 있어요. 그리고 상속 때 다시 합치는 기간이 5년으로 짧아요.'),
        A(R('a seoul apartment complex under a gray cloudy sky in late autumn'),
          '또 하나, 값이 오를 것 같은 집을 미리 주면 오른 몫은 자녀 것이 돼요. 나중에 상속 때 다시 합치더라도 준 날의 가격으로 합치거든요.'),
        Q('주의', '미리 준 재산도, 10년 안에 돌아가시면\n상속 재산에 [다시 합칩니다]', '자녀 등 상속인 10년 · 그 외 5년',
          '대신 조심할 게 있어요. 자녀에게 미리 준 재산은, 10년 안에 돌아가시면 상속 재산에 다시 합쳐요. 손주처럼 상속인이 아닌 사람은 5년이고요. 일찍 시작할수록 유리한 이유예요.'),
    ]),
    ch('확인 5: 취득세', '확인 5', '확인 5: [취득세]', 'Check 5: Acquisition Tax', SRC_ACQ, [
        A(R('two keys on a dark wooden table, one old worn brass key and one new silver key'),
          '다섯째, 많이들 놓치는 취득세예요. 집을 받으면 상속이든 증여든 취득세를 내요. 그런데 세율도, 계산하는 가격도 달라요.'),
        CMP('집을 받을 때 취득세', ('상속', ['{2.8%}', '공시가격 기준', '무주택 자녀가 한 채만 → 0.8%'], 'green'),
            ('증여', ['[3.5%]', '시세 기준', '조건 맞으면 [12%]'], 'red'),
            '상속은 공시가격을 기준으로 2.8%예요. 집 없는 자녀가 물려받아 한 채만 되면 0.8%로 더 낮아지고요. 증여는 시세를 기준으로 3.5%라서, 같은 집이라도 더 나와요.'),
        Q('12%가 되는 경우', '집 여러 채 가진 부모님 → [조정대상지역]\n공시가격 [3억 원 이상] 주택 증여', '한 채 가진 부모님이 자녀에게 주면 3.5%',
          '특히 집이 여러 채인 부모님이 서울 같은 조정대상지역의 집을 주면, 공시가격이 3억 원 이상일 때 취득세가 12%로 뛰어요. 기본의 세 배가 넘어요.'),
        A(R('a dense seoul cityscape at dusk under heavy clouds'),
          '지금은 서울 전체와 경기 일부가 조정대상지역이에요. 그래서 서울에 집이 두 채 이상인 부모님이라면, 증여 전에 취득세부터 따로 계산해 보셔야 해요.'),
        A(R('a korean couple in their thirties carrying moving boxes into a new apartment'),
          '형제가 함께 물려받을 때는 지분이 가장 큰 사람을 기준으로 0.8%를 따져요. 그래서 집 없는 자녀가 지분을 가장 많이 받으면 가족 전체로는 취득세가 줄어들 수 있어요.'),
    ]),
    ch('나중에 팔 때도 다르다', '팔 때', '나중에 [팔 때]', 'When You Sell Later', SRC_SELL, [
        A(R('an empty apartment with moving boxes and a set of keys on the floor'),
          '받은 집을 나중에 팔 때도 차이가 있어요. 양도세는 판 값에서 산 값을 빼서 계산하는데, 받은 집은 산 값을 어떻게 정하느냐가 달라요.'),
        CMP('받은 집을 팔 때 "산 값"은?', ('상속받은 집', ['물려받을 때 {평가한 가격}', '6개월 안에 팔면 그 값이 평가액'], 'green'),
            ('증여받은 집', ['10년 안에 팔면', '[부모님이 산 가격]으로 계산'], 'red'),
            '상속받은 집은 물려받을 때 평가한 가격이 산 값이에요. 반면 증여받은 집을 10년 안에 팔면, 부모님이 처음 산 가격으로 계산해요. 미리 받아서 바로 팔면 아낀 게 없는 셈이에요.'),
        A(R('a korean woman in her late fifties and her son in his thirties sitting together'),
          '상속받은 집을 6개월 안에 팔면, 그 판 값이 상속 때 집값으로 잡혀요. 그래서 양도 차익은 거의 없지만, 대신 상속세 계산 가격도 그만큼 올라가요.'),
        A(R('a young korean couple sitting on the floor of an empty apartment at night'),
          '또 자녀가 이미 집이 있는데 부모님 집을 물려받으면, 원래 살던 집을 먼저 팔 때 한 채로 봐 주는 특례가 있어요. 대신 미리 증여받은 집은 이 특례가 없어요.'),
    ]),
    ch('2027년, 바뀌는 건?', '개편안', '2027년, [바뀌는] 건?', 'What Changes in 2027?', SRC_REFORM, [
        A(R('a government building in seoul at dusk'),
          '"상속세가 곧 바뀐다던데요?" 이런 말도 많이 들으셨을 거예요. 정부가 받는 사람 기준으로 세금을 매기는 유산취득세를 추진하고 있는 건 맞아요.'),
        Q('아직 \'안\'입니다', '유산취득세 (자녀 1인당 5억 공제 등)\n= 정부 [안] · 2028년 시행 목표\n국회 조세소위 보류 (세수 감소 우려)', '현재는 지금 법 그대로',
          '하지만 이건 아직 안이에요. 자녀 한 명당 5억 원을 빼 주는 내용이 담겨 있지만, 국회에서 세금이 크게 줄어든다는 이유로 멈춰 있어요. 목표 시점도 2028년이었고요.'),
        A(R('a long wooden meeting table with empty chairs and scattered blank papers after a'),
          '이번 12월 국회를 통과한 상속세법 개정은 주식 평가 방식 같은 내용이에요. 집을 물려받는 가족의 공제와 세율은 그대로예요. 그러니 지금은 지금 법으로 계산하는 게 맞아요.'),
        A(R('a magnifying glass over two calendar pages exactly one year apart'),
          '그리고 세금은 돌아가신 날, 또는 증여한 날의 법으로 계산해요. 나중에 법이 바뀌더라도 그 전에 일어난 상속과 증여에는 지금 법이 그대로 적용돼요.'),
    ]),
    ch('신고 기한과 가산세', '기한', '신고 [기한]', 'Filing Deadlines', SRC_FILE, [
        TL('신고 기한 (말일 기준)', [('증여', '받은 달 말일 + 3개월', 'orange', True), ('상속', '돌아가신 달 말일 + 6개월', 'green'),
                               ('기한 안에 신고', '세금 3% 깎아 줌', 'green'), ('안 하면', '가산세 20% + 하루 이자', 'red')],
           '기한도 꼭 챙기세요. 증여는 받은 달 말일부터 3개월, 상속은 6개월이에요. 기한 안에 신고하면 세금을 조금 깎아 주고, 안 하면 다섯 중 하나만큼 가산세가 더 붙어요.'),
        A(R('a korean tax office service counter seen from the waiting area'),
          '세금이 한 번에 내기 큰 금액이면 나눠 낼 수도 있어요. 두 달 안에 나눠 내는 분납, 세무서 허가를 받아 몇 년에 걸쳐 내는 연부연납이 있어요.'),
        A(R('a neatly organized folder of family documents on a desk next to a pair of readin'),
          '그리고 가족끼리 돈이나 집을 옮겼다면, 금액과 날짜를 적어 두세요. 10년 안의 증여는 다 합쳐서 보니, 나중에 기억에만 의존하면 신고가 틀어지기 쉬워요.'),
        A(R('a korean woman in her sixties at a government office counter submitting papers'),
          '배우자 공제는 기한이 하나 더 있어요. 상속세 신고 기한이 지난 뒤 9개월 안에, 배우자 몫을 실제로 나눠서 등기까지 마쳐야 큰 공제를 받을 수 있어요. 최소 공제는 그것과 상관없이 받고요.'),
    ]),
    ch('설에 확인할 질문 6가지', '설 체크', '설에 [물어볼] 것', 'Questions for the Holiday', SRC_EX, [
        A(R('a warm family dinner table seen from above with dishes and hands passing food'),
          '그럼 설에 가족이 모였을 때 무엇을 물어보면 될까요? 돈 이야기라 꺼내기 어렵지만, 이 여섯 가지만 확인하면 방향이 잡혀요.'),
        CL('설에 확인할 6가지', [dict(text='집·예금·보험 합친 재산은 대략 얼마?', right='공제선', right_color='green'),
                             dict(text='두 분 중 한 분만 계신가, 두 분 다 계신가', right='10억/5억', right_color='orange'),
                             dict(text='10년 넘게 같이 산 무주택 자녀가 있나', right='동거 공제', right_color='green'),
                             dict(text='지난 10년 동안 자녀에게 준 돈이 있나', right='합산', right_color='red'),
                             dict(text='부모님 집이 몇 채, 어느 지역인가', right='취득세 12%', right_color='red'),
                             dict(text='물려받을 자녀에게 집이 있나', right='0.8%·특례', right_color='orange')],
           '재산 전체 크기, 두 분이 다 계신지, 같이 산 무주택 자녀가 있는지, 지난 10년 동안 준 돈, 부모님 집이 몇 채이고 어디인지, 그리고 받을 자녀에게 집이 있는지예요.'),
        A(R('an older korean couple and their adult children laughing together at a kitchen t'),
          '이 여섯 가지 답을 들고 세무사를 찾아가면, 상담이 훨씬 짧고 정확해져요. 그리고 무엇보다, 부모님 뜻을 먼저 듣는 게 순서예요.'),
        A(R('an older korean father and his adult son talking on a park bench in autumn'),
          '혹시 부모님이 먼저 꺼내기 어려워하시면, 이 영상을 같이 보시는 것도 방법이에요. 세금 이야기로 시작하면, 재산을 달라는 말처럼 들리지 않거든요.'),
    ]),
    ch('흔한 착각 4가지', '착각', '흔한 [착각] 4가지', 'Four Common Myths', SRC_EX, [
        CL('상속·증여, 흔한 착각', [dict(text='미리 주면 무조건 세금이 적다', mark='x'), dict(text='집 한 채면 상속세 걱정 없다', mark='x'),
                              dict(text='증여받은 집은 바로 팔아도 된다', mark='x'), dict(text='내년부터 자녀 공제가 5억으로 늘어난다', mark='x')],
           '흔한 착각 네 가지예요. 미리 주면 무조건 싸다, 집 한 채면 걱정 없다, 증여받은 집은 바로 팔아도 된다, 내년부터 자녀 공제가 5억으로 늘어난다. 넷 다 틀렸어요.'),
        A(R('a korean grandmother sitting by a window in a modest apartment holding a cup of'),
          '특히 두 번째요. 두 분 중 한 분이 먼저 돌아가실 때는 세금이 없어도, 남은 한 분이 돌아가실 때는 공제가 절반으로 줄어요. 서울 아파트 한 채만으로 그 선을 넘는 집이 많아요.'),
        A(R('a korean man in his thirties at a desk at night calculating'),
          '세 번째 착각도 위험해요. 증여받은 집을 10년이 안 돼 팔면, 부모님이 처음 산 가격으로 양도세를 계산해요. 증여세는 증여세대로 내고, 양도세도 줄지 않는 거예요.'),
        A(R('a magnifying glass over a stack of coins on a desk'),
          '그리고 네 번째요. 유산취득세 이야기를 듣고 기다리는 분도 있는데, 아직 국회를 통과하지 않은 안이에요. 바뀌면 그때 다시 정리해 드릴게요.'),
    ]),
    ch('마무리', '마무리', '도장은 [천천히]', 'Facts First', SRC_EX, [
        CL('오늘의 5가지', [dict(text='재산 전체가 공제선(10억/5억) 아래인가', right='확인 1', right_color='green'),
                          dict(text='같은 집, 상속과 증여로 두 번 계산', right='확인 2', right_color='orange'),
                          dict(text='10년 같이 산 무주택 자녀', right='확인 3', right_color='green'),
                          dict(text='재산이 크면 10년 단위로 나눠서', right='확인 4', right_color='orange'),
                          dict(text='취득세 2.8% · 3.5% · 12%', right='확인 5', right_color='red')],
           '정리할게요. 재산 전체가 공제선 아래인지, 같은 집을 두 가지로 계산해 보기, 같이 산 자녀, 재산이 크면 10년 단위로, 그리고 취득세. 이 다섯 가지예요.'),
        Q('여러분의 집은?', '우리 집은 어느 쪽에 가까울까요?\n1. 나중에 물려받는 쪽\n2. 미리 나눠 받는 쪽\n3. 아직 이야기를 못 꺼냈다', '번호로 남겨 주세요',
          '여러분 집은 어느 쪽에 가까우세요? 1번 나중에 물려받는 쪽, 2번 미리 나눠 받는 쪽, 3번 아직 이야기를 못 꺼냈다. 번호로 댓글 남겨 주세요.'),
        dict(kind='title', title='다음 영상\n{매주 화·금 저녁 6시}', sub='구독하고 놓치지 마세요 · 도장찍기전에',
             voice='도장찍기전에는 매주 화요일과 금요일 저녁 6시에 새 영상으로 찾아옵니다. 도장은 천천히, 팩트는 먼저.'),
    ]),
]

meta = {
    'format': 'long', 'rate': '+30%', 'voice_style': 'M1', 'field': 'realestate', 'card_theme': 'dark',
    'script_version': 'v8 실용형 (12/21 사장님 "ㄱㄱ" — 14번처럼 확인 5곳·체크리스트, v9 이야기형 안 씀)',
    'privacy': 'private',
    'fact_check': (
        '2026-12-21 확인. [세율] 상증법 26조(상속)·56조(증여) 같은 세율표: 1억 이하 10%, 5억 이하 20%(누진공제 1천만), 10억 이하 30%(6천만), 30억 이하 40%(1.6억), 초과 50%(4.6억). 신고세액공제 3%(69조). '
        '[상속공제] 일괄공제 5억(21조, 기초2억+인적공제 합계와 큰 것), 배우자 상속공제 실제 상속분·최소 5억·최대 30억(19조, 신고기한 다음 날부터 9개월 내 분할), 배우자+자녀 최소 10억(여러 세무 안내 일치), 금융재산 순금융재산 20%·최대 2억(22조), 동거주택 상속공제 주택가액 100%·한도 6억(23조의2: 10년 이상 계속 동거, 10년 이상 1세대1주택, 상속개시일 무주택 또는 피상속인과 공동소유 직계비속 상속인). 배우자 단독상속 시 일괄공제 미적용 해석 → 예시는 배우자+자녀. '
        '[증여공제] 53조: 배우자 6억, 성인 자녀 5천만(미성년 2천만), 10년 합산. 53조의2 혼인·출산 평생 1억(롱폼 12 fact_check 동일). 사전증여 합산: 상속인 10년·그 외 5년(13조), 합산은 증여 당시 가액. '
        '[예시·가정] 시세 10억 아파트 1채·다른 재산 없음·자녀 1명. 배우자 생존 상속: 공제 10억 → 0원. 지금 성인 자녀 증여(10년 내 첫 증여): (10억-5천만)×30%-6천만=2억2,500만×0.97≈2억1,825만(약 2억 2천만). 취득세 3.5%×시가인정액 10억=3,500만(지방교육세 등 제외). 합계 약 2.5억 = 집값 4분의 1 가까이. 두 분 다 안 계신 뒤 상속: (10억-5억)×20%-1천만=9천만×0.97=8,730만(약 8,700만, 증여 대비 약 40%). 동거주택 공제 시: 10억-5억-6억<0 → 0원. 증여공제 5천만 = 상속공제 10억의 20분의 1. '
        '[취득세] 상속 주택 2.8%(지방세법 11조), 무주택 가구 상속 1가구1주택 0.8%(taxmedicenter·wikidocs), 상속 과세표준 시가표준액(10조의2 단서, taxmedicenter), 증여 3.5%·과세표준 시가인정액(2023.1.1~), 조정대상지역 공시가 3억 이상 주택 증여 12%·1세대1주택자가 배우자·직계존비속에게 증여 시 3.5%(13조의2, 롱폼 12 동일, 미래에셋·tilnote). 조정대상지역 서울 25개구+경기 12곳(2025.10.16). 12% ≈ 3.5%의 3.4배(\'세 배가 넘어요\'). '
        '[양도] 증여받은 부동산 10년 내 양도 시 증여자 취득가액(소득세법 97조의2 이월과세, 2023.1.1 이후 증여분). 상속주택 취득가액 = 상속개시일 평가액(시행령 163조⑨), 평가기간 상속개시일 전후 6개월(상증법 시행령 49조) → 6개월 내 매매가가 시가. 상속주택 특례(시행령 155조②): 상속받은 주택과 일반주택 보유 시 일반주택 양도 비과세 판정에서 상속주택 제외 — 증여주택은 해당 없음. '
        '[개편] 유산취득세: 정부 2025.3 발표·2028 시행 목표, 자녀 1인 5억·배우자 10억 공제(헤럴드경제·세정일보·NTN), 국회 기재위 조세소위 보류(세수 2조 감소, 헤럴드경제·네이트 2025.11), 2026.10 기준 미통과(policyplus). 2026.12.2 본회의 상증법 개정 = 상장주식 보충적 평가(PBR 0.8)·가업상속공제 정비(네이트 12.2, 롱폼 15 fact_check) → 주택 상속 공제·세율 변화 없음. 대본 \'안\'으로 명시. '
        '[신고·가산세] 증여 신고 증여일 속한 달 말일부터 3개월(68조), 상속 6개월(67조), 무신고 가산세 20%(국세기본법 47조의2), 납부지연 하루 0.022%, 분납 1천만 원 초과 2개월(70조), 연부연납 허가(71조). '
        '[비유] 20% = 다섯 중 하나, 10% = 열 중 하나, 50% = 절반, 약 2.5억/10억 = 4분의 1 가까이, 5천만/10억 = 20분의 1, 8,700만/2.18억 ≈ 40%. 모든 금액은 가정.'),
    'thumbnail': {'style': 'v8', 'scene_prompt': R('an older korean couple and their adult children laughing together at a kitchen t'),
                  'lines': ['"미리 받으면 손해?"', '부모님 집 [상속 vs 증여]'], 'tag': '설 전에'},
    'thumbnail_b': {'style': 'v8', 'scene_prompt': R('a brass balance scale on a wooden table with two identical small house models on'),
                    'lines': ['"같은 10억 집인데"', '세금 [2억] 차이?'], 'tag': '상속 vs 증여'},
    'upload': {
        'title': '부모님 집 상속 vs 증여 2027, 미리 받으면 세금 더 낼 수도 (상속세 10억 공제·증여세 5천만·취득세 12%)',
        'hook': ('설에 가족이 모이면 나오는 "이 집은 나중에 어떻게 하지?"\n'
                 '같은 10억 원 집도 물려받느냐 미리 받느냐에 따라 세금이 0원에서 2억 원 넘게 갈릴 수 있습니다. 설 전에 확인할 5가지를 정리했습니다(예시 금액은 가정).'),
        'covers': ['설 전에 확인할 5가지',
                   '두 세금 — 세율표는 같고 공제가 다르다',
                   '확인 1: 재산 전체가 공제선(10억/5억) 아래인가',
                   '확인 2: 같은 10억 집, 상속 0원 vs 증여 약 2억 2천만 원',
                   '확인 3: 10년 같이 산 자녀 — 동거주택 상속공제 최대 6억',
                   '확인 4: 미리 줘야 유리한 경우 — 10년 단위·혼인출산 1억',
                   '확인 5: 취득세 — 상속 2.8%, 증여 3.5%·12%',
                   '나중에 팔 때 — 이월과세 10년·상속주택 특례',
                   '2027년 바뀌는 건? — 유산취득세는 아직 정부 안',
                   '신고 기한과 가산세 — 증여 3개월·상속 6개월',
                   '설에 확인할 질문 6가지',
                   '흔한 착각 4가지'],
        'as_of': '2026년 12월 21일 기준 (현행 상속세 및 증여세법 · 유산취득세는 국회 미통과 정부 안)',
        'sources': ['상속세 및 증여세법 제13조·제18조~제23조의2·제26조·제53조·제53조의2·제56조·제67조~제70조',
                    '지방세법 제10조의2·제11조·제13조의2 · 소득세법 제97조의2, 시행령 제155조·제163조',
                    '기획재정부 유산취득세 도입 방안(2025.3) · 국회 기재위 조세소위 보도(2025.11) · 본회의 보도(2026.12.2)'],
        'comment_question': '우리 집은 어느 쪽? 1. 나중에 물려받는 쪽 2. 미리 나눠 받는 쪽 3. 아직 이야기를 못 꺼냈다 — 번호로 남겨 주세요.',
        'hashtags': ['#상속세', '#증여세', '#상속증여', '#부모님집', '#상속공제', '#증여재산공제', '#동거주택상속공제', '#취득세',
                     '#유산취득세', '#설날', '#부동산세금', '#5060', '#재테크', '#도장찍기전에'],
        'tags': ['상속 증여 비교', '상속 vs 증여', '상속세', '증여세', '부모님 집 상속', '부모님 집 증여', '상속세 공제 10억',
                 '상속세 면제 한도', '증여세 면제 한도', '자녀 증여 5천만', '혼인 출산 증여공제', '동거주택 상속공제',
                 '증여 취득세 12%', '상속 취득세', '이월과세', '상속주택 양도세', '유산취득세', '상속세 개편 2027',
                 '5060 재테크', '도장찍기전에'],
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
print(f'chapters {len(chapters)} scenes {len(scenes)} art {len(arts)} chars {chars} (~{chars/8.27/60:.1f}분 @8.27자/초)')
print(f'그림 복사 {copied}장 · 새로 만들 그림 {len(need)}장:', *need, sep='\n  ')
print('title len', len(meta['upload']['title']))
