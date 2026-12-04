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
SRC_STORY = '출처: 국회 의결 법안 · 인물과 금액은 이해를 돕는 가정'
P = {  # 이미 만든 그림(프롬프트 그대로 재사용 → 무료 한도 절약)
    'assembly': 'the korean national assembly building in seoul at night with its dome lit, wide view, no people, no signs',
    'two_bldg': 'two identical korean apartment buildings side by side at dusk, one with warmly lit windows and one with dark windows, wide view',
    'couple_paper': 'an older korean couple in their sixties sitting at a kitchen table reading a newspaper together, newspaper blurred, warm morning light',
    'blocks': 'five small wooden blocks lined up in a row on a dark table, each slightly different height, soft side light',
    'hallway_gov': 'a long hallway inside a korean government building with tall windows and morning light, no people, no signs',
    'man_envelope': 'an older korean man holding an envelope at his apartment door, seen from the side, soft hallway light',
    'stairs4': 'a large stone staircase with four wide steps leading to a building entrance, morning light, no people',
    'woman_notice': 'an older korean woman looking at a paper notice at her kitchen table, paper blurred, warm light',
    'groceries': 'a korean apartment complex at noon with a family carrying groceries into a building entrance, seen from behind, bright light',
    'toddler': 'an older korean woman holding a toddler\'s hand on a playground near apartments, seen from behind, autumn afternoon',
    'gear': 'a large metal gear slowly turning in a dim workshop with warm light, close up',
    'dial': 'a hand turning a large brass dial on a dark wooden panel, close up, warm light',
    'scale_coins': 'a balance scale on a wooden table with a small house model on one side and stacked coins on the other, perfectly level, side light',
    'modest_bldg': 'a modest older korean apartment building in a quiet residential street, late afternoon, soft light, no signs',
    'models3': 'three small house models in a row on a dark table next to one large house model, side light',
    'hand_scale': 'a hand placing a small wooden house model onto a scale, close up, warm light',
    'couple_window': 'an older korean couple looking out the window of a high-rise apartment at the city at dusk, seen from behind',
    'calendar2': 'a wall calendar with two years side by side on a kitchen wall, blurred numbers, soft morning light',
    'truck_street': 'a quiet korean residential street with a moving truck parked in front of an apartment, seen from a distance, morning light',
    'aerial_night': 'a map-like aerial view of seoul and surrounding cities at night with glowing roads, no text',
    'armchair': 'a quiet apartment living room at dusk with a single armchair by the window, no people, warm lamp light',
    'remodel': 'a quiet apartment building under renovation with scaffolding and green safety netting, daytime, no people, no signs',
    'hangang': 'a luxurious korean high-rise apartment complex along the han river at dusk, wide view, no signs',
    'balcony_man': 'an older korean man standing on a large apartment balcony at night looking at the city lights, seen from behind',
    'dense_aerial': 'a wide aerial view of dense seoul apartment complexes at dusk with many lit windows, cool blue tones',
    'balconies': 'a row of identical apartment balconies with only a few lights on at night, wide view',
    'suitcase': 'a korean couple in their sixties packing a suitcase in a bedroom, seen from behind, soft daylight',
    'park_bench': 'an older korean couple holding hands on a bench in a quiet park, seen from behind, soft afternoon light',
}
chapters = [
    ch('인트로', '세 남매', '세 남매의 [단톡방]', 'Three Siblings', SRC_STORY, [
        A('three korean siblings in their late fifties and sixties each looking at a smartphone in different living rooms, split into three warm interiors, screens facing away',
          '12월 3일 아침, 박씨네 세 남매 단톡방이 시끄러워졌어요. 막내가 뉴스 하나를 올렸거든요. "어젯밤 국회 통과래. 내년부터 집 세금 바뀐다는데?"'),
        A(P['two_bldg'],
          '첫째와 둘째는 같은 단지, 같은 평수 아파트를 한 채씩 갖고 있어요. 공시가격도 똑같이 20억 원이에요. 그런데 내년 고지서는 달라집니다.'),
        A('a korean woman in her late fifties holding a smartphone in a cozy living room, curious expression, screen facing away, warm light',
          '막내는 서울에 집이 두 채예요. 하나를 정리할까 고민 중이죠. 그리고 첫째의 오랜 친구, 한강변에 사는 최 사장님도 이 단톡방 이야기에 끼게 됩니다.'),
        Q('퀴즈', '같은 단지 · 같은 평수 · 같은 20억\n첫째는 [직접 살고], 둘째는 [세를 줬어요]\n내년 종부세, 누가 더 낼까요?', '3초 드릴게요',
          '퀴즈 하나 드릴게요. 첫째는 그 집에 직접 살고, 둘째는 세를 주고 지방에 살아요. 내년 종부세, 누가 더 낼까요? 3초 드릴게요.'),
        A(P['couple_paper'],
          '정답은 둘째예요. 그리고 둘째한테는 이게 끝이 아니에요. 팔 때 받을 공제까지 확 줄어듭니다. 오늘은 세 남매 이야기로 내년에 바뀌는 다섯 가지를 풀어 볼게요. 인물과 금액은 이해를 돕기 위한 가정이에요.'),
    ]),
    ch('12월 2일 밤', '12월 2일', '12월 2일 [밤]', 'Dec 2, Late Night', SRC_NA, [
        A(P['assembly'],
          '12월 2일 밤, 국회 본회의에서 내년 예산과 함께 세법 개정안이 통과됐어요.'),
        N('종부세법 개정안 표결', 163, '표', '찬성 (재석 257명)', '반대 88 · 기권 6', 'navy',
          '종부세법은 257명 중 163명이 찬성했어요. 이제 법이 됐습니다.'),
        A(P['hallway_gov'],
          '정부가 8월에 낸 안에서 국회가 고친 것도 있어요. 처음엔 안 사는 집 한 채의 공제를 9억으로 낮추려다가, 지금처럼 12억으로 유지했어요. 둘째한테는 그나마 다행이죠.'),
        A(P['man_envelope'],
          '아, 하나 먼저요. 첫째가 지금 받은 올해 고지서는 안 바뀌어요. 오늘 이야기는 전부 내년부터예요.'),
    ]),
    ch('첫째와 둘째, 같은 집 다른 문턱', '문턱', '같은 집, [다른 문턱]', 'Same Home, Different Line', SRC_NA, [
        CMP('같은 20억 원 집, 내년 종부세 공제', ('첫째 (직접 삶)', ['공제 {14억}', '지금보다 2억 올라감'], 'green'),
            ('둘째 (세 줌)', ['공제 [12억]', '지금과 같음'], 'red'),
            '이유는 문턱이에요. 직접 사는 한 채는 공제가 12억에서 14억으로 올라가요. 세를 준 한 채는 12억 그대로예요.'),
        N('과세표준 차이 (비율 70% 가정)', 1.4, '억 원', '첫째 4.2억 · 둘째 5.6억', '(예시 금액 · 가정)', 'red',
          '세금을 매기는 금액으로 바꾸면 첫째는 4억 2천만 원, 둘째는 5억 6천만 원이에요. 같은 집인데 1억 4천만 원 차이가 납니다.'),
        C('종부세는 이렇게 계산돼요', [('① 공시가격', '20억', 'navy'),
                                   ('② 공제 빼기', '첫째 14억 · 둘째 12억', 'green'),
                                   ('③ 비율 곱하기', '70% 가정 → 과세표준', 'orange')],
          '첫째 아내가 물었대요. "그게 왜 그렇게 차이가 나?" 공시가격에서 공제를 빼고, 남은 금액에 비율을 곱하거든요. 빼는 금액이 2억 다르니, 남는 금액부터 달라져요.'),
        A(P['groceries'],
          '첫째는 단톡방에 이렇게 썼어요. "난 20년째 사니까 줄겠네." 둘째는 한참 답이 없었죠.'),
    ]),
    ch('둘째의 사정', '사정', '둘째의 [사정]', 'The Second Sibling\'s Reason', SRC_NA, [
        A(P['suitcase'],
          '둘째도 할 말은 있어요. 그 집에 2년 살다가 지방으로 발령이 나서 어쩔 수 없이 이사한 거거든요.'),
        A(P['toddler'],
          '이번 법은 그런 사정을 어느 정도 봐 줘요. 1년 이상 살던 집에서 직장, 학교, 병 때문에 옮겼다면 최대 4년까지 산 것으로 인정해 줍니다. 손주 돌봄 같은 사정도 폭넓게 보기로 했어요.'),
        A(P['woman_notice'],
          '다만 둘째는 이사한 지 벌써 8년이에요. 4년이 훌쩍 지났죠. 그리고 정확히 어떤 사정을 어디까지 인정할지는 아직 시행령에서 정해져야 해요.'),
        A('a korean man in his early sixties sitting in a small rented apartment in a provincial city, looking at the window, quiet evening light',
          '둘째는 억울하대요. "회사 때문에 간 건데, 집 한 채 있는 사람이 투기꾼이냐." 실제로 국회에서도 이런 반대 목소리가 있었어요. 그래서 부득이한 사정을 어디까지 인정하느냐가 앞으로 가장 중요한 숫자가 됩니다.'),
    ]),
    ch('한강변 사장님의 반전', '반전', '부자가 [더] 낸다?', 'The Twist', SRC_NA, [
        A(P['hangang'],
          '여기서 첫째의 친구, 최 사장님 이야기가 나와요. 한강변 공시가격 30억 원 집에 직접 살아요. "나도 직접 사니까 줄겠지?"'),
        A(P['dial'],
          '그런데 공제만 바뀌는 게 아니에요. 남은 금액에 곱하는 비율, 공정시장가액비율의 바닥이 지금 60%에서 70%로 올라가요.'),
        C('직접 사는 한 채, 과세표준 (비율 70% 가정)', [('20억 집 (첫째)', '지금 4.8억 → 내년 {4.2억}', 'green'),
                                              ('26억 집', '지금 8.4억 → 내년 8.4억', 'navy'),
                                              ('30억 집 (최 사장님)', '지금 10.8억 → 내년 [11.2억]', 'red')],
          '계산해 보면 20억 집은 줄고, 26억에서 같아지고, 30억 집은 오히려 늘어요. 직접 사는데도요.'),
        A(P['scale_coins'],
          '왜 그럴까요? 공제가 2억 올라서 줄어드는 몫은 누구나 같아요. 그런데 비율이 10%포인트 오르는 몫은 집이 비쌀수록 커져요. 그 둘이 만나는 곳이 공시가격 26억 원이에요.'),
        A(P['balcony_man'],
          '게다가 과세표준 6억 원이 넘는 구간의 세율도 올라요. 최 사장님은 문턱이 올라간 걸 좋아했다가, 계산기를 보고 조용해지셨대요.'),
    ]),
    ch('막내의 두 채', '두 채', '막내의 [두 채]', 'The Youngest Has Two', SRC_NA, [
        A(P['models3'],
          '막내는 서울에 집이 두 채예요. 노후용으로 작은 아파트를 하나 더 샀는데, 이제 하나를 정리하려고 해요.'),
        TL('규제지역 다주택, 팔 때 더 붙는 세율', [('지금 규정', '2주택 +20%p · 3주택 +30%p', 'red'),
                                       ('2027년 양도', '{+5%p} · {+10%p}', 'green', True),
                                       ('2028년 양도', '+10%p · +15%p', 'orange')],
           '규제지역에서 두 채를 가진 사람이 팔면 세율이 더 붙는데, 이게 내려가요. 2주택은 20%포인트에서 내년 5%포인트, 3주택 이상은 30에서 10%포인트로요.'),
        Q('퀴즈', '2027년에 팔까, 2028년에 팔까?\n어느 해가 [더 쌀까요]?', '3초 드릴게요',
          '두 번째 퀴즈예요. 막내는 언제 파는 게 나을까요? 내년, 아니면 내후년?'),
        C('양도차익 3억 원, 더 붙는 세금만 단순 계산 (가정)', [('지금 규정 +20%p', '약 6,000만 원', 'red'),
                                                  ('2027년 +5%p', '약 {1,500만 원}', 'green'),
                                                  ('2028년 +10%p', '약 3,000만 원', 'orange')],
          '정답은 내년이에요. 2028년엔 다시 10%포인트로 올라가거든요. 차익이 3억이라면 더 붙는 부분만 6천만 원에서 1,500만 원으로 줄어요. 실제 세금은 공제와 기본 세율에 따라 달라집니다.'),
        A(P['calendar2'],
          '막내가 물었어요. "그럼 집값이 더 오르면?" 그건 아무도 몰라요. 세금만 놓고 보면 2027년이 가장 낮다는 것, 그리고 이 완화는 2028년까지 한시라는 것까지만 확실합니다.'),
        A(P['aerial_night'],
          '참고로 이건 규제지역 집에만 붙어요. 지금은 서울 전역과 경기 일부가 규제지역이라, 수도권 두 채라면 대부분 해당될 수 있어요.'),
    ]),
    ch('둘째에게 온 두 번째 소식', '두 번째', '둘째의 [두 번째] 충격', 'Bad News, Part Two', SRC_NA, [
        A(P['armchair'],
          '그런데 둘째한테 진짜 큰 소식은 이거였어요. 집을 팔 때 받는 장기보유 공제예요.'),
        C('집 한 채 팔 때 장기보유 공제 (1년마다)', [('지금', '가진 기간 4% + 산 기간 4%', 'navy'),
                                           ('2028년 양도', '가진 기간 2% + 산 기간 6%', 'orange'),
                                           ('2029년 양도~', '[산 기간만] 8%', 'red')],
          '지금은 가진 기간과 산 기간을 반반 쳐 줘요. 2029년부터는 가진 기간은 빼고, 실제로 산 기간만 쳐 줍니다.'),
        CMP('둘째: 10년 가졌는데 2년만 살았다면 (가정)', ('2027년까지 팔면', ['가진 10년 40%', '산 2년 8%', '공제 {48%}'], 'green'),
            ('2029년 이후 팔면', ['가진 기간 0%', '산 2년 16%', '공제 [16%]'], 'red'),
            '둘째는 10년을 가졌지만 2년만 살았어요. 지금 팔면 48%를 공제받는데, 2029년 이후엔 16%예요. 같은 집인데 3분의 1로 줄어요.'),
        TL('둘째의 집, 파는 해에 따라 (가정)', [('2027년 양도', '지금 규칙 · 공제 {48%}', 'green', True),
                                      ('2028년 양도', '가진 20% + 산 12% = 32%', 'orange'),
                                      ('2029년 양도~', '산 기간만 · 공제 [16%]', 'red')],
           '해마다 이렇게 바뀌어요. 2027년까지는 지금 규칙, 2028년은 중간, 2029년부터는 산 기간만이에요. 단톡방에 둘째가 한 줄 남겼대요. "나 2029년 전에 결정해야겠다."'),
        A(P['remodel'],
          '반대로 첫째처럼 20년을 내내 산 사람은 그대로예요. 리모델링 공사 기간은 절반을 산 기간으로 쳐 주는 것도 새로 생겼고요.'),
        N('공제받는 금액에도 한도', 20, '억 원', '2028년 양도분 한도', '2029년부터 10억 원', 'orange',
          '아, 공제받는 금액에도 한도가 생겨요. 2028년엔 20억 원, 2029년부터는 10억 원까지예요. 최 사장님 같은 분들은 이것도 봐야 해요.'),
    ]),
    ch('몇 채보다 얼마', '얼마', '몇 채보다 [얼마]', 'Value, Not Count', SRC_NA, [
        A(P['hand_scale'],
          '종부세 쪽에도 큰 변화가 하나 더 있어요. 집이 몇 채냐로 세율을 높이던 다주택 중과가 없어져요.'),
        CMP('2028년부터, 집값 합계가 같다면 (가정)', ('10억 집 두 채', ['합계 20억', '세율 {같음}'], 'navy'),
            ('20억 집 한 채', ['합계 20억', '세율 {같음}'], 'navy'),
            '2028년부터는 집값 합계로 세율을 정해요. 10억짜리 두 채나 20억짜리 한 채나 같은 세율표를 씁니다. 다만 한 채에 직접 살면 공제에서는 여전히 유리하고요.'),
        A(P['models3'],
          '막내 입장에서는 두 채라서 붙던 높은 종부세율이 2028년부터 사라지는 거예요. 대신 두 집 값을 합친 금액으로 계산되니, 합계가 크면 세율 구간도 올라갈 수 있어요.'),
        A(P['couple_window'],
          '집값 구간별 세율은 아직 발표 전이라, 나오면 바로 정리해 드릴게요.'),
    ]),
    ch('부모님 댁과 조카', '그 밖에', '그 밖에 [바뀌는 것]', 'Also Changing', SRC_NA, [
        A(P['park_bench'],
          '세 남매 부모님은 공동명의로 집 한 채가 있어요. 지금까지는 두 가지 계산 중 하나를 직접 골라야 했는데, 앞으로는 세무서가 둘 중 낮은 쪽으로 고지해 줘요.'),
        A('a small rural korean town with low houses and mountains behind, late autumn, soft light, no people',
          '수도권 집을 팔고 지방으로 내려가는 고령자의 양도세를 깎아 주는 제도도 새로 생겼어요. 나이와 비율은 시행령으로 정해져요.'),
        N('조카의 월세 세액공제 한도', 1400, '만 원', '1년 월세 기준 (지금 1,000만 원)', '내년부터', 'green',
          '막내 딸은 서울에서 월세를 살아요. 월세 공제 한도가 1년 1,000만 원에서 1,400만 원으로 늘어요. 이건 꼭 알려 주세요.'),
    ]),
    ch('아직 안 정해진 것', '미정', '아직 [안 정해진 것]', 'Still Undecided', SRC_NA, [
        CL('시행령·발표를 기다려야 하는 것', [dict(text='실거주를 어떻게 따지는지 (기간·사유)'), dict(text='2028년 집값 구간별 종부세 세율'),
                                       dict(text='과세표준 6억 넘는 구간의 새 세율'), dict(text='고령자 이주 감면의 나이·비율')],
           '아직 정해지지 않은 것도 있어요. 실거주 기준, 세율표, 고령자 감면 비율은 시행령을 봐야 해요.'),
        A('an older korean man reading a newspaper on a park bench in winter morning light, newspaper blurred, seen from the side',
          '그래서 세 남매는 당장 사고팔기보다, 각자 어느 쪽인지부터 정리하기로 했어요.'),
    ]),
    ch('둘째의 세 가지 선택지', '선택지', '둘째의 [세 가지] 선택지', 'Three Options', SRC_STORY, [
        A(P['truck_street'],
          '둘째의 선택지는 세 가지예요. 첫째, 2027년 안에 판다. 지금 규칙대로 장기보유 공제 48%를 받을 수 있는 마지막 해예요.'),
        A(P['suitcase'],
          '둘째, 2028년 전에 다시 들어가 산다. 그러면 종부세 공제는 14억이 되고, 사는 기간이 늘수록 나중에 팔 때 공제도 커져요. 다만 지방 직장은 어떻게 할지가 문제죠.'),
        A(P['armchair'],
          '셋째, 그냥 둔다. 세는 계속 받지만, 종부세는 12억 기준이고 2029년 이후 팔면 공제가 16%로 줄어든다는 걸 알고 두는 거예요.'),
        Q('여러분이라면?', '1) 2027년에 판다\n2) 2028년 전에 들어가 산다\n3) 그냥 둔다', '댓글로 번호만 남겨 주세요',
          '여러분이 둘째라면 몇 번을 고르시겠어요? 정답은 없어요. 집값, 직장, 가족 사정에 따라 달라요. 댓글로 번호만 남겨 주세요.'),
    ]),
    ch('세 남매의 결정', '결정', '세 남매의 [결정]', 'What They Decided', SRC_STORY, [
        A('an older korean man in his sixties smiling while watering plants on a sunny apartment balcony, seen from the side',
          '첫째는 그대로 살기로 했어요. 공제는 올라가고 장기보유 공제도 그대로니까요. 할 일은 내년 고지서가 14억으로 계산됐는지 확인하는 것뿐이에요.'),
        A('a korean man in his early sixties sitting alone at a kitchen table at night with a calculator, thoughtful, warm lamp light',
          '둘째는 계산기를 두드렸어요. 2027년에 팔지, 2028년 전에 다시 들어가 살지, 그냥 둘지. 세 가지를 세무사와 비교해 보기로 했어요.'),
        A('two house keys on two separate keyrings on a wooden table, soft side light',
          '막내는 작은 집을 2027년 안에 정리하는 쪽으로 기울었어요. 더 붙는 양도세가 가장 낮은 해니까요.'),
        A(P['balcony_man'],
          '최 사장님은 내년 고지서를 기다리지 않고, 새 기준이 반영되면 바로 모의계산을 해 보기로 했어요. 공시가격 26억이 넘는 집은 직접 살아도 더 낼 수 있으니까요.'),
        C('세 남매 정리', [('첫째 · 20억 · 20년 거주', '종부세 {줄어듦} · 공제 그대로', 'green'),
                       ('둘째 · 20억 · 세 줌', '종부세 [그대로 12억] · 2029년 공제 16%', 'red'),
                       ('막내 · 두 채', '2027년 양도 {+5%p} · 2028년 +10%p', 'orange')],
          '한눈에 정리하면 이래요. 첫째는 덜 내고, 둘째는 공제 혜택이 줄고, 막내는 시기가 중요해졌어요.'),
        A('an older korean man talking with a tax advisor across a desk, both seen from the side, documents blurred, warm office light',
          '그리고 셋 다 같은 약속을 했어요. 시행령이 나오면 한 번 더 확인하고 결정하자. 실거주 기준 한 줄이 결과를 바꿀 수 있으니까요.'),
    ]),
    ch('흔한 착각', '착각', '흔한 [착각] 4가지', 'Four Common Myths', SRC_NA, [
        CL('이번 세법에 대한 흔한 착각', [dict(text='올해 고지서도 14억으로 바뀐다', mark='x'), dict(text='양도세 다주택 중과가 없어졌다', mark='x'),
                                    dict(text='오래 가지고만 있으면 공제는 그대로다', mark='x'), dict(text='이제 모든 게 다 정해졌다', mark='x')],
           '마지막으로 흔한 착각 네 가지예요. 단톡방에서 실제로 나온 말들이에요.'),
        A('an envelope on a wooden table next to reading glasses, warm lamp light, no text',
          '첫째가 "올해 고지서도 줄겠네" 했는데, 아니에요. 올해 고지서는 그대로예요. 막내가 "이제 중과 없지?" 했는데, 양도세 중과는 없어진 게 아니라 2028년까지 낮춘 거예요.'),
        A('an hourglass on a wooden shelf with sand running, soft side light',
          '둘째가 "10년 가졌으니 괜찮겠지" 했는데, 2029년부터는 가진 기간이 아니라 산 기간이에요. 그리고 누군가 "이제 다 정해졌네" 했는데, 세부 기준은 아직 시행령이 남았어요.'),
    ]),
    ch('마무리', '마무리', '도장은 [천천히]', 'Facts First', SRC_NA, [
        CL('내년에 바뀌는 5가지', [dict(text='종부세 공제: 사는 집 14억 · 안 사는 집 12억', right='2027', right_color='green'),
                              dict(text='계산 비율 바닥 60% → 70%', right='비싼 집 주의', right_color='red'),
                              dict(text='종부세 다주택 중과 폐지 → 집값 합계 기준', right='2028', right_color='navy'),
                              dict(text='양도세 중과 2027 +5·10%p, 2028 +10·15%p', right='시기', right_color='orange'),
                              dict(text='장기보유 공제 → 산 기간 중심, 한도 생김', right='2028~', right_color='red')],
           '정리할게요. 사는 집 14억, 계산 비율 70%, 몇 채보다 얼마, 2027년이 가장 낮은 양도세 중과, 그리고 산 기간 중심의 장기보유 공제.'),
        A('an older korean couple smiling at a dining table with cups of tea, a sense of relief, warm evening light',
          '내년부터 세금의 질문이 바뀌어요. 몇 채를 가졌느냐보다, 그 집에 실제로 사느냐, 그리고 집값이 얼마냐.'),
        A('a korean family living room at night with warm light and a smartphone lying face down on the coffee table',
          '여러분은 세 남매 중 누구와 가장 비슷하세요? 첫째, 둘째, 막내 중 하나만 댓글로 남겨 주세요.'),
        A('a korean grandmother holding her grandchild\'s hand walking out of a building into bright sunlight, seen from behind',
          '둘째처럼 집을 세 주고 다른 데 사는 가족이 있다면 이 영상을 꼭 보내 주세요. 2029년 전에 알아야 몇천만 원이 달라집니다.'),
        dict(kind='title', title='다음 영상\n{매주 화·금 저녁 6시}', sub='구독하고 놓치지 마세요 · 도장찍기전에',
             voice='도장찍기전에는 매주 화요일과 금요일 저녁 6시에 새 영상으로 찾아옵니다. 도장은 천천히, 팩트는 먼저.'),
    ]),
]


HOST = 'a korean man in his early sixties with short gray hair, rimless glasses, navy cardigan over a white shirt'
meta = {
    'format': 'long', 'rate': '+30%', 'voice_style': 'M1', 'field': 'realestate',
    'script_version': 'v9 이야기형 (12/4 사장님 "너무 정보성 공부하는 느낌이라서 재미가 없어" → 세 남매 이야기·퀴즈 2개·대화체, 사실은 v1과 동일)',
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
        'title': '같은 20억 집, 사는 형과 세 준 동생 세금 갈린다 (2027 종부세 14억·양도세 중과 완화·장기보유공제 국회 통과)',
        'hook': ('같은 단지, 같은 평수, 같은 20억 아파트. 형은 직접 살고 동생은 세를 줬습니다. 12월 2일 국회를 통과한 세법으로 내년 고지서가 갈립니다.\n'
                 '동생은 팔 때 공제까지 48%에서 16%로 줄어듭니다. 세 남매 이야기로 내년에 바뀌는 다섯 가지를 정리했습니다(인물·금액은 가정).'),
        'covers': ['세 남매의 단톡방 — 같은 20억 집, 누가 더 낼까',
                   '같은 집, 다른 문턱 — 사는 집 14억, 세 준 집 12억',
                   '둘째의 사정 — 부득이하게 이사하면 최대 4년 인정',
                   '한강변 사장님의 반전 — 30억 집은 직접 살아도 더 낸다',
                   '막내의 두 채 — 2027년에 팔까, 2028년에 팔까',
                   '둘째의 두 번째 충격 — 장기보유 공제 48%가 16%로',
                   '몇 채보다 얼마 — 2028년 집값 합계 기준',
                   '부모님 댁과 조카 — 공동명의 자동 비교, 월세 공제 1,400만 원',
                   '세 남매의 결정',
                   '흔한 착각 4가지'],
        'as_of': '2026년 12월 2일 국회 본회의 의결 기준(시행령 미정 부분 있음)',
        'sources': ['국회 본회의 의결 세법 개정안(2026.12.2) — 종합부동산세법·소득세법 등',
                    '이투데이(2026.12.3) · 국세신문(2026.12.3) · 파이낸셜뉴스(2026.12.2) · 세정일보(2026.12.1) 보도'],
        'comment_question': '여러분은 세 남매 중 누구와 가장 비슷하세요? 첫째, 둘째, 막내 중 하나만 댓글로 남겨 주세요.',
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
