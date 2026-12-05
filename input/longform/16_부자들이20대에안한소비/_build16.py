import json, os, sys
sys.stdout.reconfigure(encoding='utf-8')
OUT = r'C:\shorts_auto\input\longform\16_부자들이20대에안한소비'
os.makedirs(OUT, exist_ok=True)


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


def TL(h, pts, v):
    out = []
    for p in pts:
        d = dict(date=p[0], label=p[1], color=p[2])
        if len(p) > 3 and p[3]:
            d['active'] = True
        out.append(d)
    return dict(kind='timeline', heading=h, points=out, voice=v)


def CL(h, items, v):
    return dict(kind='checklist', heading=h, items=items, voice=v)


def ch(title, tag, art_title, en, source, scenes):
    return dict(title=title, tag=tag, art_title=art_title, art_en=en, source=source, scenes=scenes)




SRC_KB = '출처: KB금융지주 경영연구소 「2025 한국 부자 보고서」 · 토머스 스탠리 「옆집 백만장자」(1996)'
SRC_STORY = '출처: 인물과 금액은 이해를 돕는 가정 · 투자 권유 아님'
SRC_CARD = '출처: 여신금융협회 카드사 리볼빙 금리 공시(2026년 1월)'
MINSU_SAVE = 'a young korean man in his mid twenties in a simple shirt setting up an automatic transfer on a laptop at a small desk by the window, seen from the side, morning light, screen facing away'
CHART = 'a small green sapling growing out of a pile of gold coins on a wooden table, soft morning light, shallow depth of field'
chapters = [
    ch('인트로', '첫 월급', '첫 월급 [300만 원]', 'The First Paycheck', SRC_STORY, [
        A('two young korean men in their mid twenties in office clothes walking out of a modern office building together at sunset, seen from behind',
          '스물다섯 살 민수와 지훈은 같은 날 같은 회사에 들어갔어요. 첫 월급도 똑같이 300만 원이었죠.'),
        A('a young korean man in his twenties smiling at a new shiny car in a bright car dealership showroom, seen from the side',
          '그런데 30년 뒤, 한 사람은 통장에 4억 원 넘게 모았고, 한 사람은 거의 남은 게 없었어요. 월급은 끝까지 비슷했는데요.'),
        Q('퀴즈', '같은 월급 · 같은 회사 · 같은 나이\n30년 뒤 [4억 원] 차이를 만든 건?\n① 투자 실력  ② 소비 습관  ③ 운', '3초 드릴게요',
          '퀴즈예요. 30년 뒤 4억 원 차이를 만든 건 무엇일까요? 투자 실력, 소비 습관, 운. 3초 드릴게요.'),
        A('an older korean couple in their sixties sitting on a sofa looking at an old photo album together, warm evening light, photos blurred',
          '정답은 2번, 소비 습관이에요. 오늘은 부자들이 젊을 때 하지 않은 소비 다섯 가지를 두 사람 이야기로 볼게요. 20대 자녀를 둔 분이라면 끝까지 보시고 꼭 보내 주세요.'),
        Q('오늘 영상의 기준', '민수·지훈과 금액은 [이해를 돕는 가정]\n수익률은 연 5% 가정 · 세금 제외\n특정 상품 권유가 아닙니다', 'KB 한국 부자 보고서 · 옆집 백만장자',
          '두 사람과 금액은 이해를 돕기 위해 만든 가정이에요. 수익률은 연 5%로 가정했고 세금은 빼고 계산했어요. 특정 상품을 권하는 영상은 아닙니다.'),
        A('five small wooden blocks lined up in a row on a dark table, each slightly different height, soft side light',
          '순서는 이래요. 새 차, 보여 주는 소비, 미래 월급 당겨 쓰기, 남으면 저축, 돈 공부. 중간에 퀴즈가 하나 더 있고, 마지막에 30년 뒤 두 사람을 보여 드릴게요.'),
    ]),
    ch('부자는 어떻게 부자가 됐나', '부자', '부자는 [어떻게]', 'How They Got Rich', SRC_KB, [
        N('한국 부자 (금융자산 10억 원 이상)', 47.6, '만 명', '2025년 · 15년 전 13만 명', 'KB 2025 한국 부자 보고서', 'navy',
          '우리나라에서 금융자산이 10억 원 넘는 부자는 47만 6천 명이에요. 15년 전에는 13만 명이었어요.'),
        A('a tall glass office tower in seoul reflecting the evening sky, seen from below, no signs',
          '재밌는 건 부자들 스스로 생각하는 부자의 기준이에요. 15년 동안 꾸준히 100억 원 정도였대요. 이미 부자인 사람들도 아직 멀었다고 느끼는 거죠.'),
        A('a wide view of a seoul business district at golden hour with office workers crossing a street, seen from a distance',
          '눈여겨볼 건 돈을 모은 방법이 바뀌었다는 거예요. 예전엔 부동산과 상속이 중심이었는데, 이제는 사업소득, 근로소득, 금융투자로 옮겨 가고 있어요. 월급쟁이에게도 길이 열린 거죠.'),
        A('a quiet american suburban street with modest houses and a used pickup truck in a driveway, soft afternoon light, no people',
          '미국에서 백만장자 수천 명을 조사한 유명한 책, 「옆집 백만장자」가 있어요. 저자들은 처음에 고급 주택가에서 부자를 찾았는데, 거기 사는 사람들은 의외로 모은 돈이 많지 않았대요.'),
        A('an older man in a plain jacket reading a newspaper on a park bench, seen from the side, soft morning light, newspaper blurred',
          '진짜 부자들은 평범한 동네에 살면서 검소하게 지냈어요. 책의 결론은 한 줄이에요. 부는 쓰는 게 아니라 모으는 것이다.'),
    ]),
    ch('습관 1: 첫 차는 새 차로', '습관 1', '첫 차는 [새 차]?', 'Habit 1: The New Car', SRC_KB, [
        A('a young korean man in his twenties signing papers at a car dealership desk with a salesperson, both seen from the side, papers blurred, bright light',
          '첫 번째 습관이에요. 지훈은 입사 석 달 만에 새 차를 샀어요. 할부로요. 매달 50만 원씩 나가요.'),
        A(MINSU_SAVE,
          '민수는 출퇴근을 대중교통으로 했어요. 그리고 같은 50만 원을 매달 자동으로 모으기 시작했죠.'),
        CMP('같은 월 50만 원, 5년 동안 (가정)', ('지훈 · 새 차 할부', ['50만 원 × 60개월', '= 3,000만 원 냄', '남는 것: 5년 된 [차]'], 'red'),
            ('민수 · 매달 저축', ['50만 원 × 60개월', '= 3,000만 원 모음', '남는 것: {통장} + 이자'], 'green'),
            '5년만 놓고 봐도 그래요. 두 사람 다 3천만 원을 냈는데, 지훈에게는 5년 된 차가, 민수에게는 3천만 원과 이자가 남아요.'),
        A('a modest older sedan parked on a quiet residential street, clean and well kept, soft afternoon light, no people, no plates',
          '「옆집 백만장자」에 나온 부자들도 비슷했어요. 새 차를 자주 바꾸기보다 중고차를 사서 오래 탔어요. 차는 사는 순간부터 값이 떨어지는 물건이니까요.'),
        A('a young korean man in his twenties sitting alone in the driver seat of a car at night, looking tired, dashboard lights, seen from the side',
          '지훈도 처음엔 행복했어요. 그런데 할부가 끝날 즈음엔 차가 낡았고, 또 새 차가 갖고 싶어졌죠.'),
    ]),
    ch('월 50만 원의 힘', '50만 원', '월 50만 원이 [30년]', 'The Power of 500K a Month', SRC_STORY, [
        Q('퀴즈', '매달 50만 원 · 연 5% · 30년\n얼마가 될까요?\n① 1억 8천  ② 2억 5천  ③ [4억 넘게]', '3초 드릴게요',
          '두 번째 퀴즈예요. 매달 50만 원을 연 5%로 30년 모으면 얼마가 될까요? 3초 드릴게요.'),
        A('a snowball rolling down a gentle snowy hill growing larger, soft winter light, no people',
          '힌트는 눈덩이예요. 이자에 또 이자가 붙으면, 처음엔 작아도 시간이 갈수록 굴러가는 속도가 빨라져요.'),
        N('25살부터 매달 50만 원 (연 5% 가정)', 4.2, '억 원', '30년 뒤 · 낸 돈은 1억 8천만 원', '(예시 계산 · 세금 제외)', 'green',
          '정답은 3번, 약 4억 2천만 원이에요. 실제로 낸 돈은 1억 8천만 원인데, 나머지 2억 4천은 시간이 불려 준 거예요.'),
        C('시작이 10년 늦으면 (매달 50만 원 · 연 5% 가정)', [('25살 시작 · 30년', '약 {4.2억 원}', 'green'),
                                                  ('35살 시작 · 20년', '약 2.1억 원', 'orange'),
                                                  ('45살 시작 · 10년', '약 [0.8억 원]', 'red')],
          '시작이 10년 늦으면 절반으로 줄어요. 35살에 시작하면 약 2억 1천, 45살이면 8천만 원 정도예요. 그래서 20대의 50만 원이 가장 비싼 50만 원이에요.'),
        C('25살부터 30년, 매달 넣는 돈에 따라 (연 5% 가정)', [('매달 20만 원', '약 1.7억 원', 'navy'),
                                                    ('매달 50만 원', '약 {4.2억 원}', 'green'),
                                                    ('매달 100만 원', '약 8.3억 원', 'green')],
          '여러분 자녀라면 얼마로 시작할 수 있을까요? 매달 20만 원이면 약 1억 7천, 100만 원이면 8억 넘게 돼요. 금액보다 30년이라는 시간이 더 큰 일을 해요.'),
        A(CHART,
          '부자들이 젊을 때 차에 돈을 안 쓴 이유가 여기 있어요. 차값이 아까워서가 아니라, 그 돈이 30년 동안 할 일을 알았던 거예요.'),
    ]),
    ch('습관 2: 보여 주는 소비', '습관 2', '보여 주는 [소비]', 'Habit 2: Showing Off', SRC_KB, [
        A('a young korean man in his twenties taking a photo of a luxury shopping bag with his smartphone in a cafe, screen facing away, seen from the side',
          '두 번째 습관이에요. 지훈은 첫 보너스로 명품 지갑을 샀어요. SNS에 올리니 좋아요가 백 개 넘게 달렸죠.'),
        A('a quiet modest korean studio apartment interior with a small desk and a plant by the window, soft daylight, no people',
          '민수는 회사 근처 작은 원룸에 살았어요. 친구들은 "그 월급에 왜 그렇게 사냐"고 했대요.'),
        A('a wide view of a luxury residential area with large villas and expensive cars at dusk, no people, no signs',
          '아까 그 책의 발견을 떠올려 보세요. 비싼 동네에서 비싼 차를 타는 사람들이 실제로는 모은 돈이 적었어요. 버는 만큼 보여 주는 데 썼기 때문이에요.'),
        A('a young korean man in his twenties looking at his reflection in a shop window at night, thoughtful, city lights, seen from the side',
          '보여 주는 소비는 끝이 없어요. 남이 보는 기준은 계속 올라가니까요. 부자들은 남의 눈보다 내 통장을 먼저 봤어요.'),
        A('a young korean man in his twenties scrolling a smartphone on a sofa at night, face lit by the screen, screen facing away, seen from the side',
          '요즘은 더 어려워요. 휴대폰만 열면 남의 여행, 남의 차, 남의 집이 보이니까요. 민수는 비교가 시작되면 앱을 끄고, 갖고 싶은 건 한 달 뒤에 다시 생각했대요.'),
    ]),
    ch('습관 3: 미래 월급 당겨 쓰기', '습관 3', '미래 월급 [당겨 쓰기]', 'Habit 3: Borrowing From Tomorrow', SRC_CARD, [
        A('a credit card lying on a wooden table next to a smartphone with a dark screen, warm lamp light, no text, no logos',
          '세 번째 습관이에요. 어느 달 지훈은 카드값이 모자랐어요. 카드사 앱에 "이번 달은 일부만 내세요"라는 버튼이 있었죠. 리볼빙이에요.'),
        N('카드 리볼빙 금리 (카드사 평균)', 15, '~18%', '연 이자율 · 2026년 1월 공시', '신용점수 낮으면 20% 가까이', 'red',
          '리볼빙 이자는 1년에 15에서 18% 정도예요. 신용점수가 낮으면 20%에 가까워져요. 은행 예금 이자의 몇 배죠.'),
        N('300만 원을 1년 리볼빙하면 (단순 계산)', 45, '~54만 원', '1년 이자', '(예시 계산 · 금리 15~18% 가정)', 'red',
          '300만 원을 1년 동안 미루면 이자만 45만에서 54만 원이에요. 한 달 월급의 6분의 1 가까이가 이자로 사라져요.'),
        A('a young korean man in his twenties sitting on the floor of a small apartment at night looking at his phone with worry, seen from the side, screen facing away',
          '무서운 건 한 번 쓰면 다음 달 월급이 이미 줄어 있다는 거예요. 그래서 또 미루게 되죠. 부자들은 이 첫 단추를 아예 안 끼웠어요.'),
    ]),
    ch('습관 4: 남으면 저축한다', '습관 4', '남으면 [저축]?', 'Habit 4: Saving What Is Left', SRC_KB, [
        A('a wallet with only a few coins left on a table at the end of the month, a calendar blurred behind, dim light, no text',
          '네 번째 습관이에요. 지훈은 "남으면 저축하자"였어요. 그런데 이상하게 월말엔 늘 남는 게 없었죠.'),
        A(MINSU_SAVE.replace('setting up an automatic transfer on a laptop', 'checking a savings account on a laptop').replace('morning light', 'evening lamp light'),
          '민수는 순서를 거꾸로 했어요. 월급날 아침에 50만 원이 먼저 빠져나가게 자동이체를 걸어 두고, 남은 돈으로 한 달을 살았어요.'),
        A('a small glass jar with a few coins on a windowsill, morning light, shallow depth of field',
          '처음부터 50만 원이 어렵다면 10만 원도 괜찮아요. 금액보다 중요한 건 월급날 먼저 빠져나가는 순서예요. 익숙해지면 조금씩 늘리면 돼요.'),
        C('한국 부자들이 꼽은 부를 쌓은 비결 (일부)', [('꾸준히 저축하고 투자하는 습관', '12.8%', 'green'),
                                            ('명확한 투자 원칙과 기준', '11.8%', 'navy'),
                                            ('부의 원천 변화', '사업·근로소득·금융투자로', 'orange')],
          '한국 부자 보고서에서도 부자들이 꼽은 비결 중 하나가 꾸준히 저축하고 투자하는 습관이었어요. 특별한 비법이 아니라 습관이에요.'),
    ]),
    ch('습관 5: 돈 공부에 쓰는 돈', '습관 5', '돈 공부는 [아끼지 않는다]', 'Habit 5: Learning About Money', SRC_KB, [
        A('a young korean man in his twenties reading a book about money at a library table, warm light, book cover blurred, seen from the side',
          '마지막 다섯 번째예요. 민수가 아끼지 않은 게 하나 있었어요. 돈 공부였어요. 책을 사고, 세금과 연금 제도를 찾아봤죠.'),
        N('한국 부자가 미래의 부자에게 주는 조언 1위', 15.0, '%', '"지속적인 금융 지식 습득"', 'KB 2025 한국 부자 보고서', 'navy',
          '한국 부자들이 미래의 부자에게 주는 조언 1위도 바로 이거예요. 꾸준히 금융 지식을 쌓으라는 거죠.'),
        A('a young korean woman and man in their twenties discussing at a cafe table with a notebook, seen from the side, notebook blurred, warm light',
          '연금저축 세액공제, 청년 대상 제도, 전세 계약 주의점 같은 걸 아는 것만으로도 한 해에 몇십만 원이 달라져요. 모르면 그냥 지나가는 돈이에요.'),
        N('연금저축에 1년 600만 원 넣으면 (총급여 5,500만 원 이하)', 99, '만 원', '다음 해 돌려받는 세금 (16.5%)', '(예시 계산 · 세법 기준)', 'green',
          '예를 들어 연봉 3,600만 원인 민수가 연금저축에 1년 600만 원을 넣으면, 다음 해 연말정산에서 99만 원을 돌려받아요. 아는 사람만 받는 돈이에요.'),
    ]),
    ch('민수의 비밀 노트', '노트', '민수의 [비밀 노트]', 'Minsu\'s Notebook', SRC_STORY, [
        A('an open notebook with a pen on a wooden desk by a window, soft morning light, pages blurred',
          '민수에게는 첫 월급날 적어 둔 노트가 있었어요. 거기엔 딱 세 줄이 있었대요.'),
        CL('민수의 세 가지 규칙 (이야기 속 예시)', [dict(text='월급날 아침, 먼저 저축한다'), dict(text='큰 물건은 한 달 기다렸다 산다'),
                                          dict(text='1년에 한 번, 내 순자산을 적어 본다')],
           '첫째, 월급날 아침 먼저 저축한다. 둘째, 큰 물건은 한 달 기다렸다 산다. 셋째, 1년에 한 번 내가 가진 것과 빚을 적어 본다.'),
        A('a calendar page on a wall with one day circled, soft light, numbers blurred',
          '한 달을 기다리면 신기하게도 갖고 싶던 것의 절반은 더 이상 갖고 싶지 않대요. 그렇게 아낀 돈도 노트에 적어 뒀어요.'),
    ]),
    ch('반전: 민수도 쓸 땐 쓴다', '반전', '민수도 [쓸 땐 쓴다]', 'The Twist', SRC_STORY, [
        A('a young korean couple in their twenties laughing together at a small restaurant, warm light, seen from the side',
          '그럼 민수는 30년 동안 아무것도 안 쓰고 살았을까요? 아니에요. 여행도 가고, 맛있는 것도 먹었어요.'),
        CMP('같은 300만 원, 순서만 다르게 (가정)', ('지훈의 순서', ['월급 → 쓰기', '→ 남으면 저축', '대부분 [0원]'], 'red'),
            ('민수의 순서', ['월급 → 먼저 저축 50만', '→ 남은 250만으로 생활', '매달 {50만 원}씩 쌓임'], 'green'),
            '차이는 순서예요. 지훈은 쓰고 남으면 모았고, 민수는 먼저 모으고 남은 걸로 즐겼어요. 부자들은 짠돌이가 아니라 순서를 지킨 사람들이에요.'),
    ]),
    ch('30년 뒤', '30년 뒤', '30년 뒤 [두 사람]', 'Thirty Years Later', SRC_STORY, [
        A('a man in his fifties standing on a balcony of a modest apartment at sunrise holding a cup of coffee, calm expression, seen from the side',
          '30년 뒤, 쉰다섯 살이 된 민수는 4억 원이 넘는 돈을 모았어요. 은퇴를 앞두고 선택지가 많아졌죠.'),
        A('a man in his fifties sitting alone at a kitchen table at night with bills spread out, papers blurred, dim lamp light, seen from the side',
          '지훈은 차를 다섯 번 바꿨고, 남은 건 거의 없었어요. 월급은 민수와 거의 같았는데요.'),
        A('a man in his fifties looking at an old photo of himself as a young man in his twenties, warm lamp light, photo blurred, seen from the side',
          '지훈은 이렇게 말했대요. "20대로 돌아간다면 차는 그대로 타고, 그 할부금만 모았을 거야." 큰 후회는 언제나 작은 습관에서 시작돼요.'),
        CMP('쉰다섯 살의 두 사람 (가정)', ('지훈', ['새 차 다섯 번', '리볼빙 이자', '모은 돈 거의 [0원]'], 'red'),
            ('민수', ['차는 오래', '월급날 먼저 저축', '모은 돈 {약 4.2억}'], 'green'),
            '두 사람을 가른 건 큰 결정이 아니었어요. 20대에 만든 작은 습관 다섯 개였죠.'),
    ]),
    ch('부모가 해 줄 수 있는 것', '부모', '부모가 [해 줄 수 있는 것]', 'What Parents Can Do', SRC_STORY, [
        A('an older korean father and his son in his twenties talking at a kitchen table, warm evening light, seen from the side',
          '20대 자녀를 둔 분이라면 할 수 있는 게 있어요. 첫 월급 받기 전에 이 영상을 보내 주세요. 잔소리보다 숫자가 먼저 닿아요.'),
        A('an old black and white style photo of a young couple in the 1980s standing in front of a small house, slightly faded, photo on a table',
          '부모님 세대는 은행 이자만으로도 돈이 불던 때가 있었죠. 지금 20대는 그때보다 훨씬 어렵게 출발해요. 그래서 더더욱, 시간을 내 편으로 만드는 습관이 필요해요.'),
        A('an older korean mother helping her daughter in her twenties set up something on a smartphone at a table, screen facing away, warm light',
          '그리고 첫 월급날, 자동이체 하나만 같이 걸어 주세요. 금액은 작아도 돼요. 먼저 빠져나가는 순서를 만드는 게 핵심이에요.'),
        A('a smartphone lying on a wooden table next to a cup of tea, screen dark, warm morning light',
          '카드 리볼빙이 걸려 있는지도 같이 확인해 보세요. 카드사 앱에서 확인하고 해지할 수 있어요.'),
    ]),
    ch('흔한 착각', '착각', '흔한 [착각] 4가지', 'Four Common Myths', SRC_KB, [
        CL('돈 습관에 대한 흔한 착각', [dict(text='부자는 무조건 짠돌이다', mark='x'), dict(text='월 50만 원으론 아무것도 안 된다', mark='x'),
                                   dict(text='20대엔 일단 즐기고 나중에 모으면 된다', mark='x'), dict(text='돈 공부는 돈이 생긴 다음에 한다', mark='x')],
           '마지막으로 흔한 착각 네 가지예요.'),
        A(CHART.replace('small green sapling', 'tall young tree'),
          '부자는 짠돌이가 아니라 순서를 지킨 사람이에요. 그리고 50만 원도 30년이면 4억이 돼요. 10년 늦게 시작하면 그 절반이고요.'),
        A('an open notebook with a pen on a wooden desk by a window, soft morning light, pages blurred',
          '돈 공부도 마찬가지예요. 돈이 생긴 다음이 아니라, 돈을 모으기 전에 해야 해요.'),
    ]),
    ch('마무리', '마무리', '도장은 [천천히]', 'Facts First', SRC_KB, [
        CL('부자들이 20대에 안 한 소비 5가지', [dict(text='첫 차를 새 차 할부로', right='오래 타기', right_color='green'),
                                         dict(text='남에게 보여 주는 소비', right='내 통장 먼저', right_color='green'),
                                         dict(text='리볼빙·할부로 미래 월급 당겨 쓰기', right='연 15~18%', right_color='red'),
                                         dict(text='남으면 저축', right='먼저 저축', right_color='orange'),
                                         dict(text='돈 공부를 미루기', right='조언 1위', right_color='navy')],
           '정리할게요. 새 차 할부, 보여 주는 소비, 미래 월급 당겨 쓰기, 남으면 저축, 그리고 돈 공부 미루기. 부자들이 20대에 하지 않은 다섯 가지예요.'),
        A('a young korean man in his twenties walking confidently on a city street in the morning, seen from behind, soft golden light',
          '이 중 하나만 바꿔도 30년 뒤가 달라져요. 오늘 할 수 있는 건 월급날 자동이체 하나예요.'),
        A('an older korean couple in their sixties smiling together on a park bench, warm afternoon light, seen from the side',
          '여러분은 다섯 가지 중 몇 번이 가장 어려우세요? 번호 하나만 댓글로 남겨 주세요.'),
        A('a young korean woman in her twenties reading a message on her smartphone on a subway, smiling slightly, screen facing away, seen from the side',
          '사회생활을 시작하는 자녀나 조카가 있다면 이 영상을 꼭 보내 주세요. 첫 월급 전에 보면 30년이 달라져요.'),
        dict(kind='title', title='다음 영상\n{매주 화·금 저녁 6시}', sub='구독하고 놓치지 마세요 · 도장찍기전에',
             voice='도장찍기전에는 매주 화요일과 금요일 저녁 6시에 새 영상으로 찾아옵니다. 도장은 천천히, 팩트는 먼저.'),
    ]),
]

meta = {
    'format': 'long', 'rate': '+30%', 'voice_style': 'M1', 'field': 'money', 'card_theme': 'dark',
    'script_version': 'v9 이야기형 (12/5 사장님 "4번 주제로 하자" — 20대·자기계발, 부모가 자녀에게 보내는 각도, 민수·지훈 이야기)',
    'privacy': 'private',
    'fact_check': (
        '2026-12-05 확인. [KB 2025 한국 부자 보고서](2025.12 발간, 금융자산 10억 이상): 부자 47.6만 명(2011년 13만 명, 연 9.7% 증가), 총금융자산 3,066조, '
        '부 축적 원천이 부동산·상속 중심 → 사업소득·근로소득·금융투자로 이동, 미래의 부자에게 주는 조언 1순위 \'지속적인 금융지식 습득\' 15.0%, '
        '부 축적 노하우 \'꾸준히 저축하고 투자하는 습관\' 12.8%·\'명확한 투자 원칙과 기준 설정\' 11.8%(더페어·파이낸셜신문·이로운넷 보도, kbthink 요약본). '
        '[옆집 백만장자] Stanley & Danko 1996 — 고급 주택가 설문에서 부가 많지 않음을 발견, 백만장자 다수가 검소·중고차를 사서 오래 탐, 중산층 동네 거주, \'부는 축적한 것\'(위키피디아·출판사 소개·econlib). 비율 수치는 확인 못 해 쓰지 않음. '
        '[리볼빙] 2026년 1월 여신금융협회 공시 카드사 평균 15.18~18.45%(KB국민카드 안내), 신용 700점 이하 19.7~19.9%(2026.9 보도). 300만×15~18% = 45~54만(단순 계산). '
        '[계산] 월 50만, 연 5%(월 복리), 30년: 50만×((1+0.05/12)^360−1)/(0.05/12) ≈ 4.16억(낸 돈 1.8억), 20년 ≈ 2.06억, 10년 ≈ 0.78억. 세금 제외. '
        '[연금저축] 세액공제 대상 연 600만(IRP 합산 900만), 총급여 5,500만 이하 16.5% → 600만×16.5%=99만(롱폼 11 fact_check와 동일). 월급 300만×12=3,600만으로 가정. 복리 20만→1.66억·100만→8.32억(같은 식). '
        '[인물] 민수·지훈·월급 300만·차 할부 월 50만은 가정(실존 인물 아님). 상품 권유 없음.'),
    'thumbnail': {'style': 'v8', 'scene_prompt': 'two young korean men in their mid twenties in office clothes walking out of a modern office building together at sunset, seen from behind',
                  'lines': ['"첫 월급 300만 원"', '30년 뒤 {4억} 차이'], 'tag': '부자들이 20대에 안 한 것', 'line2_color': 'white'},
    'thumbnail_b': {'style': 'v8', 'scene_prompt': 'a young korean man in his twenties smiling at a new shiny car in a bright car dealership showroom, seen from the side',
                    'lines': ['"부자들이 20대에"', '절대 안 한 소비 5가지'], 'tag': '첫 월급 전에 꼭'},
    'upload': {
        'title': '부자들이 20대에 절대 안 한 소비 습관 5가지 (첫 월급 300만 원, 30년 뒤 4억 차이)',
        'hook': ('같은 회사, 같은 월급 300만 원. 30년 뒤 한 사람은 4억 원 넘게 모았고, 한 사람은 거의 남은 게 없었습니다.\n'
                 '차이를 만든 건 투자 실력이 아니라 20대의 소비 습관 다섯 가지였습니다. 20대 자녀에게 첫 월급 전에 보내 주세요(인물·금액은 가정).'),
        'covers': ['같은 월급, 30년 뒤 4억 차이 — 무엇이 갈랐나',
                   '한국 부자 47만 6천 명은 어떻게 부자가 됐나',
                   '습관 1: 첫 차는 새 차 할부로',
                   '월 50만 원의 힘 — 10년 늦으면 절반',
                   '습관 2: 남에게 보여 주는 소비',
                   '습관 3: 리볼빙으로 미래 월급 당겨 쓰기 — 연 15~18%',
                   '습관 4: 남으면 저축한다',
                   '습관 5: 돈 공부를 미룬다 — 부자들의 조언 1위',
                   '반전: 부자는 짠돌이가 아니라 순서를 지킨 사람',
                   '부모가 20대 자녀에게 해 줄 수 있는 것',
                   '흔한 착각 4가지'],
        'as_of': 'KB금융 「2025 한국 부자 보고서」·여신금융협회 공시(2026년 1월) 기준, 인물·금액은 가정',
        'sources': ['KB금융지주 경영연구소 「2025 한국 부자 보고서」(2025.12)',
                    '토머스 J. 스탠리·윌리엄 D. 단코 「옆집 백만장자(The Millionaire Next Door)」(1996)',
                    '여신금융협회 카드사 리볼빙(일부결제금액이월약정) 금리 공시(2026년 1월)'],
        'comment_question': '다섯 가지 중 몇 번이 가장 어려우세요? 번호 하나만 댓글로 남겨 주세요.',
        'hashtags': ['#부자습관', '#소비습관', '#사회초년생', '#첫월급', '#20대재테크', '#돈모으는법', '#저축', '#자동이체',
                     '#리볼빙', '#자기계발', '#재테크', '#부자', '#복리', '#5060', '#자녀교육', '#돈공부'],
        'tags': ['부자 습관', '부자들의 소비 습관', '20대 재테크', '사회초년생 재테크', '첫 월급 관리', '첫 월급 저축', '돈 모으는 법', '월 50만원 저축',
                 '복리 계산', '30년 저축', '리볼빙 이자', '리볼빙 해지', '선저축 후지출', '자동이체 저축', '옆집 백만장자', '한국 부자 보고서',
                 'KB 부자 보고서 2025', '자기계발', '돈 공부', '자녀 경제 교육', '도장찍기전에'],
        'publish_slot': '18:00 KST'},
    'chapters': chapters,
}
json.dump(meta, open(os.path.join(OUT, 'meta.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
scenes = [s for c in chapters for s in c['scenes']]
chars = sum(len(s['voice']) for s in scenes)
arts = sum(1 for s in scenes if s['kind'] == 'art')
print(f'chapters {len(chapters)} scenes {len(scenes)} art {arts} chars {chars} (~{chars/8.1/60:.1f}분 @8.1자/초)')
