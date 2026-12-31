# 디지털 상품 관리

- **관리 화면 열기:** `business/open_admin.bat` (주소 http://127.0.0.1:8765, 이 컴퓨터에서만 열림)
- **유료 원고·PDF·장부·승인 기록:** `클로드코드1/도장찍기전에_상품/` (원드라이브라 두 컴퓨터가 같이 본다. git에 올리지 않는다)
- **시험:** `python -W ignore -m unittest business.tests.test_biz business.tests.test_ai_label` 와 `node --test business/shop/test/shop.test.mjs`
- **주간 보고:** `python -m business.biz.report` 또는 관리 화면 '주간 보고'

## 지킬 것
1. 확인·검수·승인은 사람이 관리 화면에서만 한다. Claude가 대신 이름을 적지 않는다.
2. 저장소가 공개다. 유료 원고, PDF, 매출, 손님 정보를 `business/`에 두지 않는다.
3. 다른 사업의 링크·고객·디자인을 가져오지 않는다(시험이 막는다).
4. 판결은 원문을 읽고 `data/cases.json`에 '원문 확인'으로 적은 뒤에만 상품에 연결한다.

## 결제 서버를 켜는 순서 (사장님 승인 뒤에만)
1. '출시 점검'을 모두 끝내고 판매자 정보를 채운다.
2. Cloudflare에 D1(주문)·R2(파일)를 만들고 `shop/schema.sql`을 넣는다. R2가 카드 등록을 요구하는지는 가입 화면에서 확인한다.
3. 토스 **시험** 열쇠를 사장님이 직접 넣고 `MODE=test`로 올린다. 구매·새로고침·환불·알림을 끝까지 해 본다. 시험 때는 진짜 PDF 대신 `test/sample.pdf`만 나간다.
4. 구매 화면의 결제창 부름은 공식 설명을 보고 썼지만 진짜로 열어 보지는 못했다. 토스 문서는 이 방식을 '구버전'이라고 적으므로, 시험할 때 새 방식(결제창형)으로 바꿀지 정한다.
5. 구매 화면을 여러 번 부르는 장난을 막도록 Cloudflare 횟수 제한을 켠다.
6. 승인된 상품만 담은 SQL: `python -m business.biz.shop_export`
7. 사장님이 승인하면 실제 열쇠를 넣고 `MODE=live`, `LIVE_APPROVED=yes`.
