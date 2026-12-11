"""롱폼 19 — 연말 집 팔기 마감: 12월에 팔까 1월에 팔까 (v9 이야기형, 화 12/22 18:00). 12/11 노트북 작성.
고칠 땐 이 파일을 고치고 다시 실행 → meta.json 생성 + 재사용 그림을 렌더 폴더로 복사."""
import hashlib, glob, json, os, shutil, sys
sys.stdout.reconfigure(encoding='utf-8')
BASE = r'C:\shorts_auto\input\longform'
NAME = '19_연말집팔기마감'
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


SRC_STORY = '출처: 소득세법·조세특례제한법 · 인물과 금액은 이해를 돕는 가정'
SRC_SURCH = '출처: 국회 본회의 의결 세법 개정안(2026.12.2) · 아시아경제(12.8)·이투데이(12.3)·국세신문(12.3) 보도'
SRC_DATE = '출처: 소득세법 제98조·시행령 제162조(양도 시기) · 제105조(예정신고)'
SRC_SANG = '출처: 소득세법 시행령(상생임대주택 특례) · 한국경제(2026.9.29)·아시아경제(12.8) 보도'
SRC_LTD = '출처: 국회 본회의 의결 소득세법 개정안(2026.12.2) · 국세신문·이투데이(12.3) 보도'
SRC_SECOND = '출처: 조세특례제한법 개정안 국회 본회의 통과(2026.12.2) · 이투데이(12.3) 보도'
SRC_HOLD = '출처: 지방세법(재산세)·종합부동산세법 과세기준일 6월 1일'

chapters = [
    ch('인트로', '세 집', '12월, [세 집주인]', 'Three Owners in December', SRC_STORY, [
        A(R('a desk calendar showing december with one date circled in red'),
          '같은 집을 같은 값에 파는데, 잔금 날짜가 엿새 다르다고 세금이 수천만 원 갈릴 수 있어요. 올해 12월은 집을 파는 분들에게 그런 달이에요.'),
        A(R('a korean man in his sixties staring at his phone in a dark living room'),
          '첫 번째, 예순셋 김 사장이에요. 서울에 아파트가 두 채 있어요. 둘 다 10년 넘게 가졌고, 이번에 하나를 팔기로 계약했어요.'),
        A(R('a korean woman in her fifties looking at a calendar on a kitchen wall'),
          '두 번째, 쉰여덟 이 여사예요. 집은 한 채인데, 직접 살지 않고 전세를 주고 있어요. 이번 달에 세입자와 재계약을 앞두고 있죠.'),
        A(R('an older korean man standing on a balcony at dusk with a cup of tea'),
          '세 번째, 쉰여섯 박 부장이에요. 15억 원짜리 아파트 한 채를 10년째 갖고 있는데, 은퇴하면 팔고 작은 집으로 옮길 생각이에요.'),
        Q('퀴즈', '같은 집 · 같은 값 · 잔금만 [엿새] 차이\n12월 30일 vs 1월 5일\n김 사장의 세금, 얼마나 차이 날까요?', '3초 드릴게요',
          '퀴즈 하나 드릴게요. 김 사장이 같은 집을 같은 값에 팔아요. 잔금을 12월 30일에 받느냐, 1월 5일에 받느냐만 달라요. 세금은 얼마나 차이 날까요? 3초 드릴게요.'),
        A(R('a stack of gold coins slowly growing taller on a dark table'),
          '김 사장이 팔 집의 차익은 5억 원쯤이에요. 한 언론 계산대로라면 7천만 원 가까이 차이 나요. 왜 그런지, 그리고 이 여사와 박 부장은 올해 안에 뭘 해야 하는지 차례로 볼게요. 인물과 금액은 이해를 돕기 위한 가정이에요.'),
    ]),
    ch('잔금 날짜의 비밀', '잔금', '잔금 날짜의 [비밀]', 'The Closing Date', SRC_DATE, [
        A(R('a young korean couple signing a home purchase contract at a real estate office'),
          '먼저 기본부터요. 양도세에서 집을 판 날은 계약한 날이 아니에요. 원칙적으로 잔금을 다 받은 날이에요. 잔금보다 등기를 먼저 넘겼다면 등기 접수한 날이고요.'),
        CMP('집을 판 날은 언제일까?', ('계약한 날', ['[아니에요]'], 'red'),
            ('잔금 받은 날', ['{원칙}', '등기를 먼저 넘겼다면 등기 접수일'], 'green'),
            '그래서 12월에 계약해도 잔금을 1월에 받으면 내년에 판 집이 돼요. 세법이 해마다 바뀌는 요즘엔, 이 날짜 하나가 어느 해 법을 적용받을지 정해요.'),
        A(R('a red traditional korean seal stamp resting on a wooden desk beside a closed contract folder'),
          '여기서 하나 조심할 게 있어요. 세무서는 계약서에 적힌 날짜보다 실제로 잔금이 오간 날을 봐요. 서류 날짜만 1월로 적고 돈은 12월에 받았다면, 판 날은 12월이에요.'),
        A(R('an hourglass with gold sand running out on a dark wooden desk next to a stack of papers'),
          '신고도 이 날짜에 맞춰요. 판 달이 끝나고 두 달 안에 예정신고를 해야 하고, 늦으면 가산세가 붙어요. 12월에 팔면 2월 말까지, 1월에 팔면 3월 말까지예요.'),
    ]),
    ch('김 사장의 두 채', '두 채', '김 사장의 [두 채]', 'Two Homes', SRC_SURCH, [
        A(R('a dense seoul cityscape at dusk under heavy clouds'),
          '김 사장 집은 서울이에요. 서울은 지금 전부 조정대상지역이라, 집이 두 채면 팔 때 세율에 20%포인트를 더 붙여요. 이걸 중과라고 해요. 4년 동안 멈춰 있다가 올해 5월 10일부터 다시 붙기 시작했어요.'),
        TL('조정대상지역 다주택자 중과 (2년 이상 보유한 집)', [('지금', '2주택 +20%p', 'red'), ('2027년 양도', '+5%p', 'green', True),
                                                 ('2028년 양도', '+10%p', 'orange'), ('2029년~', '+20%p 원래대로', 'red')],
           '그런데 12월 2일 국회를 통과한 세법으로, 내년에 파는 집은 이 덧붙는 세금이 4분의 1로 줄어요. 2028년엔 절반, 2029년부터는 원래대로 돌아가고요. 쉽게 말해 내년이 할인 폭이 가장 큰 세일 기간이에요.'),
        CMP('차익 5억 원, 2주택자가 팔면 (언론 계산)', ('지금 법 (올해 양도)', ['양도세 약 [2억 7천만 원]'], 'red'),
            ('2027년 양도', ['양도세 약 {2억 원}', '2028년이면 약 2억 2천만 원'], 'green'),
            '한 언론 계산으로는, 차익이 5억 원인 2주택자가 지금 팔면 세금이 차익의 절반을 넘어요. 내년에 팔면 열 중 넷 정도로 줄고요. 그 차이가 7천만 원 가까이예요. 단, 2년 이상 가진 집이어야 해요.'),
        A(R('a korean man in his thirties at a desk at night calculating on a calculator with a worried look'),
          '3주택 이상이면 차이가 더 커져요. 덧붙는 세금이 3분의 1로 줄거든요. 대신 내년에 사서 2년이 안 된 집은 이 완화를 못 받아요.'),
        A(R('a korean man in his thirties at a desk at night calculating on a calculator with a worried look'),
          '김 사장은 바로 매수자에게 전화했어요. "잔금을 1월 초로 미뤄 줄 수 있을까요?" 매수자도 이사 날짜만 맞으면 괜찮다고 했대요.'),
        A(R('an elderly korean couple sitting side by side on a sofa with a notepad and a pen'),
          '아내는 처음에 반대했어요. "그냥 올해 깔끔하게 정리하자." 그런데 계산표를 보더니 말이 바뀌었대요. "엿새 기다려서 이만큼이면, 기다려야지."'),
        A(R('a balance scale on a wooden desk with a small house model on one side and a stack of coins'),
          '참고로 이 중과는 파는 집이 조정대상지역에 있을 때만 붙어요. 지금은 서울 전체와 경기 일부예요. 그 밖의 지역 집이라면 두 채여도 중과 얘기는 처음부터 해당이 없어요.'),
    ]),
    ch('아직 정해지지 않은 것', '함정', '아직 [안 정해진] 것', 'Still Undecided', SRC_SURCH, [
        Q('주의', '올해 판 집도, 내년에 신고하면\n완화 세율을 받을 수 있다? → [아직 확정 아님]', '시행령·부칙 확인 필요',
          '여기서 꼭 짚을 게 있어요. 올해 판 집도 내년에 신고하면 완화된 세율을 받을 수 있다는 해석이 일부에서 나와요. 그런데 이건 아직 시행령과 부칙으로 확정되지 않았어요.'),
        A(R('a calm korean couple in their sixties sitting at a tax consultant'),
          '그래서 지금 잔금 날짜를 정하는 분이라면, 확정되기 전까지는 내년 잔금이 안전한 선택이에요. 이미 올해 잔금을 받았다면, 신고 전에 세무사와 꼭 확인하세요.'),
        A(R('a korean couple in their fifties sitting at a kitchen table at night looking worried at a smartphone'),
          '반대로 잔금을 미루면 매수자 대출 일정이나 이사 날짜가 꼬일 수 있어요. 계약서의 잔금일을 바꾸는 건 양쪽이 합의해야 하고요. 세금만 보고 무리하게 미루다 계약이 틀어지면 더 큰 손해예요.'),
    ]),
    ch('2027년이 특별한 이유', '창구', '2027년이 [특별한] 이유', 'The 2027 Window', SRC_LTD, [
        A(R('a magnifying glass over two calendar pages exactly one year apart'),
          '전문가들이 2027년을 집 팔기 좋은 창구라고 부르는 이유가 있어요. 두 가지 좋은 조건이 한 해에 겹치거든요.'),
        CMP('2027년 vs 2028년에 팔면', ('2027년', ['중과 {가장 낮음}', '장기보유공제 {지금 그대로}'], 'green'),
            ('2028년', ['중과 [다시 오름]', '장기보유공제 [줄기 시작]'], 'red'),
            '하나는 다주택 중과가 가장 낮은 해라는 것, 또 하나는 장기보유공제가 아직 지금 규칙 그대로라는 거예요. 2028년엔 중과가 다시 오르고, 공제는 줄기 시작해요.'),
        A(R('a calendar with a two-day gap highlighted between two dates'),
          '그래서 팔 생각이 있던 분이라면, 올해 12월 말과 내년 사이 어디에 잔금을 둘지가 가장 큰 결정이에요. 다만 세금 때문에 안 팔 집을 서둘러 팔 필요는 없어요. 계획이 있던 분들의 이야기예요.'),
    ]),
    ch('이 여사의 전세 계약', '상생임대', '이 여사의 [재계약]', 'The Fair-Rent Contract', SRC_SANG, [
        A(R('a quiet korean apartment hallway with a row of identical doors'),
          '이제 이 여사예요. 이 여사는 5년 전 서울에 집을 사서 바로 전세를 줬어요. 서울에서 산 집은 팔 때 세금을 안 내려면 원래 2년은 직접 살아야 해요.'),
        C('상생임대인 특례 (1주택 비과세 거주 2년 면제)', [('직전 계약', '1년 6개월 이상 임대', 'navy'),
                                                   ('새 계약', '보증금·월세 {5% 이내} 인상', 'green'),
                                                   ('새 계약 기간', '{2년} 이상 임대', 'green'),
                                                   ('계약 기한', '[2026년 12월 31일]까지', 'red')],
          '그런데 상생임대인 특례가 있어요. 세입자와 재계약할 때 보증금을 5% 이내로만 올리고 2년 넘게 빌려주면, 직접 2년 안 살아도 1주택 비과세를 받을 수 있어요. 이 특례가 올해 12월 31일 계약분까지만 돼요.'),
        A(R('a calendar page on a desk with a pen resting on it next to a cup of coffee'),
          '5%가 얼마냐면, 보증금 1억 원마다 5백만 원까지예요. 직전 계약도 1년 반 넘게 유지됐어야 하고요. 이 여사는 지난 계약을 2년 꽉 채웠으니 그 조건은 이미 맞췄어요.'),
        Q('퀴즈 2', '이 여사가 [1월 2일]에 재계약하면\n상생임대 특례를 받을 수 있을까요?', '3초 드릴게요',
          '두 번째 퀴즈예요. 이 여사가 바쁘다고 재계약을 1월 2일에 하면 어떨까요? 3초 드릴게요.'),
        A(R('a white envelope with a red stamp sliding under an apartment door'),
          '정답은 못 받아요. 정부가 연장하지 않기로 해서, 새로 맺는 계약은 올해 12월 31일이 마지막이에요. 이미 조건을 갖춘 집은 정해진 기한 안에 팔면 혜택이 이어지고요. 이 여사는 이번 주에 세입자를 만나기로 했어요.'),
        A(R('a quiet seoul street in autumn with fallen leaves and apartment buildings'),
          '다른 길도 있긴 해요. 이 여사가 직접 들어가 2년을 살고 파는 거죠. 하지만 세입자 계약이 남아 있으면 쉽지 않아요. 그래서 이 여사에겐 이번 재계약이 가장 현실적인 길이에요.'),
        A(R('a white envelope with a red stamp sliding under an apartment door'),
          '하나 더 챙길 게 있어요. 나중에 집을 팔 때 이 특례를 증명하는 건 계약서예요. 직전 계약서와 새 계약서, 보증금을 주고받은 기록까지 같이 보관해 두세요. 몇 년 뒤에 찾으려면 없거든요.'),
    ]),
    ch('박 부장의 장기보유', '장기보유', '박 부장의 [10년]', 'Ten Years of Holding', SRC_LTD, [
        A(R('a korean man in his fifties walking alone down a long apartment corridor at night'),
          '마지막은 박 부장이에요. 집이 한 채라도 12억 원이 넘는 집은, 넘는 부분에 양도세가 붙어요. 그때 오래 갖고 오래 살수록 세금을 깎아 주는 게 장기보유특별공제예요.'),
        A(R('an older korean man standing on a balcony at dusk with a cup of tea'),
          '박 부장 집이 15억 원이라면, 세금은 차익 전부가 아니라 12억 원을 넘는 몫에만 붙어요. 대략 차익 다섯 덩이 중 한 덩이예요. 거기서 장기보유공제를 또 빼 주는 거고요.'),
        TL('1주택 장기보유특별공제 (10년 보유 · 2년 거주 가정)', [('2027년까지', '{48%}', 'green', True), ('2028년', '32% (가정 계산)', 'orange'),
                                                      ('2029년~', '[16%]', 'red')],
           '이 공제가 바뀌어요. 지금은 오래 가진 해와 직접 산 해를 똑같이 쳐 줘요. 2028년부터는 산 해를 더 쳐 주고, 2029년부터는 직접 산 해만 쳐 줘요. 박 부장으로 치면, 차익 만 원 중 4,800원을 빼 주던 게 1,600원만 빼 주는 셈이에요.'),
        A(R('an elderly korean man shaking his head with a gentle smile while talking to his son'),
          '박 부장은 아들에게 이 얘기를 하다 웃었대요. "10년을 버텼는데, 내가 그 집에 산 건 2년뿐이라 공제가 3분의 1로 줄어든다니." 아들이 물었죠. "그럼 아빠, 2029년 전에 정해야겠네?"'),
        A(R('two paths in an autumn forest, one longer winding road and one shorter steep path'),
          '2027년까지는 지금 규칙 그대로예요. 그래서 오래 갖고 있었지만 덜 산 집이라면, 팔 계획이 있다면 내년이 조건이 가장 좋은 해예요. 반대로 오래 살 집이라면 거주 기간이 길수록 오히려 유리해지고요.'),
        A(R('a quiet seoul street in autumn with fallen leaves and apartment buildings'),
          '참고로 12억 원 이하 1주택은 요건만 맞으면 원래 비과세라, 이 변화와 상관이 적어요. 박 부장처럼 비싼 집 한 채를 오래 가진 분들이 계산기를 두드려 볼 일이에요.'),
    ]),
    ch('6월 1일도 기억하세요', '6월 1일', '6월 1일도 [기억]', 'Remember June 1', SRC_HOLD, [
        A(R('a calendar page for june on a kitchen wall with a single day circled in pen'),
          '팔 날짜를 고를 때 하나 더 볼 게 있어요. 재산세와 종부세는 6월 1일에 집을 가진 사람에게 1년 치가 나와요.'),
        CMP('잔금 날짜와 보유세', ('6월 1일까지 잔금', ['올해 보유세는 {산 사람}이'], 'green'),
            ('6월 2일부터 잔금', ['올해 보유세는 [판 사람]이'], 'red'),
            '6월 1일 당일까지 잔금을 받으면 그해 보유세는 산 사람이 내요. 6월 2일부터면 판 사람이 1년 치를 다 내고요. 하루 차이로 수백만 원이 갈릴 수 있어요.'),
    ]),
    ch('지방 두 번째 집', '세컨드홈', '지방 [두 번째] 집', 'A Second Home in the Country', SRC_SECOND, [
        A(R('a small traditional korean country house with a tiled roof on a hillside in autumn'),
          '마감이 아니라 연장된 것도 있어요. 인구감소지역에 두 번째 집을 사도 1주택자로 쳐 주는 세컨드홈 특례요. 올해 끝날 예정이었는데, 12월 2일 국회에서 2029년 말까지 연장됐어요.'),
        A(R('a quiet korean apartment hallway with a row of identical doors'),
          '쉽게 말해, 도시에 집 한 채가 있는 분이 시골에 작은 집을 하나 더 사도, 세금 계산에선 한 채로 봐 준다는 거예요. 다만 값이 비싼 집은 대상이 아니고, 원래 집이 먼저 1주택이어야 해요.'),
        A(R('an elderly korean couple living in a small rural house with a vegetable garden'),
          '그래서 은퇴 뒤 시골 집을 생각하던 분은 서두를 필요가 없어졌어요. 다만 대상 지역을 더 넓히는 건 내년 시행령에서 정해지니, 사기 전에 그 지역이 대상인지 꼭 확인하세요.'),
    ]),
    ch('팔고 나서 두 달', '신고', '팔고 나서 [두 달]', 'Two Months to File', SRC_DATE, [
        A(R('an hourglass with gold sand running out on a dark wooden desk next to a stack of papers'),
          '팔고 끝이 아니에요. 비과세라고 생각해 신고를 안 했다가, 나중에 요건이 하나 어긋난 게 드러나면 세금에 가산세까지 붙어요. 그래서 비과세여도 서류는 꼭 챙겨 두는 게 좋아요.'),
        A(R('a korean couple in their fifties sitting at a kitchen table at night looking worried at a smartphone'),
          '한 해에 집을 두 번 이상 팔았다면 다음 해 5월에 한 번 더 합쳐서 신고해야 해요. 김 사장처럼 두 채 중 하나만 판다면, 판 달 말일부터 두 달 안 예정신고 한 번이면 되고요.'),
    ]),
    ch('세 집의 결정', '결정', '세 집의 [결정]', 'Three Decisions', SRC_STORY, [
        A(R('two hands shaking over a kitchen table between an older man and a younger man'),
          '세 사람은 어떻게 했을까요? 김 사장은 매수자와 합의해서 잔금을 1월 둘째 주로 옮겼어요. 계약서 특약도 고쳐 썼고요.'),
        A(R('a korean woman in her sixties writing a family money note in a small diary at a desk'),
          '이 여사는 이번 주 금요일에 세입자와 보증금 4% 인상으로 2년 재계약을 했어요. 직전 계약서와 새 계약서를 같이 보관해 뒀고요.'),
        A(R('an older korean couple standing on the balcony of their apartment looking out at the city at sunset'),
          '박 부장은 2027년 안에 팔지, 더 살면서 거주 기간을 늘릴지 아내와 계산해 보기로 했어요. 둘 다 답이 될 수 있거든요.'),
        CL('집 팔기 전, 연말에 확인할 4가지', [dict(text='잔금일이 올해인가 내년인가', right='중과 20→5', right_color='green'),
                                    dict(text='전세 재계약은 12월 31일 안에', right='상생임대', right_color='red'),
                                    dict(text='12억 넘는 1주택이면 장기보유공제', right='2027 유지', right_color='orange'),
                                    dict(text='보유세 기준일 6월 1일', right='보유세', right_color='green')],
           '정리하면 연말에 볼 건 네 가지예요. 잔금일, 전세 재계약 날짜, 비싼 집 한 채의 장기보유공제, 그리고 6월 1일이에요.'),
    ]),
    ch('흔한 착각 4가지', '착각', '흔한 [착각] 4가지', 'Four Common Myths', SRC_STORY, [
        CL('집 팔 때, 흔한 착각', [dict(text='계약한 날이 판 날이다', mark='x'), dict(text='올해 팔아도 완화 세율이 확정이다', mark='x'),
                             dict(text='상생임대는 내년에도 된다', mark='x'), dict(text='1주택이면 무조건 세금 없다', mark='x')],
           '흔한 착각 네 가지예요. 판 날은 잔금일이에요. 올해 판 집의 완화 세율은 아직 확정이 아니에요. 상생임대 새 계약은 올해까지예요. 그리고 1주택이어도 12억 원 넘는 부분엔 세금이 있어요.'),
        A(R('a magnifying glass over a stack of coins on a desk'),
          '특히 두 번째 착각이 위험해요. 올해 12월에 잔금을 받아 놓고, 내년에 신고하면 깎아 주겠지 하고 기다리다 신고 기한을 넘기면 가산세까지 붙어요. 확정되기 전까진 판 날 기준으로 신고 날짜를 챙기세요.'),
        A(R('an older korean man carefully reading a document with a magnifying glass at a desk'),
          '하나 더요. 오늘 금액은 모두 이해를 돕기 위한 가정이에요. 내 집은 보유 기간, 거주 기간, 다른 집 여부에 따라 완전히 달라지니, 잔금 날짜를 정하기 전에 꼭 세무사와 계산해 보세요.'),
    ]),
    ch('마무리', '마무리', '도장은 [천천히]', 'Facts First', SRC_STORY, [
        Q('여러분의 선택', '여러분이 [김 사장]이라면?\n1. 잔금을 1월로 미룬다\n2. 그냥 12월에 받는다\n3. 2028년까지 기다린다', '번호로 남겨 주세요',
          '여러분이 김 사장이라면 어떻게 하시겠어요? 1번 잔금을 1월로 미룬다, 2번 그냥 12월에 받는다, 3번 아예 더 기다린다. 번호로 댓글 남겨 주세요.'),
        dict(kind='title', title='다음 영상\n{매주 화·금 저녁 6시}', sub='구독하고 놓치지 마세요 · 도장찍기전에',
             voice='도장찍기전에는 매주 화요일과 금요일 저녁 6시에 새 영상으로 찾아옵니다. 도장은 천천히, 팩트는 먼저.'),
    ]),
]

meta = {
    'format': 'long', 'rate': '+30%', 'voice_style': 'M1', 'field': 'realestate', 'card_theme': 'dark',
    'script_version': 'v9 이야기형 (12/11 사장님 주제 선택 "연말 집 팔기 마감", 세 집주인·퀴즈 2개·반전 2개)',
    'privacy': 'private',
    'fact_check': (
        '2026-12-11 확인. [중과] 다주택 중과 유예 2026.5.9 종료, 5.10부터 조정대상지역 2주택 +20%p·3주택 +30%p(택스넷·한국세정신문·여러 자료), 서울 전 자치구 조정대상지역(2025.10.16 지정). '
        '12.2 본회의 통과 한시 완화: 2027년 양도 +5%p/+10%p, 2028년 +10%p/+15%p, 2029년 원래대로, 2년 이상 보유 주택(아시아경제 12.8 "2년 이상 보유한 주택을 양도하는 경우", 이투데이·국세신문 12.3, 롱폼 15 fact_check와 동일). '
        '예시 차익 5억 2주택: 현행 약 2억 7천만 원, 2027 약 2억, 2028 약 2억 2천만(아시아경제 12.8 계산) → 대본 \'한 언론 계산\'·\'7천만 원 가까이\'. '
        '[미확정] enjoytax(12.6): 2026년 양도분 중 2년 이상 보유 주택을 2027.1.1 이후 신고하면 완화 세율 적용 해석, 5.10~10월 양도분 미정 / choihoon(12.4): \'2027.1.1 이후 양도분\' → 대본 \'아직 시행령·부칙으로 확정되지 않음\'. 중과 대상 장특공 적용 여부도 미확정 → 언급 안 함. '
        '[양도 시기] 소득세법 98조·시행령 162조: 대금 청산일, 청산 전 등기 시 등기접수일. 예정신고 105조: 양도일 속한 달 말일부터 2개월(쇼츠 \'두 달, 20% 가산세\'와 동일). '
        '[상생임대] 직전 계약 1년6개월 이상, 5% 이내 인상, 2년 이상, 1주택 비과세·장특공 거주요건 2년 면제(한국세정신문), 신규 적용 2026.12.31 종료 \'당초 예정대로\'(한국경제 9.29 시행령), 아시아경제 12.8 \'올해 말 신규 적용기한이 끝난다\', 기존 요건 충족 주택 경과조치(종료 후 1년, 늦어도 2029.12.31 양도). '
        '[장특공] 현행 보유 연4%+거주 연4%(각 40% 한도), 2028 보유 2%+거주 6%, 2029~ 거주 8%만(국세신문·이투데이·choihoon 표, 롱폼 15와 동일). 10년 보유·2년 거주: 현행 48%, 2029 16%(롱폼 15 계산), 2028 = 2%×10+6%×2 = 32%(가정 계산, 한도 동일 가정). 2027년은 현행 유지(choihoon). 1세대1주택 12억 초과분 과세. '
        '[보유세] 재산세·종부세 과세기준일 6월 1일. [세컨드홈] 인구감소지역 주택 취득자 양도세·종부세 특례 2029년 말까지 연장 12.2 본회의 통과(이투데이 12.3), 지역 확대는 2027.2 시행령(choihoon) → \'내년 시행령에서\'. '
        '[비유] 2주택 20→5%p = 4분의 1, 2028 10%p = 절반, 3주택 30→10 = 3분의 1, 5억 차익 세금 2.7억(54% ‘절반 넘음’)→2억(40% ‘열 중 넷’), 15억 중 12억 초과 3억 = 5분의 1, 장특 48%→16% = 만 원 중 4,800→1,600원. [가정] 세 사람·금액·잔금일은 모두 가정(인트로에서 밝힘).'),
    'thumbnail': {'style': 'v8', 'scene_prompt': R('a desk calendar showing december with one date circled in red'),
                  'lines': ['"잔금 날짜 하나로"', '세금 {수천만 원}?'], 'tag': '12월 vs 1월'},
    'thumbnail_b': {'style': 'v8', 'scene_prompt': R('a wide view of a seoul residential neighborhood from a hill at sunset'),
                    'lines': ['"올해 팔면 손해?"', '집 팔기 [마감] 3가지'], 'tag': '연말 집 정리'},
    'upload': {
        'title': '12월에 팔까 1월에 팔까, 잔금 날짜 하나로 양도세 수천만 원 갈린다 (다주택 중과 완화·상생임대인 종료·장기보유공제)',
        'hook': ('같은 집을 같은 값에 팔아도, 잔금이 12월 30일이냐 1월 5일이냐에 따라 양도세가 수천만 원 갈릴 수 있습니다.\n'
                 '세 집주인(두 채 김 사장·전세 준 이 여사·15억 한 채 박 부장) 이야기로, 올해 12월 31일 전에 확인할 것과 내년부터 좋아지는 것을 정리했습니다(인물·금액은 가정).'),
        'covers': ['12월, 세 집주인 — 잔금 엿새 차이 세금은?',
                   '잔금 날짜의 비밀 — 판 날은 계약일이 아니라 잔금일',
                   '김 사장의 두 채 — 중과 20%p가 2027년 5%p로',
                   '아직 안 정해진 것 — 올해 판 집의 완화 세율',
                   '2027년이 특별한 이유 — 중과 최저 + 공제 그대로',
                   '이 여사의 재계약 — 상생임대 특례 12월 31일 계약까지',
                   '박 부장의 10년 — 장기보유공제 48%가 16%로',
                   '6월 1일도 기억 — 보유세 기준일',
                   '지방 두 번째 집 — 세컨드홈 특례 2029년까지 연장',
                   '팔고 나서 두 달 — 예정신고·확정신고',
                   '세 집의 결정',
                   '흔한 착각 4가지'],
        'as_of': '2026년 12월 11일 기준 (12월 2일 국회 통과 세법 개정안 반영 · 시행령 미정 부분 있음)',
        'sources': ['국회 본회의 의결 소득세법·조세특례제한법 개정안(2026.12.2)',
                    '소득세법 제98조·제105조, 시행령 제162조 · 상생임대주택 특례(소득세법 시행령)',
                    '아시아경제(2026.12.8) · 이투데이(12.3) · 국세신문(12.3) · 한국경제(9.29) 보도'],
        'comment_question': '여러분이 김 사장이라면? 1. 잔금을 1월로 미룬다 2. 그냥 12월에 받는다 3. 2028년까지 기다린다 — 번호로 남겨 주세요.',
        'hashtags': ['#양도세', '#양도소득세', '#다주택자', '#양도세중과', '#양도세중과완화', '#상생임대인', '#장기보유특별공제', '#잔금일',
                     '#1주택자', '#세컨드홈', '#부동산세금', '#부동산정책', '#5060', '#재테크', '#도장찍기전에'],
        'tags': ['양도세', '양도세 중과', '양도세 중과 완화', '다주택자 양도세 2027', '양도세 잔금일', '양도시기 잔금일', '12월 집 매도',
                 '연말 집 팔기', '상생임대인', '상생임대인 종료', '상생임대 특례 2026', '장기보유특별공제', '장기보유특별공제 개편',
                 '1주택 양도세 12억', '양도세 예정신고', '보유세 6월 1일', '세컨드홈 특례 연장', '인구감소지역 세컨드홈',
                 '부동산 세금 2027', '5060 재테크', '도장찍기전에'],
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
