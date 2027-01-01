"""롱폼 23 — 집, 지금 팔까? 기다릴까? (질문 7개 참여형, 화 1/5 18:00). 12/26 데스크톱 작성.
목소리는 대본.md의 '> ' 줄을 순서대로 읽는다(대본을 고치면 다시 실행). 화면은 아래 목록이 순서대로 짝이 된다."""
import json, os, re, sys
sys.stdout.reconfigure(encoding='utf-8')
OUT = os.path.dirname(os.path.abspath(__file__))
md = open(os.path.join(OUT, '대본.md'), encoding='utf-8').read()
VO = [[l[2:].strip() for l in c.split('\n') if l.startswith('> ')] for c in re.split(r'\n## ', md)[1:]]
K = 'korean'


def A(p, **k): return dict(kind='art', image_prompt=p, **k)
def QT(h, t, c=''): return dict(kind='quote', heading=h, text=t, cite=c)
def N(h, amt, unit, label, note, color='gold'): return dict(kind='number', heading=h, amount=amt, unit=unit, label=label, note=note, color=color)
def CMP(h, l, r, **k): return dict(kind='compare', heading=h, **k, left=dict(title=l[0], lines=l[1], color=l[2]), right=dict(title=r[0], lines=r[1], color=r[2]))
def TL(h, pts): return dict(kind='timeline', heading=h, points=[dict(date=a, label=b, active=i == len(pts) - 1, color=c) for i, (a, b, c) in enumerate(pts)])
def CL(h, items): return dict(kind='checklist', heading=h, items=items)
def SG(h, *l): return dict(kind='signal', heading=h, lamps=[dict(color=c, text=t, note=n) for c, t, n in l])
def QZ(q, o, **k): return dict(kind='quiz', question=q, options=o, **k)
def SPLIT(mark, *scs): return ('split', mark, scs)  # 한 줄을 mark 뒤에서 잘라 여러 장면으로


CARD1 = 'checklist notice early, own artwork made by 점검표/_scene.py, do not generate'
CARD = 'checklist notice, own artwork made by 점검표/_scene.py, do not generate'  # 그림은 _scene.py가 만들어 넣는다(AI로 뽑지 말 것)

CH = [
 dict(title='질문 7개로 우리 집 찾기', tag='집, 지금 팔까 기다릴까', art_title='지금 팔까, [기다릴까]', art_en='Sell Now or Wait?', source='출처: 소득세법(2026.12.22 공포) · 사례 금액은 가정', v=[
  SPLIT('남긴 두 사람.',
        A('a korean woman and a korean man in their fifties standing side by side facing the viewer in front of a korean apartment complex at dusk, the left woman relaxed and smiling in soft green light, the right man shocked with a hand on his forehead in deep red light, symmetrical split composition', title='', en=''),
        CMP('집 한 채를 팔아 똑같이 2억을 남겼다', ('이 사람', ['세금', '{0원}'], 'green'), ('저 사람', ['세금 약', '[1억 3,000만 원]'], 'red'))),
  CMP('차이는 딱 한 달', ('2년을 채우고 팔면', ['{0원}'], 'green'), ('1년 11개월에 팔면', ['약 [1억 3,000만 원]'], 'red'), note='12억 이하 한 채 가정 · 살 때 규제지역이었다면 2년 거주도 필요 · 지방소득세 포함'),
  A('a middle-aged korean couple seen from behind standing on a small hill at dusk, looking at a large korean apartment complex with warm lit windows', title='지금 팔까, [기다릴까]', en='Sell Now or Wait?'),
  SPLIT('필요 없습니다.',
      A('a classic traffic light with exactly three round lamps, red on top glowing brightly, yellow in the middle dark, green at the bottom glowing brightly, standing in the center of the frame at dusk, a korean apartment tower on the left lit in deep red light, another korean apartment tower on the right lit in green light, symmetrical split composition', clip='1_손가락'),
        A(CARD1, title='', en='')),
  SPLIT('판 두 집이 있어요.|팔린 두 집이 있어요.',
        CMP('똑같이 20억에 팔린 두 집', ('이 집', ['세금 {?}'], 'navy'), ('저 집', ['세금 {?}'], 'navy')),
        CMP('똑같이 20억에 팔린 두 집', ('이 집', ['세금 약', '{800만 원}'], 'green'), ('저 집', ['세금 약', '[6,400만 원]'], 'red'))),
  A('two identical dark apartment front doors side by side in a clean modern korean corridor, a soft green glow leaking under the left door and a soft red glow leaking under the right door, symmetrical', title='지금 팔까, [기다릴까]', en='Sell Now or Wait?'),
  QT('오늘 내용의 기준', '2026년 12월 22일 공포된\n{소득세법} 기준이에요.\n집값 전망은 말하지 않습니다.', '사례 금액은 모두 이해를 돕기 위한 가정')]),
 dict(title='질문 1: 우리 집은 몇 채?', tag='질문 1 / 7', art_title='질문 1 · [몇 채]인가', art_en='How Many Homes?', source='출처: 소득세법 제88조·제89조, 시행령 제155조', v=[
  A('a korean three-generation family sitting around a wooden dining table at home counting on their fingers together, warm lamp light'),
  A('close-up of an open palm holding two modern silver house keys, bright modern korean apartment entrance blurred behind, warm light'),
  A('a young korean man looking out of the window of a small brick low-rise villa apartment in a korean neighborhood, evening light'),
  A('a strong middle-aged korean son carrying a large moving box into a bright home while his elderly korean parents walk beside him smiling with empty hands, soft daylight'),
  A('a korean middle-aged man standing alone in the yard of an old countryside korean house with a tiled roof, autumn afternoon light'),
  SG('우리 식구를 다 합쳐 몇 채?', ('green', '한 채', '질문 2는 듣기만 하셔도 돼요'), ('red', '두 채 이상', '손가락 하나 접으세요'))]),
 dict(title='질문 2: 두 채라면 어디, 언제, 어느 집부터?', tag='질문 2 / 7', art_title='질문 2 · [시계가 도는 집]', art_en='The Clock Is Ticking', source='출처: 소득세법 제95조·제104조, 시행령 제155조', v=[
  A('high aerial view over the dense apartment complexes of seoul with the han river, early evening, city lights turning on'),
  A('a large round wall clock without numerals in a dim korean living room, an apartment skyline visible through the window'),
  QZ('두 채 중 한 채를 팔아 5억을 남겼다면\n세금이 {가장 적은 해}는?', ['2027년', '2028년', '2029년'], pause=3),
  QZ('두 채 중 한 채를 팔아 5억을 남겼다면\n세금이 {가장 적은 해}는?', ['2027년', '2028년', '2029년'], answer=0, text='약 {2억 1,800만 원} (지방소득세 포함)'),
  TL('5억을 남기고 팔 때 내는 세금', [('2027년', '약 {2억 1,800만}', 'green'), ('2028년', '약 {2억 4,500만}', 'gold'), ('2029년', '약 [3억]', 'red')]),
  CMP('만 원을 남기면 세금은', ('2027년에 팔면', ['약 {4,400원}'], 'green'), ('2029년에 팔면', ['약 [6,000원]'], 'red')),
  QT('계약 전에 확인하세요', '낮은 세율을 받는 집의 조건은\n{시행령}에서 정해요.\n[산 지 얼마 안 된 집]은 빠질 수 있어요.', '소득세법 제104조 제8항 "보유기간 등을 고려하여 대통령령으로 정하는 주택"'),
  A('a korean man in his sixties standing at the end of a long old apartment corridor, thoughtful, back light from the window'),
  A('two small wooden house models of different sizes standing side by side on a dark table, a hand hesitating above them'),
  QZ('둘 다 팔 거라면\n{어느 집}을 먼저?', ['1억 남는 집', '5억 남는 집'], pause=3),
  CMP('첫 집을 팔 때 내는 세금 (2027년)', ('1억 남는 집 먼저', ['약 {2,600만 원}'], 'green'), ('5억 남는 집 먼저', ['약 [2억 1,800만 원]'], 'red')),
  A('a hand lifting away one small wooden house model from a table, leaving one larger house model alone under a warm spotlight'),
  A('a small moving truck parked on a korean street between two apartment buildings, a korean family of three standing beside it, morning light'),
  CMP('둘 다 조정대상지역일 때, 옛집을 파는 기한', ('8월 3일까지 계약', ['2026년 8월 3일까지', '계약금 냄', '{3년}'], 'green'), ('8월 4일부터 취득', ['2026년 8월 4일 이후', '새 집을 삼', '[2년]'], 'red')),
  SG('시계가 도는 집인가?', ('green', '해당 없음', '다음 질문으로'), ('red', '규제지역의 여러 채\n이사 기한이 도는 중', '손가락 하나 접으세요'))]),
 dict(title='질문 3: 팔면 12억이 넘을까?', tag='질문 3 / 7', art_title='질문 3 · [12억]', art_en='Over 1.2 Billion Won?', source='출처: 소득세법 제89조·제95조, 시행령 제160조', v=[
  A('a korean couple in their fifties sitting inside a small real estate office looking out of the window at apartment towers, side view'),
  CMP('한 채이고 조건을 채웠다면', ('산 값 → 판 값', ['3억 → 12억', '9억을 남김'], 'navy'), ('세금', ['{0원}'], 'green')),
  dict(kind='blocks', heading='한 채를 20억에 팔았다면, 남긴 돈 중에', total=10, on=4, off_label='{여섯 덩어리}는 세금 없음', on_label='[네 덩어리]만 계산', note='12억을 넘은 8억이 20억에서 차지하는 비율 = 10분의 4'),
  CMP('7억에 사서 13억에 판 한 채', ('남긴 돈', ['{6억}', '10년 보유 · 2년 거주'], 'navy'), ('2027년 세금', ['약 {200만 원}'], 'green')),
  A('an elderly korean couple smiling and drinking tea together on a sofa in a bright sunny apartment living room, relaxed mood'),
  SG('실제로 팔리는 값이 얼마인가?', ('green', '12억 이하', '질문 4의 조건만 확인'), ('red', '12억을 넘는다', '손가락 하나 접으세요'))]),
 dict(title='질문 4: 2년을 채웠나?', tag='질문 4 / 7', art_title='질문 4 · [2년]', art_en='Two Years', source='출처: 소득세법 제104조, 시행령 제154조', v=[
  A('close-up of a hand pointing at a blank wall calendar grid without any writing, warm desk lamp light', clip='2_달력'),
  A('an almost empty korean apartment room with a single folded blanket on the floor and moonlight through the window'),
  CMP('기준은 지금이 아니라 "살 때"', ('살 때 규제지역', ['2년 보유', '[+ 2년 거주]'], 'red'), ('살 때 규제 없음', ['{2년 보유만}'], 'green')),
  QZ('산 지 1년 11개월, 살 사람이 나타났다', ['지금 판다', '한 달 기다린다'], pause=3),
  N('2년이 안 된 집을 팔면', 60, '%', '남긴 돈에 매기는 세율', '1년 미만은 70% · 지방소득세 별도', 'red'),
  A('close-up of a hand holding a small wooden name stamp paused in midair above a blank desk, tense mood, red ink pad beside it', clip='3_도장'),
  A('moving boxes stacked in front of the entrance door of a brand new korean apartment, bright morning light'),
  A('a korean father carrying a travel bag and a mother holding hands with a small child, walking toward a bright hospital entrance at dusk, plain building without any letters, caring mood'),
  SG('2년 조건을 채웠나?', ('green', '채웠다', '다음 질문으로'), ('red', '아직이다', '팔지 말고 기다리라는 신호'))]),
 dict(title='질문 5: 그 집에서 몇 년 살았나?', tag='질문 5 / 7 · 가장 중요', art_title='질문 5 · [산 기간]', art_en='How Long Did You Live There?', source='출처: 소득세법 제95조·제103조 · 세액은 지방소득세 포함 가정 계산', v=[
  A('two identical dark apartment front doors in a korean corridor, only the left one open with warm golden light and family shoes at the entrance, the right one closed and dark'),
  CMP('둘 다 10억에 사서 10년 뒤 20억에', ('윗집', ['{10년} 내내 거주'], 'green'), ('아랫집', ['[2년] 거주', '8년은 세를 줌'], 'red')),
  N('윗집: 10년 거주', 800, '만 원', '20억에 팔 때 내는 세금 (약)', '2027년 양도 · 한 채 · 가정 계산', 'green'),
  N('아랫집: 2년 거주', 6400, '만 원', '20억에 팔 때 내는 세금 (약)', '2027년 양도 · 한 채 · 가정 계산', 'red'),
  A('a korean man seen from behind slowly climbing a long concrete outdoor staircase at dusk, each step glowing slightly brighter red toward the top'),
  TL('아랫집, 언제 파느냐에 따라', [('2027년', '약 {6,400만}', 'green'), ('2028년', '약 {9,100만}', 'gold'), ('2029년', '약 [1억 1,800만]', 'red')]),
  A('an empty unlived apartment room with dust floating in a beam of sunlight by the window, quiet lonely mood'),
  A('a korean mother marking the height of her smiling little son who stands straight against a white door frame at home, a few short horizontal pencil lines on the frame, warm sunlight'),
  CMP('10년 이상 산 한 채 · 30억 이하', ('2026년까지', ['250만 원 빼 줌'], 'navy'), ('2027년부터', ['{2,500만 원} 빼 줌'], 'green')),
  A('a happy korean couple unpacking moving boxes in a bright living room of their old apartment, afternoon sun'),
  CMP('아랫집을 2029년에 판다면', ('계속 세를 주면', ['약 [1억 1,800만]'], 'red'), ('2년 들어가 살면', ['약 {9,100만}'], 'green')),
  CMP('10년 보유 · 5년 거주한 집', ('2027년에 팔면', ['약 {4,400만 원}'], 'green'), ('2029년에 팔면', ['약 [7,700만 원]'], 'red')),
  QT('집을 비운 기간도 인정돼요', '직장·학교·치료 때문이라면\n{최대 4년}까지 산 것으로 인정\n(1년 이상 살던 집)', '2028년에 파는 집부터 · 자세한 사유는 시행령'),
  SG('그 집에서 얼마나 살았나?', ('green', '10년 이상', '세금 때문에 서두를 이유 없음'), ('red', '12억이 넘는데\n산 기간이 짧다', '오늘 가장 큰 빨간불'))]),
 dict(title='질문 6: 잔금을 언제 받나?', tag='질문 6 / 7', art_title='질문 6 · [잔금 날짜]', art_en='The Closing Date', source='출처: 지방세법 제114조, 소득세법 시행령 제162조, 종합부동산세법 제8조', v=[
  A('a fountain pen and a small wooden name stamp resting on a dark desk beside a blank calendar grid, soft lamp light, no writing'),
  CMP('그해 재산세·종부세는 누가?', ('5월 31일 잔금', ['{사는 사람}이 냄'], 'green'), ('6월 2일 잔금', ['[내가] 1년 치 냄'], 'red')),
  A('two korean people sitting across a table in a small office negotiating politely, side view silhouettes, warm light'),
  A('a quiet korean city street at night with year-end string lights on bare trees, light snow'),
  A('a korean woman in her fifties looking out of an apartment window at the first snow of the year, soft blue light'),
  A('a few ordinary korean people of different ages in casual winter coats sitting on waiting chairs in a bright public service office, seen from behind, a clerk at the counter, no signage'),
  QT('세입자가 살고 있는 집은', '사는 분이 {무주택자}면\n세입자 계약이 끝날 때까지\n입주를 미룰 수 있어요.\n신청은 [2027년 12월 31일]까지', '2026.10.1 기준 임대 중인 집 · 사는 분은 2026.5.12부터 계속 무주택 (국토교통부)'),
  CMP('2027년 종부세에서 빼 주는 금액 (공시가격)', ('직접 살 때', ['한 사람 명의 {14억}', '부부 공동 합쳐 {18억}'], 'green'), ('안 살 때', ['한 사람 명의 [12억]', '부부 공동 합쳐 [12억]'], 'red')),
  SG('잔금 날짜가 언제인가?', ('green', '여유 있다', '다음 질문으로'), ('red', '6월 초 · 1월 초', '며칠만 당기면 꺼지는 빨간불'))]),
 dict(title='질문 7: 팔고 어디로 가나?', tag='질문 7 / 7', art_title='질문 7 · [다음 집]', art_en='Where Next?', source='출처: 지방세법 제11조, 공인중개사법 시행규칙 제20조', v=[
  A('a korean couple sitting on the floor of a living room full of moving boxes, looking at each other with uncertain faces, evening light'),
  N('20억 집을 새로 살 때 취득세', 6600, '만 원', '약 3.3% (지방교육세 포함)', '전용면적 85㎡ 이하 · 한 채 기준', 'red'),
  CMP('20억 집 중개보수 (최대 0.7%)', ('팔 때', ['최대 1,400만 원'], 'navy'), ('살 때', ['최대 1,400만 원'], 'navy')),
  A('a lone moving truck driving on a wet korean road in heavy rain at night, headlights reflecting on the asphalt'),
  CMP('서둘러 팔고 옮기면', ('아끼는 세금', ['약 {5,000만 원}'], 'green'), ('옮기는 비용', ['약 [9,400만 원]'], 'red')),
  A('a korean man seen from behind sitting at a bank consultation desk facing a clerk, soft office light, no signage'),
  SG('갈 곳과 비용이 정해졌나?', ('green', '정해졌다', '이제 결과를 볼까요'), ('red', '아직이다', '손가락 하나 접으세요'))]),
 dict(title='결과: 우리 집은 어느 쪽?', tag='결과 발표', art_title='[우리 집]은 어느 쪽', art_en='Which One Is Your Home?', source='출처: 소득세법 · 세금만 본 구분이며 집값 전망이 아님', v=[
  A('close-up of one raised hand with the thumb and index finger folded down and the other three fingers extended, counting gesture, warm living room background', clip='1_손가락', clip_start=10),
  QT('시계형 — 2번 · 5번', '해가 바뀔수록 [세금이 늘어나는 집]\n{2027년 안에} 방향 정하기', '팔거나, 다시 들어가 살거나'),
  QT('기다림형 — 4번', '[지금 팔면 손해]인 집\n{2년 채우는 날}을 달력에 적기', '그 전에는 도장 찍지 않기'),
  QT('여유형 — 12억 이하 · 10년 이상 거주', '{세금은 급하지 않은 집}\n주변 말에 서두르지 않기', '한 채이고 2년 조건을 채운 경우'),
  QT('순서형 — 6번 · 7번', '{순서만 바꾸면} 되는 집\n잔금 날짜와 옮기는 비용부터', ''),
  A('a korean woman in her forties standing on the street looking up at a tall apartment building where she used to live, autumn evening'),
  A('a young korean newlywed couple standing on the balcony of a small apartment, the wife holding a tiny baby sock, hopeful morning light'),
  CL('여러 개가 겹쳤다면 이 순서로', [dict(text='4번 · 2년 조건', right='가장 먼저'), dict(text='2번 · 5번 시계', right='그다음'), dict(text='6번 · 7번 날짜와 비용', right='마지막')])]),
 dict(title='O·X로 푸는 흔한 착각 4가지', tag='O · X 퀴즈', art_title='O · X', art_en='True or False', source='출처: 소득세법 제89조·제105조, 시행령 제163조', v=[
  SPLIT('세금이 없다?', QZ('부부 공동명의면\n24억까지 세금이 없다?', ['O', 'X'], label='첫째', pause=1.5),
        QZ('부부 공동명의면\n24억까지 세금이 없다?', ['O', 'X'], answer=1, text='12억은 사람이 아니라 {집 한 채} 기준')),
  SPLIT('인정된다?', QZ('주소만 옮겨 두면\n산 것으로 인정된다?', ['O', 'X'], label='둘째', pause=1.5),
        QZ('주소만 옮겨 두면\n산 것으로 인정된다?', ['O', 'X'], answer=1, text='{실제로 살았는지}를 봅니다')),
  SPLIT('안 해도 된다?', QZ('집 한 채를 팔았으면\n신고는 안 해도 된다?', ['O', 'X'], label='셋째', pause=1.5),
        QZ('집 한 채를 팔았으면\n신고는 안 해도 된다?', ['0원이면 O', '12억 넘으면 X'], answer=1, label='반만 정답', text='판 달의 마지막 날부터 {두 달 안에} 신고')),
  SPLIT('전부 빼 준다?', QZ('집 고친 돈은\n전부 빼 준다?', ['O', 'X'], label='마지막', pause=1.5),
        CMP('집 고친 돈, 빼 줄까?', ('빼 준다', ['샷시 교체', '베란다 확장', '보일러 교체'], 'green'), ('안 빼 준다', ['도배', '장판'], 'red')))]),
 dict(title='오늘 할 일 3가지와 무료 점검표', tag='도장 찍기 전에', art_title='도장 찍기 전에', art_en='Before You Sign', source='출처: 정부24 · 홈택스', v=[
  CL('계약하기 전에 할 일', [dict(text='주민등록초본으로 산 기간 세기', right='정부24'), dict(text='양도세 모의계산', right='홈택스'), dict(text='금액이 크면 세무사 상담', right='계약 전')]),
  A(CARD, title='', en=''),
  A('korean apartment buildings at night with many warm glowing windows, calm starry sky, peaceful mood', title='도장 찍기 전에', en='Before You Sign'),
  A('a smiling korean woman in her forties talking on the phone with her parents in a cozy living room, warm light'),
  dict(kind='title', title='도장은 천천히\n{팩트는 먼저}', sub='도장찍기전에 · 매주 화 · 금 저녁 6시')]),
]
chapters = []
assert len(CH) == len(VO), (len(CH), len(VO))
for c, vs in zip(CH, VO):
    assert len(c['v']) == len(vs), (c['title'], len(c['v']), len(vs))
    sc = []
    for v, line in zip(c['v'], vs):
        if isinstance(v, tuple):
            mark = next(m for m in v[1].split('|') if m in line)
            i = line.index(mark) + len(mark)
            for s, part in zip(v[2], (line[:i].strip(), line[i:].strip())):
                sc.append(dict(s, voice=part))
        else:
            sc.append(dict(v, voice=line))
    chapters.append({k: x for k, x in c.items() if k != 'v'} | {'scenes': sc})

TH = next(s for v in CH[0]['v'] if isinstance(v, tuple) for s in v[2] if s.get('clip') == '1_손가락')['image_prompt']  # 사장님 승인(12/26): 좌우로 나뉜 화면 + 가운데 신호등
notes = open(os.path.join(OUT, 'NOTES.md'), encoding='utf-8').read()
fc = '2026-12-26 확인. ' + notes[notes.index('## 사실 확인'):notes.index('## 렌더 전')].replace('\n', ' ')


def sino(n):
    o = ''
    for u, k in ((1000, '천'), (100, '백'), (10, '십'), (1, '')):
        d, n = divmod(n, u)
        if d: o += ('' if d == 1 and k else '일이삼사오육칠팔구'[d - 1]) + k
    return o or '영'


def spoken(w):  # 구글 목소리에 보낼 때 숫자를 한글로 바꾼 낱말(화면 자막은 원래 글자)
    w = {'6월': '유월', '6시에': '여섯시에', '0원인': '영원인'}.get(w, w)
    return re.sub(r'\d+', lambda m: sino(int(m[0])), re.sub(r'(?<=\d),(?=\d)', '', w)).replace('%', '퍼센트')


SAY = {w: spoken(w) for v in VO for l in v for w in l.split() if re.search(r'\d', w)}
meta = {'format': 'long', 'rate': '+30%', 'voice_style': 'google:Enceladus', 'sfx': False, 'say': SAY,  # 1/1 사장님 "23번도 구글 2번 목소리로 다시 만들어", 효과음 없음
        'field': 'realestate', 'card_theme': 'dark',
        'script_version': 'v10 참여형(질문 7개·신호등·3초 퀴즈) — 12/26 사장님 "시작하자"', 'privacy': 'private', 'fact_check': fc,
        'thumbnail': {'style': 'v8', 'scene_prompt': TH, 'layout': 'split', 'lines': ['지금 팔까?', '기다릴까?'], 'tag': '질문 7개로 확인'},
        'thumbnail_b': {'style': 'v8', 'scene_prompt': next(v for v in CH[0]['v'] if isinstance(v, dict) and 'two identical dark' in v.get('image_prompt', ''))['image_prompt'], 'lines': ['같은 20억 집인데', '세금 [약 8배] 차이?'], 'tag': '지금 팔까 기다릴까'},
        'upload': {
            'title': '1주택 양도세 2027, 지금 팔까 기다릴까? 질문 7개면 우리 집 답 나옵니다',
            'hook': ('✅ 우리 집은 어느 쪽? 질문 7개 무료 점검표(폰에서 바로, 인쇄도 됩니다)\nhttps://dojang-check.pages.dev\n\n'
                     '똑같이 20억에 팔린 두 집, 한 집은 세금이 약 800만 원, 한 집은 약 6,400만 원입니다. 차이는 "그 집에 산 기간"이었습니다.\n'
                     '질문 7개에 답하면서 우리 집이 세금으로 볼 때 급한 집인지, 기다릴 집인지 직접 확인해 보세요(예시 금액은 가정).'),
            'covers': ['질문 7개로 우리 집 찾기 — 한 달 차이로 0원과 약 1억 3천만 원, 같은 20억 집 세금 약 8배', '질문 1: 우리 식구를 다 합쳐 몇 채?', '질문 2: 다주택 중과 2027·2028·2029, 어느 집부터 팔까',
                       '질문 3: 12억 비과세 — 넘은 만큼만 계산', '질문 4: 2년 보유·2년 거주, "살 때" 규제지역 기준', '질문 5: 산 기간 — 장기보유공제가 2029년엔 거주만',
                       '질문 6: 잔금 날짜 — 6월 1일·연말·토지거래허가', '질문 7: 옮기는 비용 — 취득세와 중개보수', '결과: 시계형·기다림형·여유형·순서형', 'O·X 흔한 착각 4가지', '오늘 할 일 3가지와 무료 점검표'],
            'as_of': '2026년 12월 26일, 소득세법 제22151호·종합부동산세법 제22153호(2026.12.22 공포)',
            'sources': ['소득세법 제88조·제89조·제95조·제103조·제104조·제105조, 부칙 제1조·제11조·제13조·제14조', '소득세법 시행령 제154조·제155조·제160조·제162조·제163조',
                        '종합부동산세법 제8조 · 지방세법 제11조·제114조 · 공인중개사법 시행규칙 제20조', '국토교통부 토지거래허가구역 실거주 유예 연장(2026.9.17 발표, 10.1 시행)',
                        '※ 다주택 중과 완화를 받는 집의 세부 조건은 시행령에서 정합니다. 계약 전에 꼭 확인하세요.'],
            'comment_question': '우리 집은 어느 쪽인가요? 시계형 · 기다림형 · 여유형 · 순서형 중에 하나를 댓글로 남겨 주세요.',
            'hashtags': ['#양도세', '#1주택양도세', '#장기보유특별공제', '#다주택자', '#양도세중과', '#비과세', '#일시적2주택', '#종부세', '#부동산세금', '#집팔때', '#5060', '#재테크', '#도장찍기전에'],
            'tags': ['1주택 양도세', '1주택 양도세 비과세 요건', '양도세 2027', '장기보유특별공제', '장기보유특별공제 거주', '다주택자 양도세 중과', '양도세 중과 2027', '12억 비과세', '일시적 2주택', '집 팔 때 세금',
                     '양도세 계산', '6월 1일 재산세', '종부세 14억', '토지거래허가구역', '2주택 먼저 팔 집', '부동산 세금', '5060 재테크', '도장찍기전에'],
            'publish_slot': '18:00 KST'},
        'chapters': chapters}
json.dump(meta, open(os.path.join(OUT, 'meta.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
sc = [s for c in chapters for s in c['scenes']]
n = sum(len(s['voice']) for s in sc)
pz = sum(s.get('pause', 0) for s in sc)
print('장', len(chapters), '장면', len(sc), '그림', len({s['image_prompt'] for s in sc if s['kind'] == 'art'}), '글자', n, f'약 {(n / 8.56 + pz) / 60:.1f}분', '제목', len(meta['upload']['title']))
