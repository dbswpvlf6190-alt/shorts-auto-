"""롱폼 22 — 2027 부동산 세금 달력: 놓치면 손해 보는 날짜 12개 (14번 실용형, 금 1/1 18:00). 12/21 노트북 작성.
고칠 땐 이 파일을 고치고 다시 실행 → meta.json 생성 + 재사용 그림을 렌더 폴더로 복사."""
import hashlib, glob, json, os, shutil, sys
sys.stdout.reconfigure(encoding='utf-8')
BASE = r'C:\shorts_auto\input\longform'
NAME = '22_2027부동산세금달력'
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



SRC_ALL = '출처: 국세청·행정안전부·국토교통부 공지 · 2027년 날짜는 2026년 일정 기준(바뀔 수 있음)'
SRC_JAN = '출처: 부동산 가격공시에 관한 법률(1월 1일 기준) · 국회 본회의 의결 세법 개정안(2026.12.2)'
SRC_YE = '출처: 국세청 연말정산 간소화 서비스 안내(2026.1) · 소득세법 제95조의2·제52조·조특법 제87조'
SRC_RENT = '출처: 부가가치세법 시행령 제91조·소득세법 제78조(사업장현황신고) · 국세청·세무신문(2026) 안내'
SRC_PRICE = '출처: 국토교통부 2026년 공동주택 공시가격 열람(3.18~4.6)·결정 공시(4.30)·이의신청(~5.29)'
SRC_MAY = '출처: 소득세법 제70조(종합소득세 확정신고)·제110조(양도소득세 확정신고)·제64조의2(분리과세)'
SRC_JUN = '출처: 지방세법 제114조·종합부동산세법 제3조(과세기준일 6월 1일)'
SRC_PROP = '출처: 지방세법 제115조(재산세 납기) · 서울시·행정안전부 재산세 안내(2026)'
SRC_SEP = '출처: 종합부동산세법 제8조·제10조의2 · 국세청 합산배제·과세특례 신고 안내(2026)'
SRC_DEC = '출처: 종합부동산세법 제16조·제20조(분납) · 국세청 종부세 안내(2026)'
SRC_END = '출처: 국회 본회의 의결 소득세법 개정안(2026.12.2) · 국세신문·이투데이(12.3) 보도'
SRC_ROLL = '출처: 지방세법 제20조(취득세 신고) · 소득세법 제105조 · 상속세 및 증여세법 제67조·제68조'

chapters = [
    ch('인트로', '세금 달력', '2027 [세금 달력]', 'The 2027 Tax Calendar', SRC_ALL, [
        A(R('a detective looking closely at a calendar on a wall with several dates circled'),
          '새해 첫날이에요. 집을 가진 분이라면 올해 달력에 꼭 동그라미 쳐 둘 날짜가 있어요. 하루만 늦어도 세금이 붙거나, 받을 수 있던 혜택이 사라지는 날들이에요.'),
        C('상반기 날짜 6개', [('1월 1일', '공시가격 기준일', 'green'), ('1월 중순', '연말정산', 'green'), ('2월 10일', '임대 신고', 'orange'),
                          ('3월 중순', '공시가격 열람', 'orange'), ('4월 말', '확정·이의신청', 'orange'), ('5월 31일', '소득세·양도세', 'red')],
          '상반기에는 여섯 개예요. 새해 첫날, 연말정산, 집주인의 2월 신고, 공시가격을 미리 보는 날, 확정되는 날, 그리고 5월 말 신고예요.'),
        C('하반기 날짜 6개', [('6월 1일', '보유세 기준일', 'red'), ('7월 말', '재산세 1기', 'orange'), ('9월 16~30일', '재산세·종부세 신청', 'red'),
                          ('11월 말', '종부세 고지서', 'orange'), ('12월 1~15일', '종부세 납부', 'red'), ('12월 31일', '지금 공제 마지막', 'green')],
          '하반기에도 여섯 개예요. 6월 1일, 7월과 9월 재산세, 9월의 종부세 신청, 12월 종부세, 그리고 올해 마지막 날이에요. 하나씩 무엇을 해야 하는지 볼게요.'),
        A(R('a wall calendar with a few dates circled in red pen and a cup of coffee on the d'),
          '날짜는 작년 일정과 법에 정해진 기한을 기준으로 했어요. 해마다 며칠씩 바뀔 수 있으니, 그 달이 되면 안내문으로 정확한 날을 한 번 더 확인하세요.'),
        A(R('a stack of unpaid bills growing taller on a desk under a single lamp'),
          '날짜를 놓치면 얼마나 손해일까요? 내가 먼저 신고해야 하는 세금을 아예 안 하면, 세금의 다섯 중 하나만큼 가산세가 붙어요. 거기에 하루하루 이자처럼 쌓이는 가산세도 더해지고요.'),
    ]),
    ch('1월 1일: 공시가격 기준일', '1월 1일', '1월 1일: [기준일]', 'January 1', SRC_JAN, [
        A(R('a seoul apartment complex at golden hour'),
          '첫 번째 날짜는 오늘, 1월 1일이에요. 올해 내 집 공시가격은 바로 오늘 기준으로 매겨져요. 재산세, 종부세, 건강보험료까지 이 가격에서 출발해요.'),
        A(R('a tall measuring stick standing beside a row of small house models'),
          '그러니까 올해 보유세가 오를지 내릴지는 오늘 시세에 달려 있는 셈이에요. 공시가격이 실제로 공개되는 건 3월이니, 그때 오늘 날짜의 가격이 맞는지 확인하면 돼요.'),
        A(R('an older korean couple looking at a retirement account statement together on a t'),
          '은퇴해서 건강보험 지역가입자인 분은 더 중요해요. 집 공시가격이 재산 점수로 들어가서 건강보험료에도 영향을 주거든요. 매년 11월에 새 가격이 보험료에 반영돼요.'),
        A(R('a magnifying glass over two calendar pages exactly one year apart'),
          '오늘부터 바뀌는 것도 있어요. 다주택자가 파는 집의 중과가 올해 가장 낮아지고, 실거주 한 채의 종부세 공제가 올해분부터 커져요. 자세한 건 지난 영상에서 정리했어요.'),
    ]),
    ch('1월 중순: 연말정산', '1월 중순', '1월 중순: [연말정산]', 'Mid-January: Year-End Tax', SRC_YE, [
        A(R('a korean office worker in his early fifties at his desk in the evening checking'),
          '두 번째는 1월 중순, 연말정산이에요. 국세청 간소화 서비스가 해마다 1월 15일쯤 열려요. 직장인이라면 집과 관련된 공제 세 가지를 꼭 챙기세요.'),
        C('연말정산, 집 관련 공제 3가지', [('월세', '집 없는 세대주 · 세액공제', 'green'), ('주택담보대출 이자', '조건 맞는 집 한 채 · 소득공제', 'green'),
                                     ('주택청약저축', '집 없는 세대주 · 소득공제', 'green')],
          '월세를 내는 분, 조건에 맞는 집을 대출로 산 분, 그리고 청약저축을 붓는 집 없는 세대주예요. 각각 소득이나 집값 조건이 있으니 해당되는지 확인하세요.'),
        A(R('a young korean woman in her mid twenties sitting in a small studio apartment in'),
          '특히 월세는 간소화 서비스에 자동으로 안 뜨는 경우가 많아요. 임대차계약서와 이체 내역으로 직접 넣어야 해요. 집주인 동의는 필요 없어요. 놓쳤다면 5월에 따로 신청해도 돼요.'),
        A(R('a young korean woman in her thirties at a bank window receiving a printed accoun'),
          '청약저축 공제는 하나 더 챙길 게 있어요. 가입한 은행에 무주택 확인서를 내야 공제가 돼요. 한 번도 안 냈다면 은행 앱에서 먼저 확인해 보세요.'),
        A(R('an empty office desk at dawn on a cold january morning'),
          '회사마다 서류 마감일이 달라요. 보통 1월 말에서 2월 초예요. 결과는 2월이나 3월 월급에 반영되니, 회사 공지를 놓치지 마세요.'),
    ]),
    ch('2월 10일: 월세 받는 집주인', '2월 10일', '2월 10일: [집주인] 신고', 'February 10', SRC_RENT, [
        A(R('a quiet korean apartment hallway with a row of identical doors'),
          '세 번째는 2월 10일이에요. 이번엔 반대로 월세를 받는 집주인 이야기예요. 주택 임대로 돈을 번 분은 지난해 임대 수입을 이날까지 신고해야 해요.'),
        Q('2월 10일까지', '지난해 주택 임대 수입 · 임대 주택 현황\n= [사업장현황신고]', '임대 수입이 적어서 5월에 분리과세를 고를 분도 해야 함',
          '이름은 사업장현황신고예요. 임대 수입이 적어서 5월에 따로 떼어 세금을 낼 분도 해야 해요. 이걸 해 둬야 5월 신고 때 미리 채워진 안내를 받을 수 있어요.'),
        A(R("a woman"),
          '다만 집이 한 채뿐이고 아주 비싼 집이 아니라면, 월세를 받아도 세금이 없어서 보통 대상이 아니에요. 두 채 이상이거나 비싼 집을 세 준 분이 홈택스에서 신고하면 돼요.'),
        A(R('a korean woman in her fifties holding reading glasses and looking at a smartphone'),
          '임대 수입이 1년에 2천만 원 이하라면, 5월에 다른 소득과 합치지 않고 따로 떼어 세금을 낼 수 있어요. 어느 쪽이 나은지는 5월에 고르지만, 그 출발점이 바로 2월 신고예요.'),
    ]),
    ch('3월 중순: 공시가격 미리 보기', '3월 중순', '3월 중순: [공시가격] 열람', 'Mid-March: Price Preview', SRC_PRICE, [
        A(R('an older korean woman comparing two papers side by side at a kitchen table'),
          '네 번째는 3월 중순이에요. 정부가 매긴 내 집 공시가격 초안을 미리 보여 주는 기간이에요. 작년엔 3월 18일부터 20일 동안이었어요.'),
        TL('공시가격 일정 (2026년 기준)', [('3월 중순', '초안 열람·의견 제출', 'orange', True), ('4월 30일', '결정 공시', 'red'),
                                     ('5월 말까지', '이의신청', 'orange'), ('6월 말', '결과 회신', 'green')],
           '이때 가격이 너무 높다고 생각되면 의견을 낼 수 있어요. 부동산 공시가격 알리미 사이트나 구청 민원실에서요. 근처 비슷한 집 거래 가격을 같이 내면 설득력이 있어요.'),
        A(R('a calm korean woman in her fifties at a home desk with a laptop open'),
          '왜 중요하냐면, 공시가격이 기준선을 넘느냐에 따라 종부세를 낼지 말지가 갈리는 집이 있거든요. 기준선 바로 위에 걸친 집이라면 이 기간에 꼭 확인하세요.'),
        A(R('a quiet korean residential street in winter with a single older person walking a'),
          '단독주택은 조금 달라요. 구청이 가격을 정하는데, 일정은 아파트와 비슷하게 봄에 열람하고 4월 말에 정해져요. 구청 소식지나 홈페이지 공고를 확인하세요.'),
    ]),
    ch('4월 말: 공시가격 확정', '4월 말', '4월 말: [확정]과 이의신청', 'End of April: Final Prices', SRC_PRICE, [
        A(R('a mailbox in a korean apartment lobby with a few white envelopes inside'),
          '다섯 번째는 4월 말이에요. 의견을 반영해서 공시가격이 확정돼요. 작년엔 4월 30일이었어요.'),
        A(R('a korean woman in her sixties at a government office counter submitting papers'),
          '확정된 가격도 이의신청을 할 수 있어요. 공시 뒤 한 달 안쪽, 작년엔 5월 29일까지였어요. 3월에 놓쳤다면 이번이 마지막 기회예요.'),
        A(R('a long row of korean apartment buildings at night with many lit windows'),
          '반대로, 공시가격이 낮게 잡히는 게 늘 좋은 건 아니에요. 대출 한도나 보상 가격 기준이 되기도 하거든요. 내 상황에 맞춰 판단하세요.'),
    ]),
    ch('5월 31일: 종합소득세·양도세', '5월 31일', '5월 31일: [신고] 마감', 'May 31', SRC_MAY, [
        A(R('a korean man in his fifties at a kitchen table early in the morning writing on a'),
          '여섯 번째는 5월 31일이에요. 올해는 월요일이에요. 지난해 소득을 신고하는 종합소득세 마감일인데, 집과 관련해서 꼭 챙길 사람이 세 부류예요.'),
        C('5월 31일까지 신고할 사람', [('월세 받는 집주인', '임대 수입 · 적으면 분리과세 선택', 'orange'),
                                  ('지난해 집을 두 번 이상 판 사람', '양도세 확정신고 (합쳐서)', 'red'),
                                  ('연말정산 공제를 놓친 직장인', '월세·대출이자 등 추가', 'green')],
          '월세를 받은 집주인, 지난해 집을 두 번 이상 판 사람, 그리고 연말정산 때 월세나 대출 이자 공제를 놓친 직장인이에요.'),
        A(R('a calm korean tax office lobby with a row of empty waiting chairs'),
          '집을 두 번 판 분은 판 때마다 예정신고를 했더라도, 5월에 한 번 더 합쳐서 신고해야 해요. 합치면 세율 칸이 올라가서 세금이 더 나올 수 있거든요.'),
        A(R('a korean tax office service counter seen from the waiting area'),
          '반대로 지난해 집을 한 채만 팔고 예정신고를 제때 했다면, 5월에 다시 할 필요는 없어요. 그리고 예정신고를 놓쳤다면 5월 전에 서둘러 기한 후 신고를 하는 게 가산세를 줄이는 길이에요.'),
    ]),
    ch('6월 1일: 보유세 기준일', '6월 1일', '6월 1일: [보유세] 기준일', 'June 1', SRC_JUN, [
        A(R('a calendar page for june on a kitchen wall with a single day circled in pen'),
          '일곱 번째, 올해 가장 중요한 날 중 하나예요. 6월 1일. 재산세와 종부세는 이날 집을 가진 사람에게 1년 치가 통째로 나와요.'),
        CMP('잔금 날짜와 올해 보유세', ('6월 1일까지 잔금', ['올해 보유세 {산 사람}이'], 'green'),
            ('6월 2일부터 잔금', ['올해 보유세 [판 사람]이'], 'red'),
            '그래서 집을 사고팔 때 잔금이 6월 1일 당일까지면 산 사람이, 6월 2일부터면 판 사람이 올해 보유세를 내요. 하루 차이로 1년 치가 갈려요.'),
        A(R('a young korean couple signing a home purchase contract at a real estate office'),
          '올봄에 집을 사고팔 계획이라면, 계약서 쓸 때 잔금일을 이 기준으로 맞춰 보세요. 파는 쪽은 5월 말까지, 사는 쪽은 6월 2일 이후가 유리해요.'),
        A(R('a korean couple in their thirties carrying moving boxes into a new apartment'),
          '이사하느라 6월 1일에 잠깐 집이 두 채가 되는 분도 있죠. 그럴 땐 종부세가 두 채로 계산될 수 있어요. 이 경우는 9월에 신청하면 한 채로 봐 줘요. 9월 날짜와 짝으로 기억하세요.'),
    ]),
    ch('7월 16~31일: 재산세 1기', '7월', '7월: 재산세 [1기]', 'July: Property Tax I', SRC_PROP, [
        A(R('a stack of envelopes on a doormat inside an apartment entrance'),
          '여덟 번째는 7월이에요. 16일부터 말일까지 재산세 첫 번째 몫을 내요. 주택은 1년 치의 절반, 그리고 상가 같은 건물분이 이때 나와요.'),
        A(R('an older korean man in his sixties standing at an apartment mailbox area holding'),
          '집 재산세가 1년에 20만 원 이하면 7월에 한 번에 다 나와요. 9월엔 고지서가 안 오는 거죠. 그래서 9월에 아무것도 안 왔다고 놓친 게 아니에요.'),
        A(R('a glass office tower in seoul at night with warm lit windows'),
          '상가나 오피스텔을 가진 분은 7월에 건물분, 9월에 땅에 대한 몫이 따로 나와요. 그래서 두 달 모두 금액이 꽤 커요. 여름 지출 계획에 미리 넣어 두세요.'),
        A(R('a large old wall clock in a dark living room with its hands almost at midnight'),
          '올해 7월 31일은 토요일이라, 마감이 다음 평일로 넘어가요. 그래도 미리 내는 게 편해요. 기한을 넘기면 바로 가산세가 붙거든요. 자동이체를 해 두면 잊을 일이 없어요.'),
        A(R('close-up of a hand holding a smartphone in a cozy living room'),
          '재산세는 위택스나 은행 앱, 신용카드로도 낼 수 있어요. 고지서를 잃어버려도 앱에서 조회되니 걱정 안 하셔도 돼요.'),
    ]),
    ch('9월 16~30일: 재산세 2기·종부세 신청', '9월', '9월: 재산세 2기·[종부세 신청]', 'September: Two Deadlines', SRC_SEP, [
        A(R('a calm korean couple in their sixties sitting at a tax consultant'),
          '아홉 번째는 9월 16일부터 30일까지예요. 이 보름 동안 두 가지가 겹쳐요. 하나는 재산세 두 번째 몫이에요. 주택 나머지 절반과 땅에 대한 재산세예요.'),
        C('9월 16~30일, 종부세 신청할 사람', [('일시적 2주택', '새 집 산 뒤 기간 안에 옛 집 처분', 'green'), ('상속받은 집', '요건 맞으면 주택 수에서 빼기', 'green'),
                                        ('지방 저가 주택', '수도권·광역시 밖 공시가격 낮은 집', 'green'), ('부부 공동명의 한 채', '한 채 특례 선택', 'orange')],
          '또 하나는 종부세 신청이에요. 두 채인데 한 채로 봐 달라는 신청이요. 이사하느라 잠깐 두 채가 된 분, 물려받은 집, 지방의 싼 집, 부부 공동명의 한 채라면 이 기간에 신청하세요.'),
        A(R('a korean couple in their sixties sitting at a kitchen table at night'),
          '이걸 놓치면 12월 고지서에 일반 계산으로 나와요. 한 번 신청해 두면 다음 해부터는 바뀐 게 없으면 다시 안 해도 되고요.'),
        A(R('a quiet korean apartment living room at night, an envelope and reading glasses o'),
          '올해부터 실거주 한 채는 종부세 공제가 커지는데, 거주를 어떻게 확인할지는 시행령에서 정해져요. 9월 안내문에 신청이 필요한지 나오면 꼭 챙기세요.'),
    ]),
    ch('11월 말 ~ 12월 15일: 종부세', '12월 15일', '12월 15일: [종부세]', 'December 15', SRC_DEC, [
        A(R('a young korean man in his thirties opening a tax notice envelope at a small apar'),
          '열 번째와 열한 번째는 묶어서 볼게요. 11월 말쯤 종부세 고지서가 오고, 12월 1일부터 15일까지 내요. 올해 12월 15일은 수요일이에요.'),
        A(R('an older korean man carefully reading a document with a magnifying glass'),
          '고지서가 오면 한 채로 계산됐는지, 나이와 보유 공제가 들어갔는지 꼭 보세요. 9월 신청을 놓쳤다면 12월 15일 전에 직접 신고하면서 바로잡을 수 있어요.'),
        A(R('a calculator, reading glasses and a cup of barley tea on a wooden table under a'),
          '세금이 많으면 나눠 낼 수 있어요. 일정 금액을 넘으면 일부를 6개월 뒤에 내는 분납이 돼요. 고지서 확인법은 지난 영상에 자세히 정리해 뒀어요.'),
        A(R('an elderly korean couple sitting side by side on a sofa with a notepad and a pen'),
          '나이가 많고 소득이 적은 한 채 집주인이라면, 집을 팔거나 물려줄 때까지 종부세 내는 걸 미루는 납부유예도 있어요. 이것도 12월 15일 전에 신청해야 해요.'),
    ]),
    ch('12월 31일: 지금 공제로 파는 마지막 날', '12월 31일', '12월 31일: [마지막] 날', 'December 31', SRC_END, [
        A(R('a wall calendar for december on a kitchen wall with the last week circled in red'),
          '마지막 열두 번째는 12월 31일이에요. 팔 계획이 있는 분에게 올해 마지막 날은 특별해요. 지금 규칙의 장기보유공제로 팔 수 있는 마지막 해거든요.'),
        TL('1주택 장기보유특별공제 (12억 넘는 집)', [('2027년 양도', '보유 4% + 거주 4% (지금 그대로)', 'green', True),
                                          ('2028년 양도', '보유 2% + 거주 6%', 'orange'), ('2029년~', '거주 8%만', 'red')],
           '12억 원이 넘는 집 한 채를 오래 갖고 있었지만 덜 산 분이라면, 내년부터 공제가 줄어요. 2029년부터는 직접 산 기간만 쳐 줘요.'),
        A(R('two paths in an autumn forest, one longer winding road and one shorter steep path'),
          '다주택자의 중과도 올해가 가장 낮아요. 그래서 팔 계획이 있던 분이라면 잔금일이 올해 안인지 내년인지가 큰 차이예요. 다만 세금 때문에 안 팔 집을 서둘러 팔 필요는 없어요.'),
        A(R('a calendar with a two-day gap highlighted between two dates'),
          '하나 조심할 건, 중과가 낮아지는 건 2년 이상 가진 집이에요. 그리고 판 날은 계약일이 아니라 잔금일이에요. 12월에 계약해도 잔금이 1월이면 내년에 판 집이 돼요.'),
        A(R('a bank counter seen from behind the customer, two hands passing a pen across the'),
          '연말 마지막 주는 은행도, 등기를 맡는 법무사도 가장 바쁜 때예요. 올해 안에 잔금을 치를 계획이라면 크리스마스 전으로 여유 있게 잡는 게 안전해요.'),
    ]),
    ch('사람마다 다른 마감', '내 마감', '사람마다 [다른] 마감', 'Your Own Deadlines', SRC_ROLL, [
        A(R('an hourglass with gold sand running out on a dark wooden desk next to a stack of'),
          '달력에 없는 마감도 있어요. 내가 집을 사고팔거나 물려받은 날부터 시계가 돌아가는 마감이에요.'),
        C('그날부터 세는 마감', [('집을 샀을 때', '취득세 60일 안에', 'orange'), ('집을 팔았을 때', '판 달 말일 + 2개월 · 예정신고', 'red'),
                              ('증여받았을 때', '받은 달 말일 + 3개월', 'orange'), ('상속받았을 때', '돌아가신 달 말일 + 6개월', 'green')],
           '집을 사면 60일 안에 취득세, 팔면 판 달 말일부터 두 달 안에 양도세 예정신고, 증여받으면 석 달, 상속받으면 여섯 달 안에 신고해요.'),
        A(R('a red string tied around a finger as a reminder'),
          '이 마감들은 안내문이 늦게 오거나 안 오기도 해요. 그래서 계약하는 날, 그 자리에서 휴대폰 달력에 마감일을 바로 적어 두는 게 제일 확실해요.'),
        A(R('a person handing a smartphone to another person at a kitchen table'),
          '부모님 댁이라면 이번에 휴대폰 달력에 열두 날짜를 반복 일정으로 넣어 드리세요. 7월과 9월 재산세, 6월 1일, 12월 15일만 넣어 둬도 놓칠 일이 확 줄어요.'),
    ]),
    ch('흔한 착각 4가지', '착각', '흔한 [착각] 4가지', 'Four Common Myths', SRC_ALL, [
        CL('세금 날짜, 흔한 착각', [dict(text='고지서가 안 오면 낼 세금도 없다', mark='x'), dict(text='6월 1일 전 잔금이면 보유세는 판 사람이 낸다', mark='x'),
                              dict(text='비과세면 신고할 필요 없다', mark='x'), dict(text='종부세 특례는 고지서 보고 신청해도 된다', mark='x')],
           '흔한 착각 네 가지예요. 고지서가 안 오면 세금도 없다, 6월 1일 전 잔금이면 판 사람이 낸다, 비과세면 신고 안 해도 된다, 종부세 특례는 고지서 보고 신청해도 된다.'),
        A(R('a korean couple in their fifties sitting at a kitchen table at night looking wor'),
          '특히 첫 번째요. 취득세나 양도세처럼 내가 먼저 신고해야 하는 세금은 고지서가 안 와요. 몰랐다고 해도 가산세는 그대로 붙어요.'),
        A(R('a pair of reading glasses resting on top of a closed notebook'),
          '그리고 네 번째요. 9월에 신청을 놓쳐도 12월에 신고로 바로잡을 수는 있지만, 그때는 직접 계산해서 신고해야 해서 훨씬 번거로워요. 9월이 편한 길이에요.'),
        A(R('a quiet tax office meeting room with two empty chairs and a closed folder'),
          '오늘 날짜들은 집 한두 채 가진 보통 가정 기준이에요. 임대사업자로 등록했거나 집이 여러 채라면 챙길 날짜가 더 있으니, 연초에 세무사와 한 번 달력을 맞춰 보세요.'),
    ]),
    ch('마무리', '마무리', '도장은 [천천히]', 'Facts First', SRC_ALL, [
        CL('2027 부동산 세금 달력', [dict(text='1월 1일 기준일 · 1월 중순 연말정산 · 2월 10일 임대 신고', right='1~2월', right_color='green'),
                                dict(text='3월 중순 열람 · 4월 말 확정 · 5월 말 이의신청', right='공시가격', right_color='orange'),
                                dict(text='5월 31일 종합소득세·양도세 확정신고', right='5월', right_color='orange'),
                                dict(text='6월 1일 보유세 기준일', right='6월', right_color='red'),
                                dict(text='7월·9월 재산세 · 9월 종부세 신청', right='7·9월', right_color='orange'),
                                dict(text='12월 15일 종부세 · 12월 31일 마지막 날', right='12월', right_color='red')],
           '정리할게요. 1월과 2월엔 기준일과 연말정산, 집주인 신고. 봄엔 공시가격 확인. 5월 31일 신고, 6월 1일 기준일, 7월과 9월 재산세와 종부세 신청, 그리고 12월이에요.'),
        Q('여러분의 달력', '올해 가장 먼저 챙길 날짜는?\n1. 연말정산 (1월)\n2. 6월 1일 잔금\n3. 9월 종부세 신청', '번호로 남겨 주세요',
          '여러분은 올해 어느 날짜를 가장 먼저 챙기실 건가요? 1번 1월 연말정산, 2번 6월 1일 잔금, 3번 9월 종부세 신청. 번호로 댓글 남겨 주세요. 새해 복 많이 받으세요.'),
        dict(kind='title', title='다음 영상\n{매주 화·금 저녁 6시}', sub='구독하고 놓치지 마세요 · 도장찍기전에',
             voice='도장찍기전에는 매주 화요일과 금요일 저녁 6시에 새 영상으로 찾아옵니다. 도장은 천천히, 팩트는 먼저.'),
    ]),
]

meta = {
    'format': 'long', 'rate': '+30%', 'voice_style': 'M1', 'field': 'realestate', 'card_theme': 'dark',
    'script_version': 'v8 실용형 (12/21 사장님 "ㄱㄱ" — 14번처럼 날짜+할 일 체크리스트, v9 이야기형 안 씀, 롱폼 20과 겹치지 않게 부동산 세금 날짜만)',
    'privacy': 'private',
    'fact_check': (
        '2026-12-21 확인. 공개 2027-01-01(금). 요일: 2027-05-31 월, 07-31 토, 12-15 수(파이썬 계산). '
        '[1/1] 공시가격 기준일 1월 1일(국토부 "1월 1일 기준 조사·산정", 2026.3.13 발표). 2027 양도 중과 +5%p/+10%p·종부세 실거주 1주택 공제 14억 2027년분부터(롱폼 15·19 fact_check, 12.2 본회의). '
        '[연말정산] 간소화 서비스 매년 1월 15일 개통 원칙, 2026.1.15 개통(국세청 nttSn 1347979), 2027 날짜는 공식 발표 전(tilnote 12.5) → 대본 "1월 15일쯤". 회사 제출 1~2월, 2~3월 급여 반영(회사마다 다름). 월세 세액공제·주담대 이자 상환액 소득공제·주택청약저축 소득공제(무주택 세대주 등 조건) — 금액·한도는 말하지 않음(롱폼 20과 중복 방지). 월세는 간소화 자동 제공 안 되는 경우 많음, 계약서·이체내역, 집주인 동의 불필요, 5월 종소세 신고·경정청구로 추가 가능. '
        '[2/10] 주택임대 사업장현황신고 매년 2월 10일, 2026년 귀속분 2027.2.10(수)(findsemusa·taxtimes 273387·국세청), 분리과세(2천만 이하) 선택자도 신고, 신고해야 5월 모두채움 안내(taxtimes). 1주택(기준시가 12억 초과 제외) 월세 비과세(소득세법 12조). '
        '[공시가격] 2026 공동주택: 열람·의견청취 3.18~4.6(20일), 결정 공시 4.30, 이의신청 ~5.29, 회신 6.26(국토부·KDI 경제정보센터·뉴시스). 부동산공시가격알리미·시군구 민원실·한국부동산원. '
        '[5/31] 종합소득세 확정신고 5.1~5.31(소득세법 70조), 양도세 확정신고 한 해 2건 이상 양도 시 합산(110조, 롱폼 19 동일). '
        '[6/1] 재산세·종부세 과세기준일 6월 1일(지방세법 114조·종부세법 3조), 6.1 당일 잔금 → 매수자(롱폼 19 동일). '
        '[재산세] 7.16~31 주택 1/2+건축물, 9.16~30 주택 1/2+토지, 주택분 20만 원 이하 7월 일괄(서울시 미디어허브·YTN 2026.7·wikidocs). 기한이 토요일이면 다음 날(지방세기본법 기한 특례) → 2027.7.31 토 → 8.2(월), 대본은 "다음 평일". '
        '[9월 종부세] 9.16~30 합산배제·1세대1주택 과세특례(일시적 2주택·상속주택·지방 저가주택)·부부 공동명의 특례 신청(국세청 nttSn 1354762, 롱폼 14). 최초 제출 다음 해부터 변동 없으면 계속 적용(국세청). 실거주 14억 거주 확인 방법은 시행령 미정(taxmedicenter·tilnote) → "9월 안내문 확인". '
        '[12월] 종부세 고지 11월 하순, 납부·신고 12.1~15, 9월 미신청 시 12월 신고로 특례 적용, 분납 250만 원 초과(롱폼 14 동일). '
        '[12/31] 1주택 장특공 2027 양도까지 현행(보유 4%+거주 4%), 2028 보유 2%+거주 6%, 2029~ 거주 8%(롱폼 15·19), 다주택 중과 2027 최저. '
        '[수시 마감] 취득세 유상취득 60일, 무상(증여) 취득일 속한 달 말일부터 3개월, 상속 6개월(지방세법 20조, 2023 개정), 양도세 예정신고 판 달 말일부터 2개월(소득세법 105조), 증여세 3개월·상속세 6개월(상증법 68·67조). '
        '[제외] 간주임대료 2주택 확대(단일 출처)·사업장현황신고 가산세율(출처 엇갈림)·2027 공시가격 정확한 날짜(미발표)·세컨드홈 지역 확대 시행령 날짜는 말하지 않음.'),
    'thumbnail': {'style': 'v8', 'scene_prompt': R('a detective looking closely at a calendar on a wall with several dates circled'),
                  'lines': ['"이 날 놓치면"', '세금 [더 냅니다]'], 'tag': '2027 세금 달력'},
    'thumbnail_b': {'style': 'v8', 'scene_prompt': R('a wall calendar with a few dates circled in red pen and a cup of coffee on the d'),
                    'lines': ['"6월 1일 하루 차이로"', '1년 치 [세금]?'], 'tag': '날짜 12개'},
    'upload': {
        'title': '2027 부동산 세금 달력, 놓치면 손해 보는 날짜 12개 (재산세·종부세·양도세·공시가격 이의신청·연말정산)',
        'hook': ('집을 가진 분이라면 2027년 달력에 꼭 동그라미 쳐 둘 날짜 12개.\n'
                 '하루만 늦어도 가산세가 붙거나, 받을 수 있던 혜택이 사라지는 날들입니다. 1월 1일 기준일부터 12월 31일까지 날짜마다 할 일을 정리했습니다.'),
        'covers': ['2027 세금 달력 — 상반기 6개·하반기 6개',
                   '1월 1일 — 공시가격 기준일',
                   '1월 중순 — 연말정산, 집 관련 공제 3가지',
                   '2월 10일 — 월세 받는 집주인 사업장현황신고',
                   '3월 중순 — 공시가격 열람·의견 제출',
                   '4월 말 — 공시가격 확정·이의신청',
                   '5월 31일 — 종합소득세·양도세 확정신고',
                   '6월 1일 — 보유세 기준일, 잔금 하루 차이',
                   '7월 16~31일 — 재산세 1기',
                   '9월 16~30일 — 재산세 2기·종부세 특례 신청',
                   '11월 말~12월 15일 — 종부세 고지·납부',
                   '12월 31일 — 지금 장기보유공제로 파는 마지막 날',
                   '사람마다 다른 마감 — 취득세 60일·예정신고 2개월',
                   '흔한 착각 4가지'],
        'as_of': '2026년 12월 21일 기준 (2027년 날짜는 법정 기한과 2026년 일정 기준 · 공시가격·연말정산 정확한 날짜는 발표 후 확인)',
        'sources': ['국토교통부 2026년 공동주택 공시가격 일정 · 국세청 연말정산 간소화·사업장현황신고·종부세 안내',
                    '지방세법 제20조·제114조·제115조 · 종합부동산세법 제3조·제8조·제16조 · 소득세법 제70조·제105조·제110조',
                    '국회 본회의 의결 세법 개정안(2026.12.2) · 국세신문·이투데이(12.3) 보도'],
        'comment_question': '올해 가장 먼저 챙길 날짜는? 1. 연말정산(1월) 2. 6월 1일 잔금 3. 9월 종부세 신청 — 번호로 남겨 주세요.',
        'hashtags': ['#부동산세금', '#세금달력', '#재산세', '#종부세', '#양도세', '#공시가격', '#이의신청', '#연말정산',
                     '#보유세', '#6월1일', '#2027년', '#5060', '#재테크', '#도장찍기전에'],
        'tags': ['2027 부동산 세금', '부동산 세금 달력', '세금 일정 2027', '재산세 납부기간', '재산세 7월 9월', '종부세 납부기간',
                 '종부세 합산배제 신청', '종부세 1주택 특례 신청', '공시가격 열람', '공시가격 이의신청', '보유세 기준일 6월 1일',
                 '잔금일 보유세', '양도세 확정신고', '양도세 예정신고', '주택임대 사업장현황신고', '연말정산 월세',
                 '취득세 신고기한', '장기보유특별공제 2028', '5060 재테크', '도장찍기전에'],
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
