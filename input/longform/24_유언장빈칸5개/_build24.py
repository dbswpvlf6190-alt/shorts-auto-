"""롱폼 24 — 직접 쓴 123억 유언장이 왜 무효? (빈칸 5개 채우기). 12/31 사장님 "대본 이대로 만들고".
목소리는 대본.md의 '> ' 줄을 순서대로 읽는다. 화면은 아래 목록이 순서대로 짝이 된다.
S(화면, '이 말까지', 화면, '이 말까지', 화면) = 한 줄을 그 말 뒤에서 잘라 여러 화면으로."""
import json, os, re, sys
sys.stdout.reconfigure(encoding='utf-8')
OUT = os.path.dirname(os.path.abspath(__file__))
md = open(os.path.join(OUT, '대본.md'), encoding='utf-8').read()
VO = [[l[2:].strip() for l in c.split('\n') if l.startswith('> ')] for c in re.split(r'\n## ', md)[1:]]


def A(p, **k): return dict(kind='art', image_prompt=p, **k)
def QT(h, t, c=''): return dict(kind='quote', heading=h, text=t, cite=c)
def N(h, amt, unit, label, note, color='gold'): return dict(kind='number', heading=h, amount=amt, unit=unit, label=label, note=note, color=color)
def CMP(h, l, r, **k): return dict(kind='compare', heading=h, **k, left=dict(title=l[0], lines=l[1], color=l[2]), right=dict(title=r[0], lines=r[1], color=r[2]))
def TL(h, pts): return dict(kind='timeline', heading=h, points=[dict(date=a, label=b, active=i == len(pts) - 1, color=c) for i, (a, b, c) in enumerate(pts)])
def CL(h, items): return dict(kind='checklist', heading=h, items=[dict(text=i) if isinstance(i, str) else i for i in items])
def QZ(q, o, **k): return dict(kind='quiz', question=q, options=o, **k)
def S(*a): return ('split', a[1::2], a[0::2])


OK = [dict(seal=True, v=''), dict(v='○○동 12-3, 101동 502호'), dict(v='2027년 1월 3일'), dict(v='○ ○ ○'), dict(v='모든 재산을 …에게 준다')]
E0 = dict(v='', s='empty')
def FORM(h, n, now=None, **over):
    """앞의 n칸은 채워짐, 나머지는 빈칸. over: r1=dict(...)처럼 칸을 바꿔 넣는다(1부터)."""
    rows = [dict(OK[i]) if i < n else dict(E0) for i in range(5)]
    for k, v in over.items():
        rows[int(k[1:]) - 1] = v
    return dict(kind='form', heading=h, rows=rows, **({} if now is None else dict(now=[x - 1 for x in now] if isinstance(now, list) else now - 1)))


BAD = lambda v: dict(v=v, s='bad')
CARD1 = 'will checklist notice early, own artwork made by _scene24.py, do not generate'
CARD = 'will checklist notice, own artwork made by _scene24.py, do not generate'
STAMP = 'close-up of a hand holding a small round wooden name stamp paused in midair just above a blank sheet of cream paper on a dark wooden desk, red ink pad beside it, dramatic warm lamp light, tense mood'

CH = [
 dict(title='123억 유언장, 빠진 건 하나', tag='유언장 빈칸 5개', art_title='', art_en='', source='출처: 대법원 2006다25103 · 2012다71688 · 97다38510', v=[
  S(A(STAMP, clip='3_도장'), '무효가 됐습니다.', FORM('123억 유언장, 빠진 건 [도장]', 5, 1, r1=BAD('없음'), r2=dict(v='직접 씀'), r3=dict(v='직접 씀'), r4=dict(v='직접 씀'), r5=dict(v='전 재산을 대학에 기부'))),
  S(CMP('무엇이 갈랐을까?', ('도장까지 찍었는데', ['[무효]'], 'red'), ('주소가 빠진 줄 알았는데', ['봉투 하나로', '{유효}'], 'green'))),
  S(FORM('유언장 [빈칸 다섯 개]', 0), '채워 보시죠.', A(CARD1))]),
 dict(title='첫 번째 칸: 도장', tag='빈칸 1 / 5', art_title='첫 번째 칸 · [도장]', art_en='Blank No. 1', source='출처: 대법원 2006다25103, 1심 판결문 · 97다38510', v=[
  S(A('an empty old armchair beside a tall window in a quiet study at dusk, a hat resting on the seat, solemn mood'), '세상을 떠났습니다.',
    A('an open metal safe deposit box in a dim bank vault with a single old cream envelope inside, golden light'), '나왔어요.',
    FORM('은행 금고에서 나온 종이', 5, r1=E0, r2=dict(v='직접 씀'), r3=dict(v='직접 씀'), r4=dict(v='직접 씀'), r5=dict(v='전 재산을 대학에 기부'))),
  S(A('silhouettes of several korean family members in black suits seen from behind standing in front of a bank counter, tense mood'), '소송을 냅니다.',
    CMP('123억을 두고', ('유족', ['"도장이 없으니', '[무효]다"'], 'red'), ('대학', ['"본인 뜻이니', '{유효}하다"'], 'green'))),
  QZ('내가 판사라면?', ['본인 뜻이 분명하다\n유효', '도장이 없다\n무효'], pause=3),
  S(QZ('대법원의 답은?', ['본인 뜻이 분명하다\n유효', '도장이 없다\n무효'], answer=1), '무효였습니다.',
    QT('판결문에 적힌 말', '"유언자의 진정한 의사에 합치하더라도\n[무효]라고 하지 않을 수 없다"', '대법원 2006다25103')),
  S(A('an empty wooden chair in front of a large window with soft white curtains, morning light, absence, quiet mood'), '이유가 있어요.',
    A('korean hands carefully opening a sealed cream envelope with a paper knife on a dark table, warm lamp light'), '없잖아요.',
    FORM('법은 [칸이 채워졌는지]를 본다', 0)),
  S(A('an elderly korean man in a suit talking kindly across a desk with a korean bank employee, seen from the side, warm afternoon light'), '받은 적이 있습니다.',
    QT('은행에서 받은 자료에 이미', '"… 성명을 자필서명하고\n이것에 {날인}하는 것에 의해 성립"', '1심 판결문에 적힌 자료 내용 중')),
  S(CMP('둘 다 있어야 한다', ('이름', ['{직접 쓰기}'], 'navy'), ('도장', ['{따로 찍기}', '손도장도 인정'], 'green')), '인정한 적이 있어요.',
    FORM('첫 번째 칸, {도장}', 1, 1))]),
 dict(title='두 번째 칸: 주소', tag='빈칸 2 / 5', art_title='두 번째 칸 · [주소]', art_en='Blank No. 2', source='출처: 대법원 2012다71688 · 97다38510', v=[
  S(A('an elderly korean hand writing with a fountain pen on cream paper at night under a desk lamp, shallow focus, the paper surface blurred without readable letters'), '2005년 11월에 썼어요.',
    QT('유언장에 적힌 말', '"모든 재산을 아들에게 물려준다"\n"자녀 간에 {불협화음}을 없애기 위하여"', '대법원 2012다71688 판결문 중')),
  S(FORM('거의 다 채운 유언장', 5, r2=E0, r3=dict(v='2005년 11월 2일'), r5=dict(v='모든 재산을 아들에게')), '문제였습니다.',
    FORM('주소 칸에 적힌 [다섯 글자]', 5, 2, r2=BAD('암사동에서'), r3=dict(v='2005년 11월 2일'), r5=dict(v='모든 재산을 아들에게'))),
  S(CMP('같은 유언장, 다른 답', ('2심', ['{유효}'], 'green'), ('대법원', ['[무효]'], 'red')), '뒤집어요.',
    A('aerial view of a dense residential district in seoul, hundreds of similar four-story red brick villa apartments with flat green waterproof rooftops packed along narrow alleys, golden evening light, modern south korea'), '구별이 안 된다.',
    QT('판결문에 적힌 기준', '주소는 "{다른 장소와 구별되는 정도}의\n표시를 갖추어야 한다"', '대법원 2012다71688')),
  S(A('an old korean desk from the late 1980s with a brown envelope, an ink brush and a small desk clock without numerals, nostalgic warm light'), '유언장입니다.',
    QZ('"서울에서"라고만 적은 유언장', ['유효', '무효'], pause=3)),
  S(QZ('"서울에서"라고만 적은 유언장', ['유효', '무효'], answer=0, text='{봉투}가 살렸습니다'), '유효입니다.',
    A('a hand holding a pen over the back of a plain blank cream envelope on a wooden desk, warm light, no writing', clip='5_봉투'), '직접 썼어요.',
    CMP('법원은 하나로 봤다', ('종이', ['내용 · 날짜 · 이름', '손도장'], 'navy'), ('봉투', ['직접 쓴', '{집 주소}'], 'green'))),
  S(CMP('비슷한데 결과는 반대', ('"암사동에서"', ['[무효]'], 'red'), ('"서울에서" + 봉투 주소', ['{유효}'], 'green')), '반대였어요.',
    A('a clean modern korean courthouse hallway with polished marble floor, a row of simple wooden benches along one wall and large bright windows, one korean person in a coat sitting alone waiting, daylight'), '인정받은 거니까요.',
    FORM('두 번째 칸, {주소}', 2, 2))]),
 dict(title='세 번째 칸: 날짜', tag='빈칸 3 / 5', art_title='세 번째 칸 · [날짜]', art_en='Blank No. 3', source='출처: 대법원 2009다9768 · 민법 제1109조', v=[
  QZ('"2002년 12월"\n이 날짜, 괜찮을까?', ['괜찮다', '안 된다'], pause=3),
  S(FORM('[며칠]인지가 없다', 0, 3, r3=BAD('2002년 12월')), '없으니까요.',
    QT('판결문에 적힌 말', '"연·월만 기재하고 일의 기재가 없는\n자필유언증서는 … [효력이 없다]"', '대법원 2009다9768')),
  S(A('two folded blank cream papers lying side by side on a dark desk, one old and yellowed, one new and white, dramatic side light'), '따질까요?',
    CMP('유언장이 두 장이라면', ('먼저 쓴 것', ['부딪히는 부분은', '[힘을 잃음]'], 'red'), ('나중에 쓴 것', ['{이쪽을 따름}'], 'green'))),
  S(A('close-up of a hand writing with a black pen on a blank sheet of paper on a wooden desk, warm daylight, letters not visible', clip='4_날짜쓰기'), '끝까지 쓰세요.',
    FORM('세 번째 칸, {날짜}', 3, 3))]),
 dict(title='네 번째·다섯 번째 칸: 이름과 내용 전부', tag='빈칸 4 · 5 / 5', art_title='이름 · [내용 전부]', art_en='Blanks No. 4 and 5', source='출처: 민법 제1066조 · 대법원 97다38510', v=[
  S(FORM('네 번째 {이름}, 다섯 번째 {내용 전부}', 5, [4, 5]), '써야 해요.',
    CMP('이 유언장으로 인정될까?', ('컴퓨터로 치고 이름만 씀', ['[안 됨]'], 'red'), ('복사한 종이', ['[안 됨]'], 'red'))),
  QZ('다 쓰고 금액을 고쳤다\n두 줄 긋고 새로 쓰면 끝?', ['이대로 끝', '더 할 일이 있다'], pause=3),
  S(QT('고칠 때도 똑같이', '글자를 넣거나 지우거나 바꿀 때도\n"유언자가 이를 {자서하고 날인}하여야 한다"', '민법 제1066조 제2항'), '찍어야 합니다.',
    CMP('무엇을 고쳤나?', ('뻔한 오타', ['법원이', '봐준 적 있음'], 'navy'), ('금액 · 받는 사람', ['{새 종이에}', '{처음부터}'], 'green'))),
  FORM('빈칸 다섯 개 {완성}', 5)]),
 dict(title='유언장에 적은 집을 팔았다면', tag='다 채운 뒤에 생기는 일', art_title='그 집을 [팔았다면]', art_en='What If the House Is Sold?', source='출처: 대법원 2024다260146 (2026.6.24)', v=[
  S(A('an old korean redevelopment neighborhood alley with low brick houses and tall new apartment towers rising behind, golden evening light'), '집이 있습니다.',
    CMP('자녀 네 명에게 [서로 다른] 비율로', ('두 명', ['각각 {35%}'], 'green'), ('다른 두 명', ['19%', '11%'], 'navy'), note='판결문의 1.75/5 · 1.75/5 · 0.95/5 · 0.55/5를 %로 바꾼 값'), '나눠 준다고 썼어요.',
    TL('그 뒤에 생긴 일', [('2016년 11월', '유언장을 씀', 'navy'), ('2019년 3월', '8억 원에\n팔기로 계약', 'gold'), ('19일 뒤', '세상을 떠남', 'red')])),
  QZ('적어 둔 집을 팔았다\n유언도 없던 일이 될까?', ['없던 일이 된다', '꼭 그렇지는 않다'], pause=3),
  S(CMP('같은 사건, 다른 답', ('2심', ['집을 팔았으니', '[거둔 것]'], 'red'), ('대법원', ['{다시 살펴보라}'], 'green')), '다시 보라고 했어요.',
    QT('판결문에 적힌 말', '"목적물을 처분하였다는 사정만으로\n쉽게 유언의 철회를 {인정하여서는 아니 된다}"', '대법원 2024다260146')),
  S(A('a fresh blank sheet of paper and a pen on a clean desk next to a small wooden house model, bright morning light'), '새로 쓰세요.',
    A('four korean adult siblings sitting apart around a dining table in silence, one empty chair at the head, evening light'))]),
 dict(title='손으로 쓸 수 없을 만큼 아프다면', tag='급할 때의 유언', art_title='[말]로 남긴 유언', art_en='A Spoken Will', source='출처: 대법원 2024다309430 (2026.4.2) · 민법 제1070조', v=[
  S(A('a quiet hospital room at dusk with an empty clean bed beside a large window, medical monitor glowing softly, no people'), '남겼어요.',
    A('a korean person in a suit writing on a notepad beside a hospital bed while another person records with a phone, faces turned away, soft light'), '촬영했습니다.',
    TL('2021년 4월', [('23일', '말로 유언을 남김', 'gold'), ('26일', '세상을 떠남', 'red')])),
  S(CMP('말로 남긴 유언', ('2심', ['녹음도 할 수 있었다', '[인정 안 함]'], 'red'), ('대법원', ['단정할 수 없다', '{다시 살펴보라}'], 'green')), '돌려보냈습니다.',
    N('유언을 남기고 대법원 판결까지', 5, '년', '2021년 4월 → 2026년 4월', '이 판결 뒤에도 재판은 다시 이어집니다', 'red')),
  S(QT('마지막 방법', '손으로 쓰기 · 녹음 · 공증 같은\n[다른 방법을 쓸 수 없을 때]만', '민법 제1070조 제1항'), '방법입니다.',
    CMP('조건도 까다롭다', ('증인', ['{2명 이상}'], 'navy'), ('법원 확인 신청', ['급한 사정이 끝난 날부터', '[7일 안에]'], 'red')), '신청해야 해요.',
    A('a healthy smiling korean elderly couple writing together at a sunny kitchen table with tea cups, seen from the side, warm morning light'))]),
 dict(title='유언장을 발견했다면', tag='발견한 사람이 할 일', art_title='서랍 속 [유언장]', art_en='If You Find a Will', source='출처: 민법 제1091조 · 제1004조 · 대법원 97다38510', v=[
  S(A('a half-open wooden drawer in an old korean bedroom with a yellowed cream envelope inside, a hand reaching toward it, soft light'), '찾았다면요?',
    A('a single smartphone lying face up with a softly glowing blank screen next to a closed cream envelope on a wooden dining table at night, no people, uneasy mood'), '할 일이 있어요.',
    CL('유언장을 찾았다면', ['종이는 {그대로} 둔다', '지체 없이 {법원에} 낸다', '확인을 받는다 = {검인}'])),
  S(CMP('검인은 어떤 절차?', ('맞아요', ['지금 상태를', '{확인해 두는} 절차'], 'green'), ('아니에요', ['유효 · 무효를', '[정하는] 절차'], 'red')), '따로 다툽니다.',
    QT('숨기거나 없애면', '유언서를 위조·변조·파기 또는 {은닉한 자}는\n[상속인이 되지 못한다]', '민법 제1004조 제5호 요약'))]),
 dict(title='완벽하게 써도 남는 두 가지', tag='다 채워도 남는 것', art_title='최소한의 [몫]', art_en='The Reserved Share', source='출처: 민법 제1112조·제1115조·제1117조·제1004조의2 (2026.3.17 개정)', v=[
  S(FORM('"한 자녀에게 전부 준다"', 5, r5=dict(v='전부 큰아이에게 준다')), '끝일까요?',
    A('a wooden balance scale with a small house model on one side and a stack of gold coins on the other, dark background, dramatic light')),
  S(CMP('[예시] 남긴 재산 4억 · 자녀 두 명', ('큰아이', ['유언으로', '{4억 원}'], 'green'), ('작은아이', ['원래 몫 2억', '유언으로 [0원]'], 'red'), note='배우자 · 빚 · 미리 준 재산이 없다고 가정'), '2억 원씩이죠.',
    N('작은아이가 달라고 할 수 있는 돈', 1, '억 원', '원래 몫 2억 원의 절반', '배우자 · 빚 · 미리 준 재산이 없다고 가정', 'green'), '달라고 할 수 있어요.',
    CMP('무엇으로 돌려받나?', ('바뀌기 전', ['집이면', '집 {지분}으로도'], 'navy'), ('2026년 3월 17일 이후', ['돌아가신 경우부터', '{돈}으로 청구'], 'green')), '법이 바뀌었습니다.',
    N('달라고 할 수 있는 기한', 1, '년', '돌아가신 것과 한쪽에 다 준 것을 안 날부터', '돌아가신 날부터 10년이 지나도 끝', 'red')),
  QZ('부양을 저버린 자녀의 상속을 막고 싶다\n손으로 쓴 유언장으로 될까?', ['된다', '안 된다'], pause=3),
  S(QT('손글씨로는 안 됩니다', '"제1068조에 따른 {공정증서에 의한 유언}으로\n상속권 상실의 의사를 표시할 수 있다"', '민법 제1004조의2 제1항'), '상속권을 잃습니다.',
    CMP('상속을 막는 두 길', ('유언이 있다면', ['{공증 유언}', '+ 법원 결정'], 'green'), ('유언이 없다면', ['다른 상속인이 법원에', '안 날부터 [6개월 안]'], 'red')))]),
 dict(title='우리 집은 손글씨? 공증?', tag='우리 집의 선택', art_title='손글씨 vs [공증]', art_en='Handwritten or Notarized?', source='출처: 민법 제1066조·제1068조·제1072조·제1091조', v=[
  S(CMP('손으로 쓰기', ('좋은 점', ['비용 없음', '{오늘 밤에도} 가능'], 'green'), ('나쁜 점', ['칸 하나만 비어도', '[무효]'], 'red')), '무너져요.',
    CMP('공증받기', ('좋은 점', ['공증인이 {방식}을 챙김', '검인 필요 없음'], 'green'), ('나쁜 점', ['비용이 듦', '[증인 2명] 필요'], 'red'))),
  S(CL('{공증}부터 알아볼 집', ['한 자녀에게 더 주고 싶다', '자녀 사이가 이미 안 좋다', '상속을 막고 싶은 사람이 있다']), '공증부터 알아보세요.',
    A('a content elderly korean man sitting at a small desk by a window at night, sealing a blank cream envelope, warm lamp light, side view')),
  S(QZ('큰아들에게 집을 준다는 공증 유언\n큰며느리가 증인이 될 수 있을까?', ['된다', '안 된다'], pause=3), '앉아도 될까요?',
    CL('증인이 될 수 없는 사람', [dict(text='재산을 받는 사람', mark='x', color='red'), dict(text='그 사람의 배우자', mark='x', color='red'), dict(text='그 사람의 부모 · 자녀', mark='x', color='red')]))]),
 dict(title='다섯 칸 정리와 무료 체크리스트', tag='도장 찍기 전에', art_title='도장 찍기 전에', art_en='Before You Sign', source='출처: 민법 제1066조', v=[
  CL('유언장 다섯 칸, 마지막 확인', ['내용은 {전부 손으로}', '날짜는 {며칠까지}', '주소는 {호수까지}', '{이름}', '{도장}']),
  S(A('a korean elderly mother and her adult daughter sitting close together at a dining table seen from behind, talking quietly, warm evening light')),
  S(A(CARD), '있습니다.',
    A('a korean couple seen from behind walking up the steps of a plain office building in daylight, calm hopeful mood, no signs')),
  S(FORM('어느 칸이 제일 걱정되세요? {번호로}', 5), '남겨 주세요.',
    A('a torn sheet of old cream paper and a red ink fingerprint pad on a dark table, two empty chairs facing each other, mysterious mood', title='다음 이야기 · [상속 포기 각서]', en='Next Story'))]),
]
chapters = []
assert len(CH) == len(VO), (len(CH), len(VO))
for c, vs in zip(CH, VO):
    assert len(c['v']) == len(vs), (c['title'], len(c['v']), len(vs))
    sc = []
    for v, line in zip(c['v'], vs):
        if isinstance(v, tuple):
            rest = line
            for s, mark in zip(v[2], v[1]):
                assert mark in rest, (mark, rest)
                i = rest.index(mark) + len(mark)
                sc.append(dict(s, voice=rest[:i].strip()))
                rest = rest[i:].strip()
            assert rest, line
            sc.append(dict(v[2][-1], voice=rest))
        else:
            sc.append(dict(v, voice=line))
    for s in sc:
        if s['kind'] == 'art' and s['image_prompt'] in (CARD, CARD1):
            s.update(title='', en='')
    chapters.append({k: x for k, x in c.items() if k != 'v'} | {'scenes': sc})
assert ''.join(s['voice'] for c in chapters for s in c['scenes']).replace(' ', '') == ''.join(l for c in VO for l in c).replace(' ', '')

notes = open(os.path.join(OUT, 'NOTES.md'), encoding='utf-8').read()
fc = '2026-12-31 확인. ' + notes[notes.index('## 사실 확인'):].replace('\n', ' ')
ENV = next(s['image_prompt'] for c in chapters for s in c['scenes'] if 'safe deposit box' in s.get('image_prompt', ''))
meta = {'format': 'long', 'rate': '+30%', 'voice_style': 'google:Enceladus', 'sfx': False,  # 목소리: 1/1 사장님 "나레이션 우리 변경했잖아"(구글 2번), 효과음 없음(12/31)
        'say': {'123억': '백이십삼억', '2003년,': '이천삼년,', '2005년': '이천오년', '11월에': '십일월에', '2심은': '이심은', '1989년에': '천구백팔십구년에', '3초': '삼초', '2002년': '이천이년', '12월이라고': '십이월이라고', '8억': '팔억', '19일': '십구일', '2026년': '이천이십육년', '6월,': '유월,', '4월': '사월', '2021년,': '이천이십일년,', '5년이': '오년이', '7일': '칠일', '4억': '사억', '2억': '이억', '1억': '일억', '3월': '삼월', '17일': '십칠일', '1년입니다.': '일년입니다.', '6개월': '육개월'}, 'field': 'realestate', 'card_theme': 'dark',
        'script_version': 'v10 빈칸 채우기형 — 12/31 사장님 "대본 이대로 만들고"', 'privacy': 'private', 'fact_check': fc,
        'thumbnail': {'style': 'v8', 'scene_prompt': STAMP, 'image_path': os.path.expanduser('~/ShortsAutoRender/longform/24_유언장빈칸5개/thumb_src_a.png').replace(os.sep, '/'), 'lines': ['123억 유언장', '빠진 건 {하나}'], 'tag': '실제 대법원 판결', 'line2_color': 'white'},
        'thumbnail_b': {'style': 'v8', 'scene_prompt': ENV, 'lines': ['직접 쓴 유언장인데', '123억이 [무효]?'], 'tag': '실제 대법원 판결'},
        'upload': {
            'title': '자필 유언장 효력, 직접 쓴 123억 유언장이 왜 무효? (유언장 쓰는 법·주소·날짜·도장·공증)',
            'hook': ('✅ 유언장 다섯 칸, 내 것도 채웠는지 무료로 확인하기(폰에서 바로, 인쇄도 됩니다)\nhttps://dojang-will.pages.dev\n\n'
                     '직접 쓴 123억 원짜리 유언장이 무효가 됐습니다. 빠진 건 도장 하나였습니다.\n'
                     '실제 대법원 판결을 따라가며 유언장에 꼭 채워야 하는 빈칸 다섯 개를 하나씩 채워 봅니다(상속 금액 예시는 가정).'),
            'covers': [c['title'] for c in CH],
            'as_of': '2026년 12월 31일, 민법(2026.3.17 시행 법률 제21454호)',
            'sources': ['대법원 2006다25103(날인 없는 유언장) · 2012다71688("암사동에서") · 2009다9768(날짜) · 97다38510(봉투 주소·손도장·검인)', '대법원 2024다260146(2026.6.24, 유언 뒤 부동산 매매) · 2024다309430(2026.4.2, 말로 남긴 유언)',
                        '민법 제1004조·제1004조의2·제1066조·제1068조·제1070조·제1072조·제1091조·제1109조·제1112조·제1115조·제1117조',
                        '※ 실제 판결을 바탕으로 정리했습니다. 비슷해 보여도 사건마다 결과가 다를 수 있으니, 쓰기 전에 변호사나 공증 사무소에 확인하세요.'],
            'disclaimer': '⚠️ 유의사항\n이 영상은 정보 제공을 목적으로 하며 법률 자문이 아닙니다. 법은 바뀔 수 있고 사정에 따라 결과가 달라지니, 유언장을 쓰거나 재판을 준비할 때는 변호사나 공증 사무소에 꼭 확인하세요. 영상 속 상속 금액 예시와 유언장 화면은 이해를 돕기 위해 만든 것입니다.',
            'comment_question': '다섯 칸 중 어느 칸이 제일 걱정되세요? 1 도장 · 2 주소 · 3 날짜 · 4 이름 · 5 내용 전부. 번호로 남겨 주세요.',
            'hashtags': ['#유언장', '#자필유언장', '#유언장쓰는법', '#유언장효력', '#유언장공증', '#상속', '#유류분', '#상속분쟁', '#5060', '#도장찍기전에'],
            'tags': ['유언장', '자필 유언장', '자필 유언장 효력', '유언장 쓰는 법', '유언장 공증', '유언장 주소', '유언장 도장', '유언장 날짜', '유언장 검인', '유류분', '유류분 청구', '상속', '상속 분쟁', '상속권 상실', '유언 공증 증인', '5060', '도장찍기전에'],
            'publish_slot': '미정'},
        'chapters': chapters}
json.dump(meta, open(os.path.join(OUT, 'meta.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
sc = [s for c in chapters for s in c['scenes']]
n = sum(len(s['voice']) for s in sc)
print('장', len(chapters), '장면', len(sc), '그림', len({s['image_prompt'] for s in sc if s['kind'] == 'art'}), '글자', n, f"약 {(n / 8.56 + sum(s.get('pause', 0) for s in sc)) / 60:.1f}분", '제목', len(meta['upload']['title']))
