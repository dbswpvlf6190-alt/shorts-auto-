"""롱폼 17 — 재건축 부담금·분담금·조합원 지위 (v9 이야기형, 화 12/15 18:00). 12/7 노트북 작성.
고칠 땐 이 파일을 고치고 다시 실행 → meta.json 생성."""
import json, os, sys
sys.stdout.reconfigure(encoding='utf-8')
BASE = r'C:\shorts_auto\input\longform'
OUT = os.path.join(BASE, '17_재건축부담금')
os.makedirs(OUT, exist_ok=True)

# 롱폼 13·14에서 이미 만든 그림 프롬프트(앞부분으로 찾아 그대로 재사용 → 무료 한도 절약)
_OLD = []
for _n in ('13_금리인상대출이자', '14_종부세고지서확인'):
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


SRC_STORY = '출처: 재건축초과이익 환수에 관한 법률 · 인물과 금액은 이해를 돕는 가정'
SRC_BP = '출처: 서초구 예정액 통지 · 리얼캐스트(2026.11.26) · 한겨레(12.2) · 동아일보(11.20) 보도'
SRC_COST = '출처: 더퍼블릭(2026.1.14) 정비업계 추산 · 도시 및 주거환경정비법(공사비 검증)'
SRC_LAW = '출처: 재건축초과이익 환수에 관한 법률 · 법제처 찾기쉬운 생활법령 「재건축부담금」'
SRC_RELIEF = '출처: 재건축초과이익 환수법 개정(2024.3.27 시행) · 국토교통부 하위법령 입법예고(2024.2.1)'
SRC_TRANSFER = '출처: 도시 및 주거환경정비법 제39조 · 대법원 판결(2025.8.14) · 뉴데일리(2026.7.21) 보도'
SRC_LOAN = '출처: 머니투데이 노량진 조합원 대출 조건 보도 · 정비사업 입주 후 납부 분석'
SRC_REMODEL = '출처: 국토교통부 보도자료(2026.11.17) · 주택법 시행령 개정안'

OLD_COMPLEX = 'an old korean apartment complex of five-story buildings with tall trees at dusk, wide view, no signs, no text'

chapters = [
    ch('인트로', '세 집', '같은 동, [세 집]', 'Three Neighbors', SRC_STORY, [
        A(OLD_COMPLEX,
          '같은 아파트, 같은 평수인데 재건축 부담금이 세 배 넘게 차이 납니다. 서울의 한 40년 된 아파트 단지가 드디어 재건축에 들어갔어요.'),
        A(R('an older korean man in his seventies watering plants'),
          '302호 박 할아버지는 1999년에 이 집을 사서 27년째 살고 있어요. 집은 이거 한 채뿐이에요. 아이들 셋을 이 집에서 다 키웠고, 베란다 화분은 할머니 몫이래요.'),
        A(R('a korean man in his fifties at a home desk holding a thick bound loan agreement'),
          '옆집 김 부장은 5년 전에 대출을 끼고 이 집으로 갈아탔어요. 김 부장도 집은 한 채뿐이죠. "재건축만 되면 새 아파트"라는 말에 무리해서 들어왔대요.'),
        A(R('a young korean couple looking at a scale model of an apartment complex'),
          '그리고 이 단지 아래층 집을 사려고 계약서를 만지작거리는 30대 정씨 부부가 있어요.'),
        Q('퀴즈', '같은 동 · 같은 평수 · 둘 다 [한 채뿐]\n박 할아버지 27년, 김 부장 5년\n재건축 부담금, 누가 더 낼까요?', '3초 드릴게요',
          '퀴즈 하나 드릴게요. 같은 동, 같은 평수, 둘 다 집은 한 채뿐이에요. 재건축 부담금, 누가 더 낼까요? 3초 드릴게요.'),
        A(R('an older korean couple sitting on a sofa in a bright living room'),
          '정답은 김 부장이에요. 그것도 세 배 넘게요. 박 할아버지는 그마저도 집을 팔 때까지 미룰 수 있어요. '
          '오늘은 이 세 집 이야기로, 재건축하면 내 돈이 얼마나 나가는지 풀어 볼게요. 인물과 금액은 이해를 돕기 위한 가정이에요.'),
    ]),
    ch('20년 만의 첫 청구서', '첫 청구서', '20년 만의 [첫 청구서]', 'The First Bill in 20 Years', SRC_BP, [
        A('a new luxury korean apartment complex with modern towers at dusk, seen from across a quiet street, no signs, no text',
          '먼저 진짜 뉴스부터요. 지난달 서울 서초구의 한 재건축 아파트에 재건축 부담금 예정액이 통지됐어요. 강남에서는 처음이에요.'),
        N('반포현대 재건축 부담금 예정액', 179, '억 원', '조합 전체 (서초구 통지)', '조합원 1인당 평균 약 2억 2천만 원', 'red',
          '2021년에 다 지은 반포현대예요. 조합 전체에 179억 원, 한 사람에 평균 2억 2천만 원꼴이에요.'),
        A(R('a korean city hall building and a national government building'),
          '조합은 바로 반발했어요. 집회와 소송까지 이야기가 나왔죠. 서초구도 이 제도를 아예 없애 달라고 정부에 요청했고, 주민 8천 명 넘게 탄원서를 냈어요. 그래도 정부는 법대로 간다는 입장이에요.'),
        A('a wall calendar for december on a kitchen wall with the last week circled in red pen, blurred numbers, soft morning light',
          '왜 하필 지금일까요? 부담금은 다 짓고 나서 정해진 기간 안에만 매길 수 있거든요. 국토부는 이 단지의 기한을 올해 12월 30일로 봤어요. 실제로 내는 건 내년 상반기예요.'),
        A(R('a long row of korean apartment buildings at night with many lit windows'),
          '이건 시작일 뿐이에요. 서울에서만 50곳이 넘는 단지가 이미 예정액을 받았어요. 한강변의 한 단지는 한 사람에 7억 원대가 될 거라는 계산도 나왔고요.'),
        A(R('a korean couple in their fifties sitting at a kitchen table at night looking worried at a smartphone'),
          '박 할아버지네 단지 단톡방도 이 뉴스로 난리가 났어요. "우리도 저거 내야 돼?" "새 아파트 받는 것도 돈인데, 세금 같은 걸 또 내?" 그날 밤 단톡방 알림이 백 개가 넘었대요.'),
    ]),
    ch('재건축하면 나가는 돈 3가지', '3가지', '나가는 돈 [3가지]', 'Three Costs', SRC_STORY, [
        C('재건축하면 내 주머니에서 나가는 돈', [('① 분담금', '새 집 값에서 헌 집 값을 빼고 모자란 돈', 'orange'),
                                       ('② 부담금', '많이 오른 몫의 일부를 나라에', 'red'),
                                       ('③ 이자', '이주비·분담금 대출', 'navy')],
          '재건축하면 나가는 돈은 크게 세 가지예요. 새 집을 받으려고 보태는 분담금, 집값이 많이 오르면 나라에 내는 부담금, 그리고 그동안 빌린 돈의 이자예요.'),
        A('two keys on a dark wooden table, one old worn brass key and one new silver key, warm side light, close up',
          '분담금은 헌 집을 내고 새 집을 받는 값이에요. 헌 차를 맡기고 새 차를 살 때 모자란 돈을 보태는 것처럼요.'),
        A(R('a korean couple in their thirties carrying moving boxes into a new apartment'),
          '헌 집 몸값은 감정평가로 정해져요. 그런데 공사비가 오르면 사업 전체가 남기는 돈이 줄고, 그만큼 헌 집 몸값도 낮게 쳐지기 쉬워요. 새 집 값은 오르고 헌 집 몸값은 내려가니, 보탤 돈이 양쪽에서 늘어나는 거죠.'),
        A(R('a brass balance scale on a wooden table with two identical small house models'),
          '부담금은 달라요. 재건축으로 집값이 동네 평균보다 훨씬 많이 올랐다면, 그 넘치는 몫의 일부를 나라가 가져가요. 정식 이름은 재건축초과이익환수, 줄여서 재초환이에요.'),
        A(R('an hourglass on a dark wooden table'),
          '마지막 이자는 조용히 쌓여요. 공사하는 몇 년 동안 이사 갈 집을 구하려고 빌린 돈, 분담금을 미루느라 빌린 돈에 매달 이자가 붙거든요.'),
    ]),
    ch('분담금이 불어난 이유', '분담금', '분담금이 [불어난] 이유', 'Why Costs Ballooned', SRC_COST, [
        A('a large apartment construction site with tall tower cranes at sunset, wide view, no people, no signs, no text',
          '요즘 재건축 이야기에서 가장 자주 나오는 말이 분담금 폭탄이에요. 공사비가 많이 올라서예요.'),
        N('정비사업 공사비', 1000, '만 원', '3.3㎡(1평)당, 이를 넘는 수준', '정비업계 (2026년 1월 보도)', 'orange',
          '아파트 한 평을 짓는 데 드는 돈이 천만 원을 넘어섰어요. 몇 년 전엔 생각도 못 하던 값이에요.'),
        CMP('강남의 한 재건축 단지, 작은 평수 조합원 (정비업계 추산)', ('34평형(전용 84㎡)을 받으면', ['분담금 {7억} 원 안팎'], 'orange'),
            ('더 큰 평형(전용 100㎡ 이상)', ['분담금 [10억] 원 넘게'], 'red'),
            '강남의 한 재건축 단지는, 작은 평수 조합원이 34평형을 받으려면 7억 원 안팎, 더 큰 집을 받으려면 10억 원이 넘게 든다는 추산이 나왔어요.'),
        A(R('a middle-aged korean man sitting alone at a desk at night with a calculator'),
          '김 부장 얼굴이 굳었어요. "설명회 때는 2억이면 된다더니." 처음 조합 설명회에서 들은 분담금은 이것보다 훨씬 적었거든요. 그때 추정액은 말 그대로 추정이었던 거예요.'),
        A('a large community meeting hall with rows of folding chairs filled with older korean residents seen from behind, warm light, no signs, no text',
          '그런데 분담금은 처음 들은 금액이 끝이 아니에요. 공사비가 오르면 총회를 거쳐 다시 늘어날 수 있어요. 공사비가 많이 오르면 조합원들이 검증을 요청하는 제도도 있으니, 총회는 꼭 챙기세요.'),
    ]),
    ch('부담금은 계단으로', '계단', '부담금은 [계단]으로', 'Counted Like Stairs', SRC_LAW, [
        A(R('a large stone staircase with seven wide steps'),
          '이제 부담금이요. 부담금은 계단처럼 계산해요. 기준은 조합원 한 사람이 평균 얼마나 이익을 봤느냐예요.'),
        C('재건축 부담금 계단 (조합원 1인당 평균 초과이익)', [('8천만 원까지', '{면제}', 'green'),
                                              ('5천만 원씩 한 계단', '10% → 20% → 30% → 40%', 'orange'),
                                              ('2억 8천만 원 넘는 몫', '[50%]', 'red')],
          '한 사람 이익이 8천만 원까지는 한 푼도 안 내요. 거기서부터 5천만 원씩 한 계단 오를 때마다 내는 비율이 10%씩 올라가고, 맨 위 계단은 절반이에요.'),
        A(R('two staircases side by side in a dark hall'),
          '중요한 건, 계단마다 그 칸에 들어가는 몫에만 그 비율이 붙는다는 거예요. 이익 전체에 50%를 매기는 게 아니에요.'),
        A(R('a mountain trail with a hiker seen from behind'),
          '예를 들어 한 사람 이익이 1억 원이면, 8천만 원을 넘는 2천만 원에만 10%가 붙어요. 200만 원이에요. 첫 계단에서는 생각보다 적죠. 계단을 올라갈수록 무거워지는 거예요.'),
        N('우리 단지 가정: 1인당 초과이익 2억 원', 2100, '만 원', '감면 전 부담금 (1인당)', '500만 + 1,000만 + 600만 원 (가정 계산)', 'red',
          '세 집의 단지가 한 사람에 2억 원씩 더 오른 걸로 계산됐다고 해 볼게요. 계단대로 더하면 감면 전 부담금은 한 사람에 2,100만 원이에요.'),
        A(R('a korean woman in her fifties at a dining table with reading glasses pushed up'),
          '김 부장 아내가 물었어요. "그럼 우리도 2,100만 원이야?" 김 부장네는 맞아요. 그런데 박 할아버지는 달라요.'),
    ]),
    ch('박 할아버지의 반전', '반전', '27년의 [반전]', 'The Twist', SRC_RELIEF, [
        A(R('an older korean man standing on a balcony at dusk with a cup of tea'),
          '박 할아버지는 이 집 한 채만 27년째 갖고 있어요. 2024년 3월부터는 이런 분의 부담금을 깎아 줘요.'),
        C('집 한 채만 오래 가진 조합원 감면', [('6년 미만', '감면 [없음]', 'red'),
                                    ('10년 이상', '{50%} 감면', 'orange'),
                                    ('20년 이상', '{70%} 감면', 'green')],
          '집 한 채만 6년 넘게 가졌으면 깎아 주기 시작해서, 10년이면 절반, 20년이 넘으면 70%를 깎아 줘요.'),
        CMP('같은 동 · 같은 평수 · 같은 단지 (가정)', ('박 할아버지 (27년)', ['2,100만 원에서 70% 감면', '{630만 원}'], 'green'),
            ('김 부장 (5년)', ['감면 없음', '[2,100만 원]'], 'red'),
            '그래서 박 할아버지는 630만 원, 김 부장은 2,100만 원이에요. 같은 집인데 세 배 넘게 차이가 나요.'),
        A(R('a korean tax office service counter seen from the waiting area'),
          '그런데 이 감면은 저절로 되는 게 아니에요. 한 채뿐이었다는 것, 그리고 몇 년을 가졌는지를 서류로 증명해서 신청해야 해요. 박 할아버지 아들이 구청에 낼 서류부터 챙기기로 했어요.'),
        A(R('a calm older korean man in a cardigan smiling slightly'),
          '반전이 하나 더 있어요. 60세가 넘고 집이 한 채뿐이면, 담보를 맡기고 그 집을 팔 때까지 내는 날을 미룰 수 있어요.'),
        A('an older korean couple walking slowly through an old apartment complex with tall trees in autumn, seen from behind, soft light',
          '다만 미뤘다가 집을 팔거나 물려주면 그때 내야 하고, 사정에 따라 이자도 붙어요. 영영 안 내는 건 아니에요.'),
        A('a korean man in his fifties standing alone in the parking lot of an old apartment complex at night, seen from behind, cool light',
          '김 부장은 억울하대요. "나도 한 채뿐인데 5년이라고 한 푼도 안 깎아 줘?" 6년이 안 되면 감면이 없거든요.'),
    ]),
    ch('정씨 부부의 계약서', '계약서', '정씨 부부의 [계약서]', 'The Young Couple\'s Contract', SRC_TRANSFER, [
        A('a young korean couple in their thirties at a real estate office desk seen from behind, papers on the desk blurred, warm light, no text',
          '이제 아래층을 사려던 정씨 부부예요. 이 단지가 마음에 들어서, 새 아파트가 되기 전에 들어가려는 거죠.'),
        Q('퀴즈 2', '조합이 이미 생긴 [투기과열지구] 재건축 아파트\n지금 사면, 새 아파트를 받을 수 있을까요?', '3초 드릴게요',
          '두 번째 퀴즈예요. 이 단지는 이미 조합이 생겼고, 투기과열지구예요. 지금 사면 정씨 부부도 나중에 새 아파트를 받을 수 있을까요? 3초 드릴게요.'),
        A(R('close-up of an apartment door with a key in the lock'),
          '보통은 못 받아요. 투기과열지구 재건축은 조합이 생긴 뒤로 집을 사도 조합원 자격이 넘어오지 않아요. 새 아파트 대신 돈으로 정리될 수 있어요.'),
        A(R('a korean office worker in his thirties looking at his phone on a city bus at night'),
          '정씨 남편이 중개사무소에서 들은 말이 있어요. "여긴 예외 매물이라 괜찮아요." 그런데 그 말만 믿으면 안 돼요. 파는 사람이 정말 조건을 채웠는지, 서류로 확인해야 해요.'),
        C('그래도 조합원 자격이 넘어오는 경우', [('파는 사람이', '한 채만 {10년} 갖고 {5년} 살았을 때', 'green'),
                                     ('상속·이혼', '처럼 사정이 있을 때', 'navy'),
                                     ('사업이 멈췄을 때', '정해진 기간 넘게 진행이 안 되면', 'orange')],
          '예외는 있어요. 파는 사람이 한 채만 10년 넘게 갖고 5년 넘게 살았거나, 상속이나 이혼처럼 사정이 있거나, 사업이 오래 멈춘 경우예요.'),
        A(R('a korean couple in their sixties sitting together at a dining table looking at a paper'),
          '그런데 함정이 있어요. 집이 부부 공동명의라면요? 작년 8월 대법원은, 공동명의면 두 사람 모두 이 조건을 갖춰야 한다고 봤어요.'),
        N('서울 조합원 지위 양도 제한 구역', 128, '곳', '재건축 79 · 재개발 49', '2026년 7월 보도 기준', 'navy',
          '서울에서 이렇게 사고팔기가 묶인 구역이 128곳이에요. 정씨 부부는 계약서를 다시 접었어요.'),
    ]),
    ch('분담금 0원의 함정', '0원', '분담금 [0원]의 함정', 'The Zero-Cost Trap', SRC_LOAN, [
        A('a glossy apartment sales brochure lying on a wooden table next to a cup of coffee, brochure text blurred and unreadable, warm light',
          '김 부장 단지에는 이런 말도 돌았어요. "분담금 0원, 입주하고 나중에 내면 돼."'),
        A('a glass jar on a dark table slowly filling with dark sand from above, dim warm light, close up',
          '조합이 깎아 주는 게 아니에요. 조합원 이름으로 대출을 받아 미뤄 두는 거예요. 안 내는 동안에도 이자는 매달 쌓여요.'),
        N('1억 원을 연 7%로 5년 미루면', 3500, '만 원', '이자만 (단순 계산, 가정)', '한 단지 추가 이주비 대출 금리 최대 연 7% (보도)', 'red',
          '어떤 단지는 이 대출 금리가 최대 연 7%였어요. 1억 원을 5년 미루면 단순 계산으로 이자만 3,500만 원이에요. 김 부장 부담금보다 커요.'),
        A('a korean man in his fifties walking alone down a long apartment corridor at night, seen from behind, cool light',
          '그리고 입주할 때 그 대출을 새 대출로 못 바꾸면, 그 돈을 한꺼번에 현금으로 마련해야 해요.'),
        A(R('close-up of a hand putting a plain bank card into a leather wallet'),
          '그래서 이런 대출을 쓰기 전엔 세 가지를 꼭 물어보세요. 금리가 고정인지 바뀌는지, 언제까지 갚아야 하는지, 입주할 때 한꺼번에 갚아야 하는지요. 김 부장은 이 질문을 수첩 맨 위에 적었어요.'),
    ]),
    ch('옆 단지는 리모델링', '리모델링', '옆 단지는 [리모델링]', 'Next Door: Remodeling', SRC_REMODEL, [
        A('an older korean apartment building under renovation with scaffolding and green safety netting, daytime, no people, no signs, no text',
          '옆 단지는 재건축 대신 리모델링을 고민 중이래요. 다 부수지 않고 뼈대를 살려서 넓히는 방식이죠.'),
        N('아파트 리모델링 동의율', 70, '%', '지금 75%에서 낮아짐', '2027년 1월 1일 이후 허가 신청분부터', 'green',
          '리모델링은 내년부터 문턱이 낮아져요. 지금은 주민 75%가 찬성해야 하는데, 70%로 내려가요. 내년 1월부터 허가를 신청하는 단지부터예요.'),
        A(R('a korean apartment building facade at noon with clear blue sky'),
          '리모델링은 재건축 부담금 대상이 아니에요. 대신 집을 늘릴 수 있는 폭에 한계가 있어서, 어느 쪽이 나은지는 단지마다 달라요. 우리 단지가 어느 쪽인지, 총회 자료에서 꼭 확인해 보세요.'),
    ]),
    ch('세 집의 결정', '결정', '세 집의 [결정]', 'Three Decisions', SRC_STORY, [
        CL('재건축 단지, 지금 확인할 3가지', [dict(text='내 보유 기간과 집 수', right='6·10·20년', right_color='green'),
                                    dict(text='총회 자료의 분담금 추정액과 공사비', right='총회', right_color='orange'),
                                    dict(text='이주비·분담금 대출 금리와 만기', right='대출', right_color='red')],
           '정리하면 지금 확인할 건 세 가지예요. 내 보유 기간과 집 수, 총회 자료의 분담금, 그리고 대출 조건이에요.'),
        A(R('a korean man in his fifties at a kitchen table early in the morning writing on a small notepad'),
          '김 부장은 다음 날 아침 수첩을 폈어요. 보유 기간은 새 아파트가 다 지어지는 날까지 세거든요. 그때까지 한 채로 6년을 넘기면 김 부장도 감면을 받을 수 있어요.'),
        A(R('a korean grandmother sitting by a window in a modest apartment holding a cup of tea'),
          '박 할아버지는 할머니와 이야기한 끝에, 감면부터 신청하고 남은 부담금은 미뤄 뒀다가 나중에 집을 팔 때 정리하기로 했어요. "새 집에서 몇 년은 더 살아야지."'),
        A(R('a young korean couple unpacking moving boxes in a small rented apartment'),
          '정씨 부부는 조합원 자격이 넘어오는지부터 확인하고 다시 보기로 했어요. 파는 사람의 보유 기간과 거주 기간, 공동명의인지까지요. 도장은 그다음이에요.'),
    ]),
    ch('흔한 착각 4가지', '착각', '흔한 [착각] 4가지', 'Four Common Myths', SRC_LAW, [
        CL('재건축 돈, 흔한 착각', [dict(text='부담금이 곧 분담금이다', mark='x'), dict(text='이익 전체에 50%를 매긴다', mark='x'),
                              dict(text='분담금 0원이면 공짜다', mark='x'), dict(text='조합 생긴 뒤 사도 새 집을 받는다', mark='x')],
           '흔한 착각 네 가지예요. 부담금과 분담금은 다른 돈이에요. 50%는 맨 위 계단에만 붙어요. 분담금 0원은 대출이에요. 그리고 투기과열지구에선 조합이 생긴 뒤 사면 대부분 새 집을 못 받아요.'),
        TL('재건축 부담금이 정해지는 순서', [('1단계', '예정액 통지', 'orange'), ('2단계', '조합 의견 · 검토', 'navy'),
                                     ('3단계', '최종 금액 부과', 'red', True), ('4단계', '6개월 안에 납부', 'green')],
           '하나 더요. 부담금은 예정액이 통지돼도 바로 확정되는 게 아니에요. 조합이 의견을 내고 검토를 거쳐 최종 금액이 정해지고, 그때부터 6개월 안에 내요. 조합이 내고, 조합원에게 나눠 걷는 구조예요.'),
        A(R('a hand placing a receipt back into an envelope on a desk'),
          '그러니 예정액 뉴스만 보고 바로 집을 팔지는 마세요. 내 몫이 얼마인지, 감면을 받을 수 있는지부터 확인하는 게 먼저예요.'),
    ]),
    ch('마무리', '마무리', '도장은 [천천히]', 'Facts First', SRC_STORY, [
        A('an old korean apartment complex of five-story buildings with tall trees at sunrise, soft golden light, wide view, no signs, no text',
          '같은 동, 같은 평수라도 얼마나 오래, 몇 채를 가졌느냐에 따라 재건축 청구서가 세 배 넘게 달라져요. 그리고 분담금과 이자는 부담금보다 훨씬 클 수 있어요. 재건축은 새 집을 받는 일이지만, 공짜로 받는 일은 아니에요.'),
        Q('여러분의 선택', '여러분이 [김 부장]이라면?\n1. 다 지을 때까지 버틴다\n2. 지금 판다\n3. 더 큰 평수를 신청한다', '번호로 남겨 주세요',
          '여러분이 김 부장이라면 어떻게 하시겠어요? 1번 다 지을 때까지 버틴다, 2번 지금 판다, 3번 더 큰 평수를 신청한다. 번호로 남겨 주세요.'),
        A(R('a korean adult daughter sitting beside her elderly father at a dining table'),
          '재건축 단지에 사는 부모님이 계시다면 이 영상을 보내 주세요. 총회 전에 알면 몇천만 원이 달라질 수 있어요.'),
        dict(kind='title', title='다음 영상\n{매주 화·금 저녁 6시}', sub='구독하고 놓치지 마세요 · 도장찍기전에',
             voice='도장찍기전에는 매주 화요일과 금요일 저녁 6시에 새 영상으로 찾아옵니다. 도장은 천천히, 팩트는 먼저.'),
    ]),
]

meta = {
    'format': 'long', 'rate': '+30%', 'voice_style': 'M1', 'field': 'realestate', 'card_theme': 'dark',
    'script_version': 'v9 이야기형 (12/7 사장님이 주제 \'재건축\' 선택, 세 집 이야기·퀴즈 2개·반전 2개)',
    'privacy': 'private',
    'fact_check': (
        '2026-12-07 확인. [반포현대] 서초구가 조합에 예정액 179억 원 통지, 조합원 80명 단순 계산 1인당 2억2천만 원대(리얼캐스트 2026.11.26 · 한겨레 12.2), 동아 11.20은 2억2,400만 원 → 대본 \'약 2억 2천만 원\'. '
        '2021년 준공, 국토부가 준공인가 5개월 지난 날부터 5년 기준으로 안내 → 부과 기한 12월 30일(리얼캐스트·동아), 2029년 8월 해석은 국토부 불인정. 납부는 부과일부터 6개월 이내 → 내년 상반기(리얼캐스트). '
        '서울 예정액 통보 52곳(리얼캐스트·한겨레) vs 53곳(동아) → \'50곳이 넘는\'. 한강맨션 1인당 7억2,210만 원(동아, 예상) → \'7억 원대 계산\'. \'강남 첫\'은 inews24 제목 \'강남권 첫 재초환 부담금\'. '
        '[분담금] 공사비 평당 1,000만 원 넘는 수준, 개포주공6단지 전용53㎡ → 84㎡ 7억 안팎·100㎡ 이상 10억 넘음(더퍼블릭 2026.1.14 정비업계) → 대본은 단지명 없이 \'강남의 한 재건축 단지\'. '
        '공사비 검증 요청 제도는 도정법상 존재(세부 요건 숫자 안 씀). 추가 분담금은 관리처분계획 변경·총회 의결로 확정(판례, 네이트 7/3 보도). '
        '[부담금 계산] 법제처 생활법령: 1인당 평균이익 8천만 이하 면제, 8천~1억3천 10%, 1억3천~1억8천 500만+20%, 1억8천~2억3천 1,500만+30%, 2억3천~2억8천 3,000만+40%, 2억8천 초과 5,000만+50%. '
        '가정 2억 → 1,500만 + (2억-1억8천)×30% = 2,100만 원. 부과개시 = 최초 조합설립인가일, 종료 = 준공인가일(법 제8조). '
        '[감면] 2024.3.27 시행 개정법, 입법예고(2024.2.1 국토부·뉴시스): 1세대1주택 6~10년 미만 10~40%, 10~15년 50%, 15~20년 60%, 20년 이상 70% → 대본은 6년부터·10년 50%·20년 70%만(7~9년 세부율 미확인이라 안 씀). '
        '27년 → 70% → 2,100만×0.3 = 630만 원, 2,100/630 = 3.33배 → \'세 배 넘게\'. 보유기간은 취득일~부과종료시점(준공)까지(로톡 변호사 글·입법예고) → 김 부장 \'다 지을 때까지 한 채로 6년\' 장면. '
        '60세 이상 1세대1주택 담보 제공 시 주택 처분까지 납부유예, 양도·상속·요건 미충족 시 취소·이자 가산(입법예고) → \'사정에 따라 이자\'. '
        '[지위양도] 투기과열지구 재건축 조합설립인가 후 조합원 지위 양도 제한(도정법 39조), 예외 1세대1주택 10년 보유·5년 거주, 상속·이혼, 사업 지연(쇼츠 92 사실 확인과 동일), '
        '대법원 2025.8.14 공동명의는 모든 공유자가 요건 충족(다음·법률신문 보도), 서울 양도 제한 128곳 = 재건축 79·재개발 49(뉴데일리 2026.7.21). 매수 후 조합원 미인정 → 현금청산 가능(로톡). '
        '[이자] 노량진 한 단지 추가 이주비 대출 최대 연 7%(머니투데이, 쇼츠 119 사실 확인). 1억×7%×5년 = 3,500만 원 단순 계산(가정). '
        '[리모델링] 동의율 75→70%, 2027.1.1 이후 허가 신청분부터(국토부 2026.11.17, 쇼츠 104). 리모델링은 주택법 사업이라 재초환 대상 아님. '
        '[가정] 단지·세 집·1인당 초과이익 2억은 모두 가정(인트로에서 밝힘).'),
    'thumbnail': {'style': 'v8', 'scene_prompt': OLD_COMPLEX,
                  'lines': ['"같은 아파트인데"', '부담금 {3배} 차이'], 'tag': '재건축 부담금 첫 고지'},
    'thumbnail_b': {'style': 'v8', 'scene_prompt': 'a large apartment construction site with tall tower cranes at sunset, wide view, no people, no signs, no text',
                    'lines': ['"재건축 끝났는데"', '억대 {청구서}?'], 'tag': '20년 만에 처음'},
    'upload': {
        'title': '재건축 부담금 2026 첫 고지, 같은 아파트인데 이웃은 630만 원 나는 2,100만 원 (재초환 계산·감면·분담금·조합원 지위)',
        'hook': ('같은 동, 같은 평수, 둘 다 집은 한 채. 그런데 재건축 부담금은 세 배 넘게 차이 납니다.\n'
                 '강남에서 처음으로 1인당 평균 2억 원대 예정액이 통지된 지금, 세 집 이야기로 재건축하면 나가는 돈 세 가지를 정리했습니다(인물·금액은 가정).'),
        'covers': ['같은 동 세 집 — 누가 부담금을 더 낼까',
                   '20년 만의 첫 청구서 — 반포현대 179억 원',
                   '재건축하면 나가는 돈 3가지 — 분담금·부담금·이자',
                   '분담금이 불어난 이유 — 공사비 평당 1천만 원',
                   '부담금은 계단으로 — 8천만 원 면제, 5천만 원씩 10%',
                   '27년의 반전 — 한 채 오래 가지면 최대 70% 감면, 60세 이상 납부유예',
                   '정씨 부부의 계약서 — 조합 생긴 뒤 사면 새 집 못 받는다',
                   '분담금 0원의 함정 — 이자만 수천만 원',
                   '옆 단지는 리모델링 — 동의율 70%',
                   '세 집의 결정',
                   '흔한 착각 4가지'],
        'as_of': '2026년 12월 7일 기준 (재건축초과이익 환수에 관한 법률 · 언론 보도)',
        'sources': ['재건축초과이익 환수에 관한 법률(2024.3.27 개정 시행) · 법제처 찾기쉬운 생활법령 「재건축부담금」',
                    '국토교통부 재건축초과이익 환수법 하위법령 입법예고(2024.2.1) · 리모델링 동의율 완화(2026.11.17)',
                    '도시 및 주거환경정비법 제39조 · 대법원 판결(2025.8.14)',
                    '리얼캐스트(2026.11.26) · 한겨레(12.2) · 동아일보(11.20) · 더퍼블릭(1.14) · 뉴데일리(7.21) · 머니투데이 보도'],
        'comment_question': '여러분이 김 부장이라면? 1. 다 지을 때까지 버틴다 2. 지금 판다 3. 더 큰 평수를 신청한다 — 번호로 남겨 주세요.',
        'hashtags': ['#재건축', '#재건축부담금', '#재초환', '#재건축초과이익환수', '#재건축분담금', '#분담금', '#조합원지위양도',
                     '#투기과열지구', '#리모델링', '#반포현대', '#1주택자', '#부동산세금', '#부동산정책', '#5060', '#재테크'],
        'tags': ['재건축 부담금', '재건축 부담금 계산', '재초환', '재건축초과이익환수제', '재초환 부담금', '재건축 부담금 감면',
                 '재건축 부담금 1주택 감면', '재건축 부담금 납부유예', '반포현대 재건축 부담금', '재건축 분담금', '분담금 폭탄',
                 '재건축 공사비', '조합원 지위양도', '조합원 지위양도 예외', '투기과열지구 재건축', '재건축 현금청산', '이주비 대출',
                 '분담금 대출', '아파트 리모델링 동의율', '리모델링 재건축 차이', '재건축 2026', '5060 재테크', '도장찍기전에'],
        'publish_slot': '18:00 KST'},
    'chapters': chapters,
}
json.dump(meta, open(os.path.join(OUT, 'meta.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump(sorted(set(REUSED)), open(os.path.join(OUT, '_reused_prompts.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
scenes = [s for c in chapters for s in c['scenes']]
chars = sum(len(s['voice']) for s in scenes)
arts = [s['image_prompt'] for s in scenes if s['kind'] == 'art']
print(f'chapters {len(chapters)} scenes {len(scenes)} art {len(arts)} (새 그림 {len(set(arts) - set(REUSED))}) chars {chars} (~{chars/8.1/60:.1f}분 @8.1자/초)')
print('title len', len(meta['upload']['title']))
