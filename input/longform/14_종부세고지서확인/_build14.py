import json, os, sys
sys.stdout.reconfigure(encoding='utf-8')
OUT = r'C:\shorts_auto\input\longform\14_종부세고지서확인'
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


SRC_NTS = '출처: 국세청·재정경제부 2026년 종합부동산세 고지 발표(2026.11.26)'
SRC_LAW = '출처: 종합부동산세법 · 국세청 종합부동산세 안내'
chapters = [
    ch('인트로', '고지서', '고지서 [받으셨나요]', 'Your Tax Notice', SRC_NTS, [
        A('an older korean man in his sixties standing at an apartment mailbox area holding an opened envelope, worried expression, seen from the side, soft hallway light',
          '올해 종부세 고지서를 처음 받으신 분이라면, 12월 15일 전에 꼭 확인할 곳이 다섯 군데 있습니다. 하나만 빠져 있어도 세금이 몇십만 원씩 더 나올 수 있어요.'),
        A('a quiet korean apartment living room at night, an envelope and reading glasses on a low wooden table, warm lamp light, no people',
          '고지서는 나라가 계산해서 보내 주니까, 다 맞겠지 하고 그냥 내시는 분이 많아요. 그런데 나라가 모르는 사정은 계산에 들어가지 않습니다.'),
        A('a korean couple in their sixties sitting together at a dining table looking at a paper, one pointing at it, warm evening light, seen from a distance',
          '같은 집, 같은 공시가격인데도 고지서 금액이 다른 집이 있어요. 그 차이가 어디서 나는지, 내기 전에 바로잡는 방법까지 차례로 짚어 볼게요.'),
        Q('오늘 영상의 기준', '{2026년 11월 26일} 국세청 고지 발표 기준\n현행 종합부동산세법 · [정부 개편안은 제외]\n사례 금액은 이해를 돕는 가정입니다', '국세청 · 재정경제부',
          '오늘 내용은 11월 26일 국세청 발표와 지금 시행 중인 법 기준이에요. 국회에서 논의 중인 내년 개편안은 넣지 않았고, 사례 금액은 이해를 돕기 위한 가정입니다.'),
    ]),
    ch('올해 고지서가 늘어난 이유', '82만 명', '올해 [82만 명]', 'Why More Notices This Year', SRC_NTS, [
        N('2026년 종부세 고지', 82, '만 명', '총 6조 원 고지', '주택분 약 73만 명 · 토지분 약 11만 명 (중복 제외)', 'red',
          '올해 종부세 고지서를 받은 사람은 82만 명이에요. 작년보다 19만 명 늘었습니다.'),
        N('1세대 1주택자', 23.1, '만 명', '작년보다 53% 증가', '1주택자 세액은 118% 증가 · 평균 158만 6천 원', 'red',
          '특히 집 한 채만 가진 분이 23만 명으로, 작년보다 절반 넘게 늘었어요. 세액은 두 배 넘게 뛰었습니다.'),
        A('a wide view of seoul apartment complexes along the han river on a clear autumn afternoon, soft golden light',
          '이유는 하나예요. 서울 아파트 공시가격이 올해 18.6% 올랐습니다. 공시가격이 오르면 종부세 문턱을 넘는 집이 늘어나요.'),
        A('a korean grandmother sitting by a window in a modest apartment holding a cup of tea, looking outside, soft daylight',
          '그래서 올해는 집 한 채뿐인데 처음으로 고지서를 받은 분이 많아요. 처음 받으면 무엇을 봐야 할지 모르는 게 당연합니다.'),
        A('a calm korean tax office lobby with a row of empty waiting chairs and a number ticket machine, morning light, no readable signs',
          '그리고 국세청도 말해요. 고지된 숫자는 확정이 아니라고요. 특례를 신청하는 분이 많아서, 최종 세액은 보통 고지 때보다 줄어듭니다.'),
    ]),
    ch('종부세는 어떤 세금인가', '어떤 세금', '종부세는 [어떤 세금]', 'What This Tax Is', SRC_LAW, [
        A('a korean city hall building and a national government building seen across a wide plaza, clear morning, no signs',
          '처음 받으신 분을 위해 짧게 짚을게요. 재산세는 7월과 9월에 시청이나 구청이 걷고, 종부세는 12월에 나라가 한 번 더 걷는 세금이에요.'),
        A('a wall calendar turned to june with soft morning light on a kitchen wall, blurred numbers, no people',
          '기준일은 6월 1일이에요. 6월 1일에 집을 가진 사람이 그해 재산세와 종부세를 모두 냅니다. 6월 2일에 산 집은 올해 종부세가 없어요.'),
        A('a tall measuring stick standing beside a row of small house models of different heights on a table, side light',
          '그리고 공시가격이 기준선을 넘는 부분에만 매겨요. 한 채면 12억, 그 외에는 9억을 넘는 부분입니다. 공시가격은 시세의 70% 안팎이라, 공시가격 12억이면 시세로는 17억 원 안팎이에요.'),
        N('예: 공시가격 13억 → 15.4억 (18.6% 상승)', 3.4, '배', '12억을 넘는 부분 1억 → 3.4억', '(예시 금액 · 가정) 한 채 기준', 'red',
          '그래서 공시가격이 조금만 올라도 세금은 훨씬 많이 올라요. 13억짜리 집이 18.6% 오르면, 12억을 넘는 부분은 1억에서 3억 4천만 원으로 3배 넘게 커집니다.'),
    ]),
    ch('고지서 읽는 순서', '읽는 순서', '고지서 [읽는 법]', 'How to Read the Notice', SRC_LAW, [
        A('a large stone staircase with seven wide steps leading up to a building entrance, morning light, no people',
          '고지서는 계단 일곱 개로 읽으면 쉬워요. 위에서부터 한 칸씩 내려가면 됩니다.'),
        C('종부세 계산 순서', [('① 공시가격 합계', '내 집들의 공시가격을 더함', 'navy'),
                            ('② 공제 빼기', '1세대 1주택 12억 · 그 외 9억', 'green'),
                            ('③ 60% 곱하기', '공정시장가액비율 60%', 'orange')],
          '먼저 내 집 공시가격을 모두 더하고, 거기서 공제를 빼요. 집 한 채면 12억, 그 외에는 9억입니다. 남은 금액에 60%를 곱합니다.'),
        C('그다음', [('④ 과세표준', '여기에 세율을 곱함 · 0.5%부터', 'orange'),
                   ('⑤ 재산세 겹친 몫 빼기', '같은 부분에 두 번 안 매김', 'green'),
                   ('⑥ 세액공제', '1주택자 나이·보유 기간 · 최대 80%', 'green'),
                   ('⑦ 농어촌특별세', '종부세의 20%가 더 붙음', 'red')],
          '이게 과세표준이고, 여기에 세율을 곱해요. 재산세와 겹친 몫을 빼고, 한 채짜리는 나이와 보유 기간 공제를 받고, 마지막으로 농어촌특별세 20%가 붙습니다.'),
        N('예시: 공시가격 18억 원, 집 한 채', 3.6, '억 원', '과세표준 (18억 - 12억) × 60%', '(예시 금액 · 가정) 공제 9억으로 잘못 잡히면 5.4억', 'orange',
          '예를 들어 공시가격 18억 원짜리 집 한 채라면, 12억을 빼고 60%를 곱해 과세표준은 3억 6천만 원이에요.'),
        A('a single wooden domino standing at the front of a long row of dominoes on a dark table, dramatic side light',
          '이 일곱 칸 중에 내가 직접 챙겨야 하는 칸이 있어요. 나라가 내 사정을 몰라서 비워 두는 칸입니다. 지금부터 다섯 곳을 볼게요.'),
    ]),
    ch('확인 1: 한 채로 계산됐나', '확인 1', '12억이냐 [9억]이냐', 'Check 1: Counted as One Home?', SRC_LAW, [
        CMP('같은 18억 원 집이라도', ('1세대 1주택으로 계산', ['공제 {12억}', '과세표준 3.6억', '나이·보유 공제 {가능}'], 'green'),
            ('그 외로 계산', ['공제 [9억]', '과세표준 5.4억', '나이·보유 공제 [없음]'], 'red'),
            '첫째, 내 집이 1세대 1주택으로 계산됐는지 보세요. 한 채로 계산되면 공제가 12억이고, 아니면 9억이에요. 과세표준이 1억 8천만 원이나 차이 납니다.'),
        A('a korean apartment complex at dusk with one window warmly lit among many dark ones, wide view',
          '게다가 한 채로 인정받아야 뒤에 나올 나이 공제와 보유 기간 공제도 받을 수 있어요. 첫 단추가 가장 중요합니다.'),
        A('two separate small houses on opposite sides of a quiet country road at sunset, seen from a distance',
          '그런데 실제로는 한 채인데 고지서에 두 채로 잡히는 경우가 있어요. 나라는 내 명의의 집 숫자만 보기 때문입니다.'),
        A('an older korean man looking at his smartphone on a bench in an apartment courtyard, autumn leaves, soft light, screen facing away',
          '고지서나 홈택스에서 1세대 1주택 특례가 적용됐는지부터 보세요. 적용이 안 됐다면 다음 장의 사정이 있는지 확인하시면 됩니다.'),
    ]),
    ch('확인 2: 주택 수에서 빠지는 집', '확인 2', '빠지는 [집]', 'Check 2: Homes That Do Not Count', SRC_LAW, [
        C('신청하면 한 채로 봐 주는 경우', [('일시적 2주택', '새 집 산 뒤 정해진 기간 안에 옛 집을 처분', 'green'),
                                     ('상속받은 집', '일정 요건이면 주택 수에서 제외', 'green'),
                                     ('지방 저가주택', '수도권·광역시 밖 공시가격 낮은 집', 'green')],
          '둘째, 주택 수에서 빼 주는 집이 있는지 보세요. 이사하려고 잠깐 두 채가 된 경우, 부모님께 물려받은 집, 그리고 지방의 공시가격 낮은 집 한 채가 대표적이에요.'),
        A('a small traditional korean country house with a tiled roof on a hillside in autumn, soft afternoon light, no people',
          '인구감소지역의 공시가격 4억 원 이하 집을 한 채 더 산 경우도, 올해 말까지 산 집이라면 한 채로 봐 주는 특례가 있어요.'),
        A('a moving box half packed in an empty bright apartment room, morning light, no people',
          '문제는 이 특례들이 저절로 적용되지 않는다는 거예요. 내가 신청해야 나라가 압니다.'),
        A('a korean woman in her fifties looking at a calendar on a kitchen wall, seen from behind, soft window light',
          '신청 기간은 원래 9월이었어요. 그때 놓쳤다면 고지서에는 두 채로 계산돼 있을 가능성이 큽니다. 놓친 분도 방법이 있으니, 끝까지 봐 주세요.'),
    ]),
    ch('확인 3: 부부 공동명의', '확인 3', '부부 [공동명의]', 'Check 3: Joint Ownership', SRC_LAW, [
        CMP('부부 공동명의 집 한 채', ('각자 계산', ['한 사람당 공제 9억', '합치면 {18억}', '나이·보유 공제 없음'], 'navy'),
            ('한 채 특례 신청', ['공제 12억', '나이·보유 공제 {최대 80%}', '한 사람이 냄'], 'green'),
            '셋째, 부부가 같이 가진 집 한 채라면 두 가지 중 고를 수 있어요. 각자 9억씩 빼서 합쳐 18억을 공제받거나, 한 채 특례를 신청해서 12억 공제와 나이·보유 공제를 받는 거예요.'),
        A('an older korean couple in their seventies walking side by side in a quiet apartment park, seen from behind, autumn afternoon',
          '공시가격이 18억 원을 넘고, 나이가 많고 오래 가지고 계신 부부라면 한 채 특례 쪽이 유리할 수 있어요. 젊고 보유 기간이 짧으면 각자 계산이 유리합니다.'),
        A('a brass balance scale on a wooden table with two identical small house models on each side, soft side light',
          '이것도 신청해야 바뀌어요. 우리 집은 어느 쪽이 덜 나오는지, 홈택스 모의계산으로 두 가지를 다 넣어 보시면 바로 비교됩니다.'),
    ]),
    ch('확인 4: 나이·보유 공제', '확인 4', '최대 [80%] 공제', 'Check 4: Age and Holding Credit', SRC_LAW, [
        C('1세대 1주택 세액공제 (6월 1일 기준)', [('나이', '60세 20% · 65세 30% · 70세 40%', 'green'),
                                           ('보유 기간', '5년 20% · 10년 40% · 15년 50%', 'green'),
                                           ('합계 한도', '두 가지 합쳐 최대 80%', 'orange')],
          '넷째, 나이와 보유 기간 공제가 맞게 들어갔는지 보세요. 60세면 20%, 70세면 40%, 오래 가질수록 최대 50%, 둘을 합쳐 80%까지 깎아 줍니다.'),
        N('예: 만 65세 · 15년 보유', 80, '%', '세액공제 (30% + 50%)', '(예시) 산출세액이 100이면 20만 냄', 'green',
          '예를 들어 만 65세에 15년을 가지셨다면 30%와 50%를 더해 80%예요. 계산된 세금의 5분의 1만 내면 됩니다.'),
        A('an old family photo album open on a wooden table next to reading glasses, warm lamp light, photos blurred',
          '나이와 기간은 올해 6월 1일을 기준으로 세요. 6월 2일에 생일이 지났다면 올해는 한 단계 아래로 계산됩니다.'),
        A('an older korean man carefully reading a document with a magnifying glass at a desk, seen from the side, document blurred',
          '집을 팔았다가 다시 샀거나, 증여로 받은 집이면 보유 기간이 처음부터 다시 세어질 수 있어요. 내 생각과 고지서의 기간이 맞는지 꼭 보세요.'),
    ]),
    ch('확인 5: 작년보다 너무 올랐다면', '확인 5', '세부담 [상한]', 'Check 5: The Cap', SRC_LAW, [
        A('a steep road climbing a hill with a guardrail along the edge, misty morning, no cars',
          '다섯째, 작년보다 세금이 너무 많이 올랐다면 상한선을 확인하세요.'),
        N('세부담 상한', 150, '%', '작년 보유세의 1.5배까지', '재산세 + 종부세 합계 기준 · 개인', 'orange',
          '집에 매기는 재산세와 종부세를 합친 금액은, 작년의 1.5배를 넘지 않게 막아 두는 장치가 있어요.'),
        A('an older korean woman comparing two papers side by side at a kitchen table, papers blurred, warm light',
          '작년 고지서가 있다면 옆에 놓고 비교해 보세요. 공시가격이 많이 올랐어도, 세금이 작년의 1.5배를 훌쩍 넘었다면 확인해 볼 이유가 있습니다.'),
    ]),
    ch('놓쳤다면, 15일 전에', '바로잡기', '[15일] 전에 바로잡기', 'Fix It Before the 15th', '출처: 국세청 보도자료 · 종합부동산세법 · 국세기본법', [
        TL('바로잡을 수 있는 날짜', [('9월 16~30일', '특례·합산배제 신청 (지남)', 'navy'),
                              ('12월 1~15일', '[신고]로 바로잡기', 'red', True),
                              ('그 뒤', '경정청구', 'orange')],
           '9월에 신청을 놓쳤다면, 12월 1일부터 15일까지 종부세를 직접 신고하면서 특례를 넣을 수 있어요. 고지서 대신 내가 계산한 금액으로 내는 방법입니다.'),
        A('a korean tax office service counter seen from the waiting area, a staff member helping an older visitor, both seen from behind, soft light, no readable signs',
          '혼자 하기 어려우면 세무서에 전화하거나 직접 가 보세요. 홈택스에서도 신고할 수 있습니다.'),
        A('an envelope being placed into a wooden drawer, close up, soft light, no text',
          '이미 고지서대로 다 내 버렸다고요? 그래도 끝이 아니에요. 경정청구라는 절차로 더 낸 세금을 돌려받을 길이 있습니다.'),
        A('a calm older korean man in a cardigan smiling slightly while putting away his phone, living room, warm light',
          '다만 내기 전에 바로잡는 게 가장 쉬워요. 낸 뒤에 돌려받으려면 서류와 시간이 더 듭니다. 그래서 15일이 중요합니다.'),
    ]),
    ch('한 번에 내기 어렵다면', '분납·유예', '나눠 내기 · [미뤄 내기]', 'Split or Defer', SRC_LAW, [
        C('분납 (나눠 내기)', [('250만 원 넘으면', '나눠 낼 수 있음', 'green'),
                            ('500만 원 이하', '250만 원 넘는 부분을 나중에', 'green'),
                            ('500만 원 넘으면', '절반까지 나중에', 'green')],
          '세금이 250만 원을 넘으면 나눠 낼 수 있어요. 500만 원 이하면 250만 원을 넘는 부분을, 그보다 많으면 절반까지 6개월 뒤에 내면 됩니다.'),
        A('a calendar page for june on a kitchen wall with a single day circled in pen, blurred numbers, soft morning light',
          '15일까지 신청하면 나머지는 내년 6월 중순까지 내면 돼요. 이자도 붙지 않습니다.'),
        CL('납부유예 (집 팔 때까지 미루기)', [dict(text='1세대 1주택자'), dict(text='만 60세 이상 또는 5년 이상 보유'),
                                     dict(text='총급여 7천만 원 이하 (또는 종합소득 6천만 원 이하)'),
                                     dict(text='올해 종부세 100만 원 초과')],
           '소득은 적은데 집 한 채 때문에 세금이 부담된다면 납부유예도 있어요. 이 네 가지를 모두 갖추면, 집을 팔거나 물려줄 때까지 미룰 수 있습니다.'),
        A('a quiet korean residential street in winter with a single older person walking away, soft overcast light',
          '다만 담보를 맡겨야 하고, 미룬 기간만큼 이자에 해당하는 금액이 붙어요. 신청은 12월 12일까지입니다. 15일이 아니니 주의하세요.'),
    ]),
    ch('늦게 내면', '늦으면', '하루만 늦어도 [3%]', 'If You Pay Late', '출처: 국세기본법(납부지연가산세)', [
        N('기한 다음 날', 3, '%', '바로 붙는 가산세', '그 뒤 하루 0.022%씩 더 (고지세액 기준)', 'red',
          '15일을 넘기면 바로 3%가 붙어요. 그 뒤로는 하루에 0.022%씩 더 쌓입니다.'),
        N('예: 고지세액 200만 원', 6, '만 원', '하루 늦어도 붙는 금액', '(예시 금액 · 가정) 200만 원 × 3%', 'red',
          '200만 원이면 하루만 늦어도 6만 원이 더 나와요. 나눠 내기나 유예를 몰라서 그냥 늦게 내는 게 가장 손해입니다.'),
        A('an older korean woman paying at a bank teller window, seen from behind, soft light, no readable signs',
          '돈이 모자라면 늦게 내지 말고, 먼저 나눠 내기를 신청하세요. 카드로도 낼 수 있지만 카드 수수료가 붙습니다.'),
    ]),
    ch('네 집의 고지서', '네 집', '네 집의 [고지서]', 'Four Households', '출처: 종합부동산세법 (사례는 이해를 돕는 가정)', [
        A('four different korean apartment front doors in a row in a bright hallway, each with a different doormat, no people, no numbers',
          '이제 네 집의 경우로 다시 볼게요. 모두 이해를 돕기 위해 만든 가정이에요.'),
        A('stacked moving boxes in the hallway of a korean apartment, a younger couple carrying a box seen from behind, morning light',
          '첫째 집은 이사를 하면서 새 집을 먼저 샀어요. 옛 집은 아직 팔리지 않아 6월 1일에 잠깐 두 채였죠. 9월에 신청을 안 해서 고지서는 두 채로 계산돼 나왔습니다. 12월 15일 전에 신고하면서 일시적 2주택을 넣으면 한 채로 다시 계산됩니다.'),
        A('an old traditional korean house in the countryside with a wooden gate, late autumn, soft light, no people',
          '둘째 집은 서울에 사는 집이 한 채 있고, 올해 시골의 부모님 집을 물려받았어요. 상속받은 집은 요건이 맞으면 주택 수에서 빼 줍니다. 이것도 신청해야 해요.'),
        A('an older korean man in his late sixties reading a newspaper in a sunlit armchair, peaceful, seen from the side',
          '셋째 집은 만 65세, 같은 집에 15년을 사셨어요. 고지서에 나이 공제 30%와 보유 공제 50%가 둘 다 들어갔는지만 보면 됩니다. 하나라도 빠졌다면 세무서에 확인하세요.'),
        N('넷째 집: 고지세액 300만 원', 50, '만 원', '내년 6월까지 미룰 수 있는 금액', '(예시 금액 · 가정) 500만 원 이하 → 250만 원 넘는 부분', 'green',
          '넷째 집은 고지서에 300만 원이 나왔어요. 15일까지 250만 원만 내고, 나머지 50만 원은 내년 6월에 내도 됩니다. 이자는 없어요.'),
    ]),
    ch('어디서 확인하나', '확인 방법', '어디서 [확인]하나', 'Where to Check', '출처: 국세청 · 국토교통부 부동산 공시가격 알리미', [
        A('an older korean woman at home using a tablet on a kitchen table with reading glasses, screen facing away, warm light',
          '그럼 어디서 확인할까요? 먼저 고지서 뒷면이나 홈택스에서 세액 계산 내역을 볼 수 있어요. 공제 금액과 세액공제 비율이 적혀 있습니다.'),
        A('a korean apartment building facade at noon with clear blue sky, wide view, no signs',
          '내 집 공시가격은 국토교통부 부동산 공시가격 알리미에서 주소만 넣으면 나와요. 고지서의 공시가격과 같은지 맞춰 보세요.'),
        A('an older korean man talking on a phone at a window, calm expression, seen from the side, soft daylight',
          '혼자 보기 어려우면 국번 없이 126, 국세상담센터에 전화하시면 돼요. 고지서를 옆에 두고 전화하시면 훨씬 빠릅니다.'),
        A('a korean adult daughter sitting beside her elderly father at a dining table, both looking at a laptop screen facing away from camera, warm evening light',
          '자녀분이 홈택스에 익숙하다면 같이 보셔도 좋아요. 부모님 고지서를 10분만 같이 봐 드려도, 몇십만 원이 달라질 수 있습니다.'),
    ]),
    ch('흔한 착각 4가지', '착각', '흔한 [착각] 4가지', 'Four Common Myths', SRC_LAW, [
        CL('종부세 고지서에 대한 흔한 착각', [dict(text='나라가 계산했으니 무조건 맞다', mark='x'), dict(text='특례는 알아서 적용된다', mark='x'),
                                       dict(text='부부 공동명의는 언제나 유리하다', mark='x'), dict(text='내고 나면 돌려받을 방법이 없다', mark='x')],
           '정리하면 이 네 가지가 흔한 착각이에요. 짧게 다시 볼게요.'),
        A('a stack of envelopes on a doormat inside an apartment entrance, soft morning light, no text',
          '첫째, 나라가 계산했으니 맞다. 계산은 맞아도, 나라가 모르는 내 사정은 빠져 있어요.'),
        A('a closed wooden door with a key left in the lock, close up, warm light',
          '둘째, 특례는 알아서 된다. 아니에요. 일시적 2주택, 상속주택, 공동명의 특례는 신청해야 됩니다.'),
        A('two identical cups of tea on a wooden table, one full and one half empty, soft light',
          '셋째, 공동명의는 언제나 유리하다. 나이 많고 오래 가진 부부라면 한 채 특례가 덜 나올 수 있어요.'),
        A('a hand placing a receipt back into an envelope on a desk, receipt blurred, warm lamp light',
          '넷째, 내면 끝이다. 경정청구로 돌려받을 수 있어요. 다만 내기 전이 훨씬 쉽습니다.'),
    ]),
    ch('마무리', '마무리', '도장은 [천천히]', 'Facts First', SRC_NTS, [
        CL('15일 전에 확인할 5곳', [dict(text='1세대 1주택으로 계산됐나', right='12억/9억', right_color='red'),
                                dict(text='주택 수에서 빠질 집이 있나', right='신청 필요', right_color='orange'),
                                dict(text='부부 공동명의라면 어느 쪽이 덜 나오나', right='모의계산', right_color='navy'),
                                dict(text='나이·보유 공제가 맞게 들어갔나', right='최대 80%', right_color='green'),
                                dict(text='작년의 1.5배를 넘지 않나', right='상한', right_color='orange')],
           '마지막으로 다섯 곳만 정리할게요. 한 채로 계산됐는지, 빠질 집이 있는지, 공동명의라면 어느 쪽이 나은지, 나이와 보유 공제, 그리고 작년의 1.5배 상한.'),
        A('an older korean couple smiling at a dining table with cups of tea, a sense of relief, warm evening light',
          '고지서는 나라가 보낸 계산서예요. 계산서를 확인하는 건 손님의 권리입니다. 확인한 집과 그냥 낸 집의 차이가 몇십만 원이 됩니다.'),
        A('a korean family living room at night with warm light and a smartphone lying face down on the coffee table',
          '올해 고지서, 작년보다 얼마나 늘었나요? 처음 받으셨나요? 댓글로 남겨 주세요.'),
        A('a korean grandmother holding her grandchild\'s hand walking out of a building into bright sunlight, seen from behind',
          '올해 처음 종부세 고지서를 받은 부모님이나 지인이 계시다면 이 영상을 꼭 보내 주세요. 15일 전에 보셔야 합니다. 도움이 되셨다면 좋아요 한 번 눌러 주세요.'),
        dict(kind='title', title='다음 영상\n{매주 화·금 저녁 6시}', sub='구독하고 놓치지 마세요 · 도장찍기전에',
             voice='도장찍기전에는 매주 화요일과 금요일 저녁 6시에 새 영상으로 찾아옵니다. 도장은 천천히, 팩트는 먼저.'),
    ]),
]

HOST = 'a korean man in his early sixties with short gray hair, rimless glasses, navy cardigan over a white shirt'
meta = {
    'format': 'long', 'rate': '+30%', 'voice_style': 'M1', 'field': 'realestate',
    'script_version': 'v8 (11/29 사장님 \'ㄱㄱ\' — 종부세 고지서 확인법, 10~13분, 검색어 제목, 첫 10초에 썸네일 약속)',
    'privacy': 'private',
    'fact_check': (
        '2026-11-29 확인. [고지] 국세청·재정경제부 11/26 발표: 총 81.7만 명(보도 82만)·6.0조 원, 작년 62.9만 명·5.3조(+19만 명, 인원 +30%, 세액 +13.7%). '
        '주택분 72.6만 명(+34.5%)·2.3조(+35.3%), 1세대 1주택 23.1만 명(+53.0%)·3,660억(+118.0%), 1주택 평균 158.6만 원, 개인 주택분 평균 199.4만 원. '
        '고지서 11/24부터 발송, 납부 12/15까지, 납부유예 신청 12/12까지(조세금융신문 tfmedia 209250, 국세신문 intn 3000541·3000554, 뉴스토마토, 세무사신문 taxtimes 272635). '
        '최종 세액은 특례 신청으로 고지분보다 줄어드는 게 통상(보도). [공시가] 2026 서울 공동주택 +18.60%(국토부 4/30, 롱폼 09 fact_check). '
        '[계산] 1세대 1주택 공제 12억·그 외 9억, 공정시장가액비율 60%, 세부담 상한 150%(개인), 1주택 세액공제 고령 60·65·70세 20·30·40% + 보유 5·10·15년 20·40·50%, 합산 한도 80%(롱폼 09 fact_check와 동일, 과세기준일 6/1). '
        '농어촌특별세 = 종부세액의 20%. 세율 2주택 이하 0.5%부터. 예시 18억: (18-12)×0.6=3.6억, 9억이면 (18-9)×0.6=5.4억(차이 1.8억). 세액은 재산세 중복분 공제 때문에 계산하지 않음. '
        '[특례] 일시적 2주택·상속주택·지방 저가주택·부부 공동명의 1주택은 신청 시 1세대 1주택으로 계산(국세청 안내, 9/16~30 신청). 인구감소지역 공시가 4억 이하 1채, 2026.12.31까지 취득분(조특법 71조의2, 쇼츠 #인구감소지역 영상과 동일). '
        '공동명의: 각자 9억(합 18억) vs 1주택 특례(12억+세액공제) 선택(서울신문 세테크 2026.6.8). 9월 놓친 경우 12/1~15 신고납부로 특례 반영(국세청 보도자료, 쇼츠 105와 동일). 경정청구 가능. '
        '[분납] 종부세법 20조: 250만 원 초과 시 분납, 500만 이하 250만 초과분·500만 초과 50% 이하, 납부기한 후 6개월 이내(이자 없음). '
        '[납부유예] 1세대 1주택·만 60세 이상 또는 5년 이상 보유·직전 총급여 7천만 이하 또는 종합소득 6천만 이하·주택분 종부세 100만 원 초과, 납세담보 제공, 양도·증여·상속 때까지, 이자상당가산액(2025 연 3.15%), 12/12까지(이투데이 브라보, 국세청). '
        '[가산세] 국세기본법 47조의4: 납부고지 후 미납 3% + 일 0.022%(고지세액 150만 원 미만은 일할분 미적용 → 대본은 \'그 뒤 하루 0.022%씩\'만, 예시 200만 원). '
        '카드 납부 가능·수수료 있음(금액 안 씀). [제외] 2027 정부 개편안(14억 등)은 국회 통과 전이라 넣지 않음.'),
    'thumbnail': {
        'style': 'v7', 'lines': ['"고지서 받았다면"', '[15일] 전에 볼 5곳'],
        'art_prompt': f'on the right third {HOST}, head and shoulders, alarmed expression with wide eyes looking at an opened envelope in his hand, his whole head visible with space above it; '
                      'on the left side a large red calendar page with the number 15 circled, and a small house model on a dark table, dark room with warm golden and red light',
        'shift_up': 0.06, 'brightness': 1.08},
    'thumbnail_b': {
        'style': 'v7', 'lines': ['"한 채뿐인데"', '종부세 [158만 원]?'],
        'art_prompt': f'on the right third {HOST}, head and shoulders, puzzled worried expression, his whole head visible with space above it; '
                      'on the left side a single modest korean apartment building at dusk with one warm lit window, a huge glowing red 3D arrow pointing upward behind it, dark moody sky',
        'shift_up': 0.06, 'brightness': 1.08},
    'upload': {
        'title': '종부세 고지서 2026 확인법, 12월 15일 전에 이 5곳 안 보면 더 냅니다 (1주택 특례·분납·납부유예)',
        'hook': ('올해 종부세 고지서를 처음 받으셨다면, 12월 15일 전에 꼭 확인할 곳이 다섯 군데 있습니다. 하나만 빠져도 세금이 몇십만 원씩 더 나올 수 있습니다.\n'
                 '올해 고지 82만 명, 집 한 채뿐인 분만 23만 명(작년보다 53% 증가). 나라가 모르는 내 사정은 내가 넣어야 계산에 들어갑니다.'),
        'covers': ['올해 고지서가 82만 장으로 늘어난 이유 — 서울 공시가격 18.6%',
                   '고지서를 일곱 계단으로 읽는 법 — 공시가격부터 농어촌특별세까지',
                   '확인 1: 12억이냐 9억이냐 — 한 채로 계산됐는지',
                   '확인 2: 주택 수에서 빠지는 집 — 일시적 2주택·상속주택·지방 저가주택',
                   '확인 3: 부부 공동명의 — 18억 공제와 한 채 특례 중 어느 쪽이 덜 나올까',
                   '확인 4: 나이·보유 공제 최대 80% — 6월 1일 기준',
                   '확인 5: 작년의 1.5배 상한',
                   '9월에 놓쳤다면 — 12월 15일 전에 바로잡는 법',
                   '한 번에 내기 어렵다면 — 분납 250만 원, 납부유예 12월 12일',
                   '하루만 늦어도 3% — 늦게 내는 게 가장 손해',
                   '흔한 착각 4가지'],
        'as_of': '2026년 11월 26일 국세청 종합부동산세 고지 발표 · 현행 종합부동산세법 기준',
        'sources': ['국세청·재정경제부 2026년 종합부동산세 고지 발표(2026.11.26)',
                    '종합부동산세법(공제·세액공제·세부담 상한·분납·납부유예)',
                    '국세기본법 제47조의4(납부지연가산세)',
                    '국토교통부 2026년 공동주택 공시가격(2026.4.30)',
                    '조세금융신문 · 국세신문 · 세무사신문 · 뉴스토마토 · 이투데이 보도(2026.11)'],
        'comment_question': '올해 종부세 고지서, 작년보다 얼마나 늘었나요? 처음 받으셨나요? 댓글로 남겨 주세요.',
        'hashtags': ['#종부세', '#종합부동산세', '#종부세고지서', '#종부세납부', '#종부세분납', '#납부유예', '#1주택자', '#1세대1주택',
                     '#부부공동명의', '#공시가격', '#보유세', '#세액공제', '#일시적2주택', '#상속주택', '#5060', '#부동산세금'],
        'tags': ['종부세', '종합부동산세', '종부세 고지서', '종부세 고지서 확인', '종부세 납부기간', '종부세 분납', '종부세 납부유예', '종부세 계산방법',
                 '종부세 1주택', '1세대 1주택 특례', '종부세 공동명의', '부부 공동명의 종부세', '종부세 세액공제', '고령자 세액공제', '장기보유 세액공제',
                 '종부세 상한', '일시적 2주택 종부세', '상속주택 종부세', '지방 저가주택', '합산배제', '종부세 경정청구', '납부지연가산세',
                 '2026 종부세', '공시가격 상승', '보유세', '5060 재테크', '도장찍기전에'],
        'publish_slot': '18:00 KST'},
    'chapters': chapters,
}
json.dump(meta, open(os.path.join(OUT, 'meta.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
scenes = [s for c in chapters for s in c['scenes']]
chars = sum(len(s['voice']) for s in scenes)
arts = sum(1 for s in scenes if s['kind'] == 'art')
print(f'chapters {len(chapters)} scenes {len(scenes)} art {arts} chars {chars} (~{chars/8.1/60:.1f}분 @8.1자/초)')
