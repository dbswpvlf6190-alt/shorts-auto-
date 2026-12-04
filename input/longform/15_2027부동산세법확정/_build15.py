import json, os, sys
sys.stdout.reconfigure(encoding='utf-8')
OUT = r'C:\shorts_auto\input\longform\15_2027부동산세법확정'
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




SRC_NA = '출처: 국회 본회의 의결(2026.12.2) · 이투데이 · 국세신문 · 파이낸셜뉴스 · 세정일보 보도'
chapters = [
    ch('인트로', '확정', '국회 [통과]', 'Now It Is Law', SRC_NA, [
        A('the korean national assembly building in seoul at night with its dome lit, wide view, no people, no signs',
          '집을 가진 분이라면 내년부터 세금이 바뀌는 다섯 가지가 확정됐습니다. 12월 2일 밤, 국회에서 통과됐어요.'),
        A('two identical korean apartment buildings side by side at dusk, one with warmly lit windows and one with dark windows, wide view',
          '핵심은 하나예요. 같은 집이라도 내가 그 집에 사느냐, 안 사느냐로 세금이 갈립니다. 종부세도, 양도세도 그래요.'),
        A('an older korean couple in their sixties sitting at a kitchen table reading a newspaper together, newspaper blurred, warm morning light',
          '그런데 무조건 오르는 것도, 무조건 내리는 것도 아니에요. 집값과 사는 기간에 따라 덜 내는 집과 더 내는 집이 나뉩니다. 우리 집은 어느 쪽인지 차례로 볼게요.'),
        A('five small wooden blocks lined up in a row on a dark table, each slightly different height, soft side light',
          '순서는 이래요. 종부세 문턱, 계산 비율, 몇 채보다 얼마, 양도세 중과, 그리고 장기보유 공제. 마지막에 지금부터 할 일과 네 집의 사례로 정리할게요.'),
        Q('오늘 영상의 기준', '{2026년 12월 2일} 국회 본회의 의결 기준\n세부 기준은 [시행령에서] 더 정해집니다\n사례 금액은 이해를 돕는 가정입니다', '국회 · 언론 보도 종합',
          '오늘 내용은 12월 2일 국회를 통과한 법 기준이에요. 실거주를 어떻게 따지는지 같은 세부 기준은 앞으로 시행령에서 정해지고, 사례 금액은 이해를 돕기 위한 가정입니다.'),
    ]),
    ch('12월 2일, 무슨 일이', '12월 2일', '12월 2일 [밤]', 'What Happened on Dec 2', SRC_NA, [
        N('종부세법 개정안 표결', 163, '표', '찬성 (재석 257명)', '반대 88 · 기권 6', 'navy',
          '12월 2일 밤 본회의에서 내년 예산과 함께 세법 개정안이 통과됐어요. 종부세법은 257명 중 163명이 찬성했습니다.'),
        A('a long hallway inside a korean government building with tall windows and morning light, no people, no signs',
          '지난 8월 정부가 낸 안에서 몇 가지는 국회에서 바뀌었어요. 처음엔 안 사는 집 한 채의 공제를 9억으로 낮추려 했는데, 지금처럼 12억으로 유지됐습니다.'),
        A('an older korean man holding an envelope at his apartment door, seen from the side, soft hallway light',
          '먼저 분명히 할 게 있어요. 지금 받고 계신 올해 종부세 고지서는 바뀌지 않습니다. 오늘 이야기는 모두 내년부터예요.'),
    ]),
    ch('종부세는 이렇게 계산돼요', '계산법', '종부세 [계산법]', 'How It Is Calculated', '출처: 종합부동산세법', [
        A('a large stone staircase with four wide steps leading to a building entrance, morning light, no people',
          '바뀌는 걸 보기 전에, 종부세 계산을 30초만 짚을게요. 계단은 네 개예요.'),
        C('종부세 계산 순서', [('① 공시가격', '내 집들의 공시가격 합계', 'navy'),
                            ('② 공제 빼기', '지금 한 채 12억 · 그 외 9억', 'green'),
                            ('③ 비율 곱하기', '지금 60% (공정시장가액비율)', 'orange'),
                            ('④ 세율 곱하기', '과세표준 구간별 세율', 'red')],
          '공시가격에서 공제를 빼고, 남은 금액에 비율을 곱한 게 과세표준이에요. 여기에 세율을 곱합니다. 이번에 바뀌는 건 이 중 공제, 비율, 세율 세 칸이에요.'),
        A('an older korean woman looking at a paper notice at her kitchen table, paper blurred, warm light',
          '그래서 같은 집이라도 세 칸이 함께 움직이면 결과가 엇갈려요. 어느 칸이 얼마나 움직이는지 하나씩 볼게요.'),
    ]),
    ch('바뀌는 것 1: 종부세 문턱', '바뀜 1', '사는 집 [14억]', 'Change 1: The Threshold', SRC_NA, [
        CMP('집 한 채, 내년부터 종부세 공제', ('직접 사는 집', ['공제 {14억}', '지금보다 2억 올라감'], 'green'),
            ('세 주고 안 사는 집', ['공제 [12억]', '지금과 같음'], 'red'),
            '첫째, 종부세 문턱이에요. 집 한 채에 직접 살면 공제가 14억으로 올라가요. 세를 주고 다른 데 살면 지금처럼 12억입니다.'),
        A('a korean apartment complex at noon with a family carrying groceries into a building entrance, seen from behind, bright light',
          '부득이하게 이사했어도 인정해 주는 길이 넓어졌어요. 1년 이상 살던 집에서 직장, 학교, 병 때문에 옮겼다면 최대 4년까지 산 것으로 봐 줍니다.'),
        N('같은 공시가격 20억 원 집 (가정, 비율 70%)', 1.4, '억 원', '사는 집과 안 사는 집의 과세표준 차이', '사는 집 4.2억 · 안 사는 집 5.6억', 'red',
          '예를 들어 공시가격 20억 원짜리 같은 집이라도, 직접 살면 세금을 매기는 금액이 4억 2천만 원, 안 살면 5억 6천만 원이에요. 1억 4천만 원 차이가 납니다.'),
        A('an older korean woman holding a toddler\'s hand on a playground near apartments, seen from behind, autumn afternoon',
          '국회에서는 손주 돌봄이나 리모델링 공사처럼 어쩔 수 없는 사정도 폭넓게 인정하기로 했어요. 다만 정확히 어디까지인지는 시행령에서 정해집니다.'),
    ]),
    ch('바뀌는 것 2: 계산 비율', '바뀜 2', '60%에서 [70%]', 'Change 2: The Ratio', SRC_NA, [
        A('a large metal gear slowly turning in a dim workshop with warm light, close up',
          '둘째, 공제를 빼고 남은 금액에 곱하는 비율이 있어요. 공정시장가액비율이라고 하는데, 지금 60%인 이 비율의 바닥이 70%로 올라갑니다.'),
        A('a hand turning a large brass dial on a dark wooden panel, close up, warm light',
          '법은 바닥만 정했고, 실제 비율은 정부가 시행령으로 정해요. 오늘 계산은 가장 낮은 70%로 했으니, 실제로는 이보다 더 나올 수도 있습니다.'),
        C('직접 사는 집 한 채, 과세표준 비교 (가정)', [('공시가격 20억', '지금 4.8억 → 내년 {4.2억}', 'green'),
                                              ('공시가격 26억', '지금 8.4억 → 내년 8.4억 (같음)', 'navy'),
                                              ('공시가격 30억', '지금 10.8억 → 내년 [11.2억]', 'red')],
          '그래서 계산이 엇갈려요. 비율을 70%로 잡고 계산하면, 공시가격 20억 집은 세금 매기는 금액이 줄고, 26억에서 같아지고, 그보다 비싸면 오히려 늘어납니다.'),
        A('a balance scale on a wooden table with a small house model on one side and stacked coins on the other, perfectly level, side light',
          '여기에 과세표준 6억 원이 넘는 구간의 세율도 올라가요. 그래서 아주 비싼 집일수록 문턱이 올라간 효과보다 더 내게 될 수 있습니다.'),
        A('a modest older korean apartment building in a quiet residential street, late afternoon, soft light, no signs',
          '반대로 공시가격 10억대 중반의 집에 직접 사는 분이라면, 내년엔 종부세가 줄거나 아예 없어질 수 있어요.'),
    ]),
    ch('바뀌는 것 3: 몇 채보다 얼마', '바뀜 3', '몇 채보다 [얼마]', 'Change 3: Value, Not Count', SRC_NA, [
        A('three small house models in a row on a dark table next to one large house model, side light',
          '셋째, 종부세에서 집이 몇 채냐에 따라 세율을 높이던 다주택 중과가 없어져요.'),
        A('a hand placing a small wooden house model onto a scale, close up, warm light',
          '2028년부터는 집값 합계를 기준으로 세율이 정해져요. 합계가 같으면 한 채로 갖든 세 채로 나눠 갖든 세금이 같아지는 구조입니다.'),
        CMP('2028년부터, 집값 합계가 같다면 (가정)', ('10억 집 두 채', ['합계 20억', '세율 {같음}'], 'navy'),
            ('20억 집 한 채', ['합계 20억', '세율 {같음}'], 'navy'),
            '예를 들어 10억짜리 두 채와 20억짜리 한 채는 지금은 세율이 다르지만, 2028년부터는 같은 세율표를 써요. 다만 한 채에 직접 사는 분은 공제에서 여전히 유리합니다.'),
        A('an older korean couple looking out the window of a high-rise apartment at the city at dusk, seen from behind',
          '대신 비싼 집 한 채를 가진 분은 지금보다 불리해질 수 있어요. 집값 구간별 세율은 아직 발표되지 않아서, 정해지면 다시 정리해 드릴게요.'),
    ]),
    ch('바뀌는 것 4: 양도세 중과', '바뀜 4', '2027년이 [가장 낮다]', 'Change 4: Capital Gains Surcharge', SRC_NA, [
        TL('조정대상지역 다주택, 팔 때 더 붙는 세율', [('지금 규정', '2주택 +20%p · 3주택 +30%p', 'red'),
                                            ('2027년 양도', '{+5%p} · {+10%p}', 'green', True),
                                            ('2028년 양도', '+10%p · +15%p', 'orange')],
           '넷째, 양도세예요. 규제지역에서 집을 두 채 이상 가진 분이 팔 때 기본 세율에 더 붙는 세율이 내려가요. 2주택은 20%포인트에서 내년 5%포인트, 3주택 이상은 30%포인트에서 10%포인트로요.'),
        A('a wall calendar with two years side by side on a kitchen wall, blurred numbers, soft morning light',
          '중요한 건 순서예요. 2028년에는 다시 10%포인트와 15%포인트로 올라가요. 그러니까 내년, 2027년에 파는 경우가 가장 낮습니다.'),
        C('양도차익 3억 원, 더 붙는 세금만 단순 계산 (2주택, 가정)', [('지금 규정 +20%p', '약 6,000만 원', 'red'),
                                                         ('2027년 +5%p', '약 {1,500만 원}', 'green'),
                                                         ('2028년 +10%p', '약 3,000만 원', 'orange')],
          '더 붙는 부분만 단순하게 계산해 볼게요. 양도차익이 3억 원이라면, 20%포인트는 6천만 원, 내년 5%포인트는 1,500만 원, 2028년 10%포인트는 3천만 원이에요. 실제 세금은 공제와 기본 세율에 따라 달라집니다.'),
        A('a quiet korean residential street with a moving truck parked in front of an apartment, seen from a distance, morning light',
          '처분을 고민하던 2주택자라면 내년이 하나의 창문이 될 수 있어요. 다만 이건 2028년까지 한시적인 완화라는 점도 기억하세요.'),
        A('a map-like aerial view of seoul and surrounding cities at night with glowing roads, no text',
          '참고로 이 중과는 규제지역 안의 집에만 붙어요. 지금은 서울 전역과 경기 일부 지역이 규제지역이라, 수도권에 두 채가 있다면 대부분 해당될 수 있습니다.'),
    ]),
    ch('바뀌는 것 5: 장기보유 공제', '바뀜 5', '가진 기간보다 [산 기간]', 'Change 5: Holding Deduction', SRC_NA, [
        C('집 한 채 팔 때 장기보유특별공제 (1년마다)', [('지금', '가진 기간 4% + 산 기간 4%', 'navy'),
                                               ('2028년 양도', '가진 기간 2% + 산 기간 6%', 'orange'),
                                               ('2029년 양도~', '[산 기간만] 8%', 'red')],
          '다섯째, 한 채를 팔 때 받는 장기보유 공제예요. 지금은 가진 기간과 산 기간을 반반 쳐 주는데, 2029년부터는 산 기간만 쳐 줘요.'),
        CMP('10년 가졌는데 2년만 살았다면 (가정)', ('지금 팔면', ['가진 10년 40%', '산 2년 8%', '공제 {48%}'], 'green'),
            ('2029년 이후 팔면', ['가진 기간 0%', '산 2년 16%', '공제 [16%]'], 'red'),
            '예를 들어 10년을 가졌는데 2년만 사셨다면, 지금은 48%를 공제받지만 2029년 이후엔 16%로 줄어요. 10년을 내내 사셨다면 지금처럼 80%입니다.'),
        N('공제에도 한도가 생김', 20, '억 원', '2028년 양도분 공제 한도', '2029년부터는 10억 원', 'orange',
          '그리고 공제받는 금액에 한도가 생겨요. 2028년 양도분은 20억 원, 2029년부터는 10억 원까지입니다.'),
        TL('같은 집, 파는 해에 따라 (10년 보유·2년 거주, 가정)', [('2027년 양도', '지금 규칙 · 공제 {48%}', 'green', True),
                                                     ('2028년 양도', '보유 20% + 거주 12% = 32%', 'orange'),
                                                     ('2029년 양도~', '거주만 · 공제 [16%]', 'red')],
           '같은 집이라도 파는 해에 따라 이렇게 달라져요. 2027년까지는 지금 규칙, 2028년은 중간, 2029년부터는 산 기간만 칩니다.'),
        A('a quiet apartment living room at dusk with a single armchair by the window, no people, warm lamp light',
          '그래서 오래 가지고만 있던 집, 세 주고 안 살던 한 채라면 2027년과 2029년의 차이가 아주 커질 수 있어요.'),
        A('a quiet apartment building under renovation with scaffolding and green safety netting, daytime, no people, no signs',
          '대신 산 기간으로 쳐 주는 경우도 늘었어요. 1년 넘게 살던 아파트를 리모델링하는 공사 기간은 절반을 산 기간으로, 집을 어린이집으로 쓴 기간도 일정 부분 인정해 줍니다.'),
    ]),
    ch('비싼 집 한 채라면', '고가 1주택', '비싼 집 [한 채]', 'One Expensive Home', SRC_NA, [
        A('a luxurious korean high-rise apartment complex along the han river at dusk, wide view, no signs',
          '공시가격이 아주 높은 집 한 채를 가진 분은 따로 짚어야 해요. 세 가지가 한꺼번에 움직입니다.'),
        CL('공시가격 26억 넘는 한 채라면', [dict(text='공제는 14억으로 올라가지만'), dict(text='계산 비율이 70% 이상으로 오르고'),
                                    dict(text='과세표준 6억 넘는 구간 세율도 오름'), dict(text='팔 때 장기보유 공제에 한도 (2029년 10억)')],
           '공제는 올라가지만 계산 비율과 높은 구간 세율이 같이 올라요. 그리고 팔 때 받는 장기보유 공제에도 한도가 생깁니다. 직접 오래 사셨더라도 영향을 받을 수 있어요.'),
        A('an older korean man standing on a large apartment balcony at night looking at the city lights, seen from behind',
          '그래서 비싼 집 한 채라면 내년 종부세 모의계산을 꼭 해 보세요. 홈택스 모의계산은 새 기준이 반영된 뒤에 다시 돌려 보셔야 합니다.'),
    ]),
    ch('왜 이렇게 바꿨나', '방향', '사는 집은 덜, [안 사는 집은 더]', 'The Direction', SRC_NA, [
        A('a wide aerial view of dense seoul apartment complexes at dusk with many lit windows, cool blue tones',
          '이번 개정의 방향은 한 줄이에요. 직접 사는 집은 덜 내고, 사지 않는 집은 더 내게 한다는 거죠.'),
        A('a row of identical apartment balconies with only a few lights on at night, wide view',
          '그래서 기준이 집 수에서 두 가지로 바뀌어요. 그 집에 실제로 사는지, 그리고 집값이 얼마인지입니다.'),
        A('a korean couple in their sixties packing a suitcase in a bedroom, seen from behind, soft daylight',
          '반대쪽 의견도 있어요. 직장이나 가족 사정으로 내 집에 못 사는 분들은 억울할 수 있고, 비싼 집 한 채를 가진 분은 부담이 늘 수 있다는 거죠. 그래서 부득이한 사정을 인정하는 범위가 앞으로 중요해집니다.'),
    ]),
    ch('그 밖에 바뀌는 것', '그 밖에', '그 밖에 [바뀌는 것]', 'Other Changes', SRC_NA, [
        A('an older korean couple holding hands on a bench in a quiet park, seen from behind, soft afternoon light',
          '부부가 같이 가진 집 한 채는 지금까지 두 가지 계산 중 하나를 직접 골라야 했는데, 앞으로는 세무서가 둘 중 낮은 금액으로 고지하도록 바뀌었어요.'),
        A('a small rural korean town with low houses and mountains behind, late autumn, soft light, no people',
          '수도권 집을 팔고 비수도권으로 옮기는 고령자의 양도세를 깎아 주는 제도도 새로 생겼어요. 나이 기준과 감면 비율은 시행령으로 정해집니다.'),
        N('월세 세액공제 한도', 1400, '만 원', '1년 월세 기준 (지금 1,000만 원)', '내년부터', 'green',
          '자녀분이 월세를 산다면 이것도 알려 주세요. 월세 공제 한도가 1년 1,000만 원에서 1,400만 원으로 늘어요.'),
    ]),
    ch('아직 안 정해진 것', '미정', '아직 [안 정해진 것]', 'Still Undecided', SRC_NA, [
        CL('시행령·발표를 기다려야 하는 것', [dict(text='실거주를 어떻게 따지는지 (거주 기간·사유)'), dict(text='2028년 집값 구간별 종부세 세율'),
                                       dict(text='과세표준 6억 넘는 구간의 새 세율'), dict(text='고령자 이주 감면의 나이·비율')],
           '아직 정해지지 않은 것도 있어요. 실거주를 어떻게 따지는지, 집값 구간별 세율, 고령자 감면 비율은 시행령과 후속 발표를 봐야 합니다.'),
        A('an older korean man reading a newspaper on a park bench in winter morning light, newspaper blurred, seen from the side',
          '그래서 지금 당장 집을 사고팔 결정을 하기보다는, 우리 집이 어느 쪽인지 먼저 따져 보고, 시행령이 나오면 한 번 더 확인하는 게 좋아요.'),
        A('a smartphone lying on a wooden table next to a cup of tea, screen dark, warm morning light',
          '시행령이 나오면 실거주 기준과 세율표를 바로 정리해서 올려 드릴게요. 놓치지 않으려면 구독과 알림을 켜 두세요.'),
    ]),
    ch('지금부터 1년, 할 일', '할 일', '지금부터 [1년]', 'What to Do This Year', SRC_NA, [
        A('a korean government service center counter seen from the waiting area, an older visitor being helped, both seen from behind, no readable signs',
          '그럼 지금부터 무엇을 하면 될까요? 첫째, 내 집이 실거주로 인정되는지 확인하세요. 주민등록과 실제로 산 기간이 기준이 될 가능성이 큽니다.'),
        A('a moving truck in front of a korean apartment building on a bright morning, seen from a distance',
          '둘째, 한 채를 세 주고 다른 곳에 사신다면, 2028년 전에 들어가 살지, 2027년에 팔지, 그대로 둘지 세 가지를 비교해 보세요.'),
        A('two house keys on two separate keyrings on a wooden table, soft side light',
          '셋째, 규제지역에 두 채 이상이라면 정리 시기를 2027년 안으로 잡을지 따져 보세요. 더 붙는 양도세가 가장 낮은 해입니다.'),
        A('an older korean man talking with a tax advisor across a desk, both seen from the side, documents blurred, warm office light',
          '넷째, 큰 결정은 시행령이 나온 뒤 세무사와 한 번 더 확인하세요. 실거주 기준 한 줄이 결과를 바꿀 수 있습니다.'),
    ]),
    ch('네 집의 내년', '네 집', '네 집의 [내년]', 'Four Households', '출처: 국회 의결 법안 (사례는 이해를 돕는 가정)', [
        A('a well kept korean apartment interior with a family photo on the wall, warm evening light, no people',
          '첫째 집은 공시가격 20억 원 아파트에 15년째 직접 사세요. 공제가 14억으로 올라 종부세가 줄어들 가능성이 커요. 팔 때 장기보유 공제도 그대로입니다.'),
        A('a korean apartment door with a moving box beside it in a hallway, soft light, no numbers',
          '둘째 집은 같은 20억짜리 집인데, 세를 주고 지방에서 사세요. 종부세 공제는 12억 그대로라 첫째 집보다 더 내고, 2029년 이후에 팔면 장기보유 공제가 크게 줄어요.'),
        A('two small apartment building models on a table, one slightly larger, warm side light',
          '셋째 집은 규제지역에 두 채를 갖고 있고 한 채를 정리하려 해요. 더 붙는 양도세가 내년엔 5%포인트, 2028년엔 10%포인트라 시기가 중요해졌습니다.'),
        A('a luxurious high-rise apartment living room at night with city lights through floor-to-ceiling windows, no people',
          '넷째 집은 공시가격 30억이 넘는 집에 직접 사세요. 문턱은 올라갔지만 계산 비율과 세율이 같이 올라서, 오히려 더 낼 수 있습니다.'),
    ]),
    ch('흔한 착각 4가지', '착각', '흔한 [착각] 4가지', 'Four Common Myths', SRC_NA, [
        CL('이번 세법에 대한 흔한 착각', [dict(text='올해 고지서도 14억으로 바뀐다', mark='x'), dict(text='양도세 다주택 중과가 없어졌다', mark='x'),
                                    dict(text='오래 가지고만 있으면 공제는 그대로다', mark='x'), dict(text='이제 모든 게 다 정해졌다', mark='x')],
           '정리하면 이 네 가지가 흔한 착각이에요.'),
        A('an envelope on a wooden table next to reading glasses, warm lamp light, no text',
          '첫째, 올해 고지서는 그대로예요. 14억은 내년부터입니다. 둘째, 양도세 중과는 없어진 게 아니라 2028년까지 낮춘 거예요.'),
        A('an hourglass on a wooden shelf with sand running, soft side light',
          '셋째, 2029년부터는 오래 가진 기간이 아니라 실제 산 기간으로 공제해요. 넷째, 실거주 기준과 세율표는 아직 시행령이 남았습니다.'),
        A('two cups of tea side by side on a wooden table, one slightly closer, warm light',
          '하나 더, 부부 공동명의 집 한 채는 이제 내가 고르지 않아도 세무서가 두 계산 중 낮은 쪽으로 고지해요. 그래도 고지서는 한 번 확인하세요.'),
    ]),
    ch('마무리', '마무리', '도장은 [천천히]', 'Facts First', SRC_NA, [
        CL('내년에 바뀌는 5가지', [dict(text='종부세 공제: 사는 집 14억 · 안 사는 집 12억', right='2027', right_color='green'),
                              dict(text='계산 비율 바닥 60% → 70%', right='비싼 집 주의', right_color='red'),
                              dict(text='종부세 다주택 중과 폐지 → 집값 합계 기준', right='2028', right_color='navy'),
                              dict(text='양도세 중과 2027 +5·10%p, 2028 +10·15%p', right='시기', right_color='orange'),
                              dict(text='장기보유 공제 → 산 기간 중심, 한도 생김', right='2028~', right_color='red')],
           '마지막으로 다섯 가지만 정리할게요. 사는 집 14억, 계산 비율 70%, 몇 채보다 얼마, 2027년이 가장 낮은 양도세 중과, 그리고 산 기간 중심의 장기보유 공제.'),
        A('an older korean couple smiling at a dining table with cups of tea, a sense of relief, warm evening light',
          '정리하면 내년부터 세금의 질문이 바뀌어요. 몇 채를 가졌느냐보다, 그 집에 실제로 사느냐, 그리고 집값이 얼마냐가 중요해집니다.'),
        A('a korean family living room at night with warm light and a smartphone lying face down on the coffee table',
          '여러분 집은 어느 쪽이세요? 내년에 덜 내는 쪽인가요, 더 내는 쪽인가요? 댓글로 남겨 주세요.'),
        A('a korean grandmother holding her grandchild\'s hand walking out of a building into bright sunlight, seen from behind',
          '집 한 채를 세 주고 다른 곳에 사는 가족이나, 두 채를 정리하려는 지인이 있다면 이 영상을 보내 주세요. 시기에 따라 몇천만 원이 달라질 수 있습니다. 도움이 되셨다면 좋아요 한 번 눌러 주세요.'),
        dict(kind='title', title='다음 영상\n{매주 화·금 저녁 6시}', sub='구독하고 놓치지 마세요 · 도장찍기전에',
             voice='도장찍기전에는 매주 화요일과 금요일 저녁 6시에 새 영상으로 찾아옵니다. 도장은 천천히, 팩트는 먼저.'),
    ]),
]

HOST = 'a korean man in his early sixties with short gray hair, rimless glasses, navy cardigan over a white shirt'
meta = {
    'format': 'long', 'rate': '+30%', 'voice_style': 'M1', 'field': 'realestate',
    'script_version': 'v8 (12/4 위임 결정 — 12/2 국회 통과 세법, 10~13분, 검색어 제목, 첫 10초에 썸네일 약속)',
    'privacy': 'private',
    'fact_check': (
        '2026-12-04 확인. 근거 기사: 이투데이 2656105(12/3), 국세신문 intn 3000709(12/3), 파이낸셜뉴스 202612022137260119(12/2), 세정일보 61372(12/1 재경위). '
        '[절차] 12/2 밤 본회의, 예산 부수 법안, 종부세법 재석 257·찬성 163·반대 88·기권 6(이투데이). 공포·시행령 일정은 기사에 없음 → 대본은 \'시행령에서 정해짐\'. '
        '[종부세] 1주택 공제 실거주 12→14억, 비거주 12억 유지(4건 일치), 정부안은 비거주 9억이었다 12억 유지로 수정(파이낸셜). 적용 \'내년부터\'(국세신문·파이낸셜) → 올해 고지분은 그대로. '
        '부득이 사유(취학·근무·질병) 이사 시 최대 4년 실거주 인정, 1년 이상 살던 집(파이낸셜·국세신문), 정부안 3년→4년(세정일보). 손주 돌봄·특수학교·리모델링 등 폭넓게 인정(파이낸셜, 구체 기준 없음). '
        '공정시장가액비율 법정 하한 60→70%(이투데이·파이낸셜). 과세표준 6억 초과 구간 세율 인상(이투데이·파이낸셜, 세율표 없음 → 숫자 안 씀). '
        '다주택 중과 폐지·2028 가액 기준 단일세율, 합계 같으면 세 부담 같음(이투데이). 부부 공동명의: 과세관청이 개별·특례 중 낮은 세액으로 결정·고지(세정일보). '
        '파이낸셜의 \'비거주도 공시가 14억 이하면 종부세 없음\'은 단독 기재라 쓰지 않음 → 예시는 20억·26억·30억만(12~14억 구간 예시 안 씀). '
        '[계산] 과세표준 = (공시가-공제)×비율, 비율 70% 가정: 20억 (20-12)×0.6=4.8 → (20-14)×0.7=4.2, 26억 8.4=8.4, 30억 10.8→11.2(롱폼 09 fact_check와 동일한 교차점 26억). '
        '[양도세] 조정대상지역 2주택 가산 20%p → 2027 양도 5%p · 2028 10%p, 3주택 이상 30%p → 10%p · 15%p(국세신문·이투데이 일치), 2028년까지 한시(파이낸셜). '
        '1주택 장기보유특별공제: 현행 보유 연4%+거주 연4%, 2028 보유 2%+거주 6%, 2029~ 거주 8%만, 공제 한도 2028 양도 20억·2029~ 10억(국세신문·이투데이). '
        '예시 10년 보유·2년 거주: 현행 40%+8%=48%, 2029 2×8%=16%, 10년 거주 80%(가정 계산, 80% 상한 유지 가정). '
        '[기타] 비수도권 이주 고령자 양도세 감면 신설(국세신문·세정일보, 최종 나이·비율 미확인 → 시행령으로 표현), 월세 세액공제 한도 1,000→1,400만(3건 일치). '
        '[제외] 1주택 비과세 12억 변화·1주택 세액공제(고령·보유) 변화·세율표는 기사에 없어 안 씀. 상속세 주가 누르기 방지(2028.1, PBR 0.8)는 부동산 영상이라 제외.'),
    'thumbnail': {
        'style': 'v7', 'lines': ['"국회 통과"', '내 집 세금 [5가지] 바뀐다'],
        'art_prompt': f'on the right third {HOST}, head and shoulders, serious surprised expression, his whole head visible with space above it; '
                      'on the left side the korean national assembly dome at night lit in red light behind a small house model on a dark table, dramatic warm and red light',
        'shift_up': 0.06, 'brightness': 1.08},
    'thumbnail_b': {
        'style': 'v7', 'lines': ['"안 살면"', '종부세·양도세 [더] 낸다'],
        'art_prompt': f'on the right third {HOST}, head and shoulders, worried expression, his whole head visible with space above it; '
                      'on the left side a dark empty korean apartment with a single unlit window and a red 3D arrow pointing upward, moody dusk sky',
        'shift_up': 0.06, 'brightness': 1.08},
    'upload': {
        'title': '2027 부동산 세금 국회 통과 확정, 종부세 14억·양도세 중과 완화·장기보유공제 거주 중심 (집 있는 분 바뀌는 5가지)',
        'hook': ('집을 가진 분이라면 내년부터 세금이 바뀌는 다섯 가지가 확정됐습니다. 12월 2일 밤 국회를 통과했어요.\n'
                 '같은 집이라도 그 집에 사느냐, 안 사느냐로 종부세와 양도세가 갈립니다. 덜 내는 집과 더 내는 집, 우리 집은 어느 쪽인지 정리했습니다.'),
        'covers': ['12월 2일 밤 국회에서 통과된 것 — 정부안에서 바뀐 부분까지',
                   '바뀌는 것 1: 종부세 문턱 — 사는 집 14억, 안 사는 집 12억',
                   '바뀌는 것 2: 계산 비율 60%→70% — 20억은 줄고 30억은 늘어나는 이유',
                   '바뀌는 것 3: 몇 채보다 얼마 — 2028년 집값 합계 기준',
                   '바뀌는 것 4: 양도세 중과 — 2027년이 가장 낮은 이유',
                   '바뀌는 것 5: 장기보유 공제 — 가진 기간보다 산 기간',
                   '그 밖에 — 부부 공동명의 자동 비교, 월세 공제 1,400만 원',
                   '아직 안 정해진 것 — 시행령을 기다려야 하는 4가지',
                   '네 집의 내년 — 덜 내는 집과 더 내는 집',
                   '흔한 착각 4가지'],
        'as_of': '2026년 12월 2일 국회 본회의 의결 기준(시행령 미정 부분 있음)',
        'sources': ['국회 본회의 의결 세법 개정안(2026.12.2) — 종합부동산세법·소득세법 등',
                    '이투데이(2026.12.3) · 국세신문(2026.12.3) · 파이낸셜뉴스(2026.12.2) · 세정일보(2026.12.1) 보도'],
        'comment_question': '여러분 집은 내년에 덜 내는 쪽인가요, 더 내는 쪽인가요? 댓글로 남겨 주세요.',
        'hashtags': ['#종부세', '#종부세14억', '#양도세', '#양도세중과', '#장기보유특별공제', '#세법개정', '#2027세법', '#1주택자',
                     '#다주택자', '#실거주', '#공정시장가액비율', '#부동산세금', '#부동산정책', '#보유세', '#5060', '#재테크'],
        'tags': ['2027 세법 개정', '세법개정안 국회 통과', '종부세 14억', '종부세 실거주 14억', '종부세 비거주 12억', '공정시장가액비율 70%',
                 '종부세 다주택 중과 폐지', '양도세 중과 완화', '양도세 중과 2027', '2주택 양도세', '3주택 양도세', '장기보유특별공제 거주',
                 '장기보유특별공제 2029', '장특공 한도', '1주택 양도세', '부부 공동명의 종부세', '월세 세액공제 1400만원', '고령자 양도세 감면',
                 '부동산 세금 2027', '보유세 개편', '5060 재테크', '도장찍기전에'],
        'publish_slot': '18:00 KST'},
    'chapters': chapters,
}
json.dump(meta, open(os.path.join(OUT, 'meta.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
scenes = [s for c in chapters for s in c['scenes']]
chars = sum(len(s['voice']) for s in scenes)
arts = sum(1 for s in scenes if s['kind'] == 'art')
print(f'chapters {len(chapters)} scenes {len(scenes)} art {arts} chars {chars} (~{chars/8.1/60:.1f}분 @8.1자/초)')
