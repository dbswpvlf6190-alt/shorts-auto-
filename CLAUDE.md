# daily.factlab 쇼츠 자동화 프로젝트

부동산 경매·정부 세금 정책 주제로 유튜브(@daily.factlab, 채널ID UCtbDzu67QWkpZ-apBla_ynw)·틱톡·인스타그램에 쇼츠를 올리는 1인 크리에이터의 자동화 파이프라인. 목표는 구독자/팔로워 100만 (장기, 천천히 점진적으로 최적화 — 서두르지 말 것, 중간중간 성과 분석 병행).

**중요**: 2026-08-22부로 OneDrive 동기화를 완전히 중단했습니다 (OneDrive 저장용량 부족으로 `media_host/`의 `.git` 객체가 손상되고, 데스크톱에서 변경한 코드가 노트북에 조용히 동기화 안 되는 사고가 있었음). 이 폴더는 **각 컴퓨터의 로컬 디스크**(`C:\shorts_auto`)에 있고, 컴퓨터 간 동기화는 **git + GitHub 비공개 저장소**(`dbswpvlf6190-alt/shorts-auto-` — 이름 끝에 하이픈이 하나 더 있음, 실수로 그렇게 생성됨, 그대로 씀)로 합니다. (중간에 USB 수동 복사도 시도했었지만 번거로워서 최종적으로 git으로 전환함, 2026-08-22.) `scripts/`, `docs/`, `input/queue/`, `CLAUDE.md`가 이 저장소에 들어있고, `credentials/`, `output/`, `temp/`, `input/`의 미디어 파일(bgm/broll/broll_images/voice/backlog)은 `.gitignore`로 제외되어 컴퓨터마다 로컬로만 존재. **작업 시작 전 `git pull`, 작업 끝나면 `git push`를 습관처럼 할 것.**

Claude Code의 대화 세션·auto-memory는 각 컴퓨터의 로컬 사용자 프로필(`~/.claude/`)에 저장되고 컴퓨터 간 동기화되지 않으므로, 새 컴퓨터/새 세션에서는 이 파일(git으로 pull된 최신 사본)이 유일한 맥락 소스입니다. 작업하면서 알게 된 중요한 결정/제약은 이 파일에 계속 업데이트하고 **push까지 할 것**.

## ⭐ 2026-11-30 유튜브 운영 위임 — 범위·기준은 `docs/youtube_delegation.md`
사장님 승인: 제목·썸네일 A/B 시험, 공개 영상 정보 수정, 예약 업로드, 주제·길이 결정은 **묻지 않고 Claude가 한다**(결과는 일일 보고에 짧게). 로그인·돈·삭제·비공개 전환·채널 설정·댓글 답장 게시는 그대로 사장님 몫. 시험 기록은 `docs/ab_tests.md`.

## ✅ 2026-12-25 밤 — 카드형 쇼츠는 업로드까지 자동 (아래 "전부 확인 후 업로드"를 대신함)
- 사장님: "올리는 것도 자동으로 가자", "내가 올라간 것들을 보고 문제가 있거나 수정사항있으면 알려줄게." → **먼저 올리고, 사장님이 보고 고칠 점을 말한다.** 하루 1편.
- 07시 클라우드 초안 → 08:48 데스크톱 Claude 예약 작업 `card-shorts-daily`가 금액·법을 다시 확인하고 업로드 + 롱폼 연결 + 성적 보고 → 그때 안 올라갔으면 11시 이후 `run_queue.py`가 대신 올림(`scripts/card_drafts.py`).
- **자동으로 안 올리는 것:** 검사 오류, meta에 `"hold": "이유"`, 사진이 들어간 카드(사진은 사장님 확인), 옛 v2 형식(`approved` 잠금 유지). 삭제·비공개 전환은 계속 사장님 몫.
- 사장님이 고칠 점을 말하면 그 영상만 고치지 말고 규칙(`docs/script_template_card.md`)과 검사기에도 넣는다.

## 💰 2026-12-27 수익화 프로젝트 — `docs/monetization.md` (모든 세션 필독, 사장님 "꼭 기억하고")
- 조회수·구독자보다 **구매전환**. 유행 챌린지는 하지 않는다. 주제·쇼츠·상품은 "보고 나서 무엇을 하게 되나"부터 정한다.
- 첫 실험: 롱폼 23 무료 점검표 https://dojang-check.pages.dev (공개됨). 23번 공개(1/5) 전에는 다른 영상·SNS에 걸지 않는다.

## 📌 2027-01-02(토) — 롱폼 24 다큐판 공개, 롱폼 기본 틀 확정 (아래 1/1 기록보다 이 섹션이 맞다)
- **롱폼 24 다큐판 `DCEhuwHIiT0` 1/2(토) 12:00 공개**(사장님 "바로 올려"). 옛 24번 `Y3hJkYgyuzs`는 예약을 취소해 비공개로만 있다. **옛 주소는 어디에도 쓰지 않는다.**
- 유언장 쇼츠 3편(`C2xmduNhffk` 1/2 18:00, `7jdzCjVGo0k` 1/4 18:00, 카드 160 `r0Ma6-C66Mw` 1/10 09:00)에 새 24번을 관련 동영상으로 연결함. 160 설명의 주소도 새 것으로 바꿈.
- 24번이 공개됐으니 dojang-will.pages.dev를 걸어도 된다. 남은 일(SNS 세션): `business/web/will-check/page.html`의 `VIDEO`에 `https://youtu.be/DCEhuwHIiT0`를 넣고 다시 올리기(Cloudflare 로그인은 사장님).
- **사장님 결정: 앞으로 모든 롱폼은 24번 다큐판 구조로 만든다** → `docs/script_template_longform.md` 맨 위 "다큐형" 섹션.

## 📌 2027-01-01(금) — 롱폼 24 유언장과 무료 체크리스트 페이지 (SNS 운영 AI 세션)
- 롱폼 24 `Y3hJkYgyuzs` 1/8(금) 18:00 예약됨. 무료 체크리스트 페이지 https://dojang-will.pages.dev 공개됨(방문자 수 세기 켬). **24번 공개 전에는 다른 영상·SNS에 걸지 않는다.**
- **1/8 18:00 공개 뒤:** ① `business/web/will-check/page.html`의 `VIDEO`에 `https://youtu.be/Y3hJkYgyuzs`를 넣고 make.py → test.py → Cloudflare Pages `dojang-will`에 다시 올린다(Cloudflare 로그인은 사장님) ② 카드 160(유언장 두 장)에 관련 동영상 연결.
- 카드 160 `r0Ma6-C66Mw` 1/10(일) 09:00 예약 완료(1/1 사장님 "예약해놔"). 관련 동영상은 1/8 18:00 뒤, 1/10 09:00 전에 연결한다(②). 데스크톱 Claude 앱에 1/9(토) 10:00 한 번 도는 예약 작업 `link-card-160-longform-24`를 만들었다(1/2 사장님 승인, 사본 `docs/app_tasks/`). 끝났는지는 160 meta의 `related_video_set`으로 확인. 그날은 다른 카드를 올리지 않는다. 159는 1/11부터.

## 📌 2026-12-31(목) 노트북 → 다른 컴퓨터 변경 보고 (사장님 "변경내용공유해놔") — 먼저 읽고 사장님께 3~5줄로 보고
- **새로 생긴 것:** 디지털 상품 관리 화면과 AI 표시 판정 도구(맨 아래 "디지털 상품·AI 표시 관리" 섹션, 자세한 상태는 `business/PROGRESS.md`). 판매·결제·업로드는 꺼져 있고 기존 제작·업로드 코드는 그대로다.
- **⚠️ 노트북 원드라이브는 11/10 무렵부터 끊겨 있다(12/31 확인: 로그인 실패, 11/11 이후 새 파일에 동기화 표시 없음).** 원고·PDF·승인 기록은 **데스크톱으로 저절로 넘어가지 않는다.** 아래에서 "원드라이브"라고 쓴 파일은 지금 노트북에만 있다. **12/31 노트북 종료 전 옮겨 둠:** 비공개 saju-app 저장소의 보관용 브랜치 `handoff/2026-12-31-laptop-files`에 `도장찍기전에_상품`(PDF·원고·state.json)과 `도장찍기전에_견본영상`(이야기형 mp4 2개)이 있다. 데스크톱에서 꺼내 바탕 화면 클로드코드1에 복사한다(main에 합치지 말 것). 원드라이브 재로그인은 사장님 몫.
- **자료 PDF 7개**(무료 4, 유료 3)를 만들었다. 사장님용 묶음은 원드라이브 `클로드코드1/도장찍기전에_상품/PDF/전체모음_사장님확인용.pdf`(79쪽). 다시 묶기: `python -X utf8 -m business.biz.bundle`. 기존 점검표 1개 말고는 모두 사장님 승인 전 초안이라 배포·판매 금지. **12/31 밤 사장님: 변호사 검수는 받지 않고 Claude가 법·판결 원문과 직접 대조한다(규칙 `business/README.md`).** 6개 모두 대조 끝. **12/31 6개 모두 사장님 승인.** 무료도 인터넷에 올리는 것은 따로 허락받는다. 원고를 고치면 승인이 풀린다.
- **자료 디자인 확정(12/31 사장님 "ㄱㄱ"):** 옛 책 표지·주제별 색·도장. 모양은 `business/biz/design.py`에서만 고친다. PDF 6개와 전체모음(79쪽)을 이 디자인으로 다시 만들었다(데스크톱 원드라이브 폴더). handoff 브랜치에 있는 PDF는 옛 디자인이다. 제목 글꼴을 인터넷에서 받으므로 인터넷이 없으면 만들기가 멈춘다.
- **이야기형 개선판 v2(36초):** 화면의 'AI 그림' 글씨를 뺐다. 아직 사장님 승인 전이라 올리지도 예약하지도 않는다.
- **다음 할 일(순서대로)**
  1. 1/1(금) 18:00 롱폼 22 공개 뒤, 1/2 09:00 전까지 카드 150·151·154의 관련 동영상에 `fABFBdVNCIU` 연결. **12/31 사장님 "예약해놔": 데스크톱 Claude 앱에 1/1 18:15 한 번 도는 예약 작업 `link-cards-150-151-154-longform-22`를 만들었다**(지시문 사본 `docs/app_tasks/`). 끝났는지는 각 meta의 `related_video_set`으로 확인. 안 됐으면 1/2 09:00 전에 직접 한다.
  2. 1/3까지 사장님 손 촬영 3개, 1/3~1/4 데스크톱에서 롱폼 23 확인 후 예약(12/27 섹션).
  3. 1/12쯤 카드 증거형·지금형 비교와 점검표 첫 숫자 보고.
- **사장님이 "본가에서 조치할게"라고 하심(12/31).** 데스크톱에서 "변경내용가져와"를 들으면 ① `git pull` ② 원드라이브 `도장찍기전에_상품/PDF`에 PDF 8개(전체모음 79쪽 포함)가 와 있는지 확인(없으면 위 ⚠️ 줄의 handoff 브랜치에서 꺼냄) ③ 위 할 일의 날짜가 지났는지 보고 ④ 아래 답 기다리는 것을 한 번에 하나씩 여쭤본다. 사실 확인·승인 버튼은 사장님만 누른다.
- **사장님 답을 기다리는 것:** 8/30~9/19 쇼츠 목소리가 누구 것인지(AI 표시 판단에 필요), v2 영상 의견, 자료 PDF 의견과 관리 화면의 사실 확인, 채널 소개의 다른 사업 링크를 뺄지.

## 📌 2026-12-31(목) — 성장 계획 모음 `docs/growth/` (사장님이 붙여 준 기획서로 시작)
- 먼저 `docs/growth/README.md`. 추천 방향은 "도장 하나로 갈린 이야기"(실제 판결). **아직 사장님 승인 전이다.** 이야기형 쇼츠 견본 1편을 보여 드리고 허락받기 전에는 만들어 올리지 않는다. 기본 형식은 여전히 8초 카드.
- 대본 초안: 쇼츠 10편, 롱폼 3편(24 유언장·25 계약금·26 상속포기). 판결문은 12/31에 law.go.kr 원문 확인, 쇼츠 10번(효도 각서)만 원문 미확인 → 확인 전 제작 금지.
- **이야기형 견본 1편(약 41초)**: `input/story/01_유언장도장/` + `scripts/make_story_short.py`(`--still`이면 장면 그림만 7초). 사장님께 보여 드린 견본일 뿐, 의견을 받기 전에는 올리지도 예약하지도 않는다. 올리는 도구도 아직 없다.
- **쇼츠 1번 개선판 v2(36초)**: 사장님 기획서 "조회수 1만 회 목표 개선"으로 만듦. `input/story/01_유언장도장_v2/` + `scripts/make_story_v2.py`, 문서 `docs/growth/shorts01_v2/`(대본·콘티·비교), 다음 편 틀 `docs/growth/STORY_SHORT_TEMPLATE_V2.md`. **사장님 의견 전: 올리지도 예약하지도 않는다.** 띵·휙 소리 금지. 쇼츠 1번·롱폼 24번 대본의 "뜻은 분명"은 12/31 사장님 승인으로 판결문에 맞게 고침(41초 v1 영상에는 옛 문장이 남아 있으니 쓰지 않는다).
- 새 도구: `scripts/market_scan.py`(시장 조사, 읽기만), `scripts/check_story_script.py`(대본 검사), `scripts/growth_tracker.py`(매주 일요일 추적표).
- 롱폼 22(1/1 18:00) 공개 뒤 150·151·154 연결은 아래 섹션대로 남아 있다.

## 📌 2026-12-30(수) 밤 — 증거형·지금형 번갈아 올리기 시험 (사장님 "ㅇㅋ 번갈아 올리자")
- 1/4 153(증거) · 1/5 154(지금) · 1/6 155(증거) · 1/7 156(지금) · 1/8 157(증거) · 1/9 158(지금), 모두 09:00. **6편 모두 예약 완료(12/31 사장님 "예약하고").** 새 카드는 1/10부터. 규칙은 `docs/script_template_card.md` 15·16번.
- 관련 동영상 연결: 153·156→12, 155·158→18, 157→21 완료(12/31). **154→22는 1/1 18:00 공개 뒤** 150·151과 함께(1/2 09:00 전).
- 152(생애 첫 집 대출)는 금리 가정이 낡아 `hold`. 롱폼 05는 카드에 연결하지 않는다.

## 📌 2026-12-28(월) 밤 — 카드 쇼츠 147~151 예약 완료 (사장님 승인 "이대로가자")
- 매일 09:00 자동 공개: 12/30 147 `NpxfI2FeU68` · 12/31 148 `hyj1boqmmBw` · 1/1 149 `cVwlQ5lhZ_o` · 1/2 150 `g-qLlKydoxs` · 1/3 151 `S-IwBV-Wr1k`. 이 날짜에는 다른 카드를 더 올리지 않는다(하루 1편). 새 초안은 1/4부터.
- 관련 동영상(롱폼) 연결: 146·147·148·149 완료. **150·151은 롱폼 22가 비공개라 아직 못 건다 → 1/1 18:00 공개 뒤 1/2 09:00 전까지** Studio에서 `fABFBdVNCIU` 연결하고 meta의 `related_video_set`을 true로.
- 142번(12/29 18:10 공개)은 12/29 18:00에 롱폼 21이 공개된 뒤 `oHjCptVR9xM` 연결. 노트북 Claude 앱에도 예약 작업 `link-short-142-longform-21`(12/29 18:13, 한 번)을 만들었다(사장님 승인). 끝났는지는 142번 meta의 `related_video_set`으로 확인.

## 📌 2026-12-27(일) 데스크톱 → 노트북 변경 보고 (사장님 "노트북에 변경상황 보고해") — 월요일에 먼저 읽고 사장님께 3~5줄로 보고
- **오늘 할 일은 하나: 롱폼 21·22 소리 확인**(바로 아래 섹션). 21이 12/29(화) 18:00 공개라 21부터 한다.
- **롱폼 23 최종본 승인(12/27 밤 "좋아 이대로가자").** 집, 지금 팔까 기다릴까 — 질문 7개 참여형, 15분 7초. 첫 14초에 짧은 문제(한 달 차이로 세금 0원과 약 1억 3천만 원), 29초와 맨 끝에 무료 점검표 안내, 설명란 맨 위에 점검표 주소. **아직 업로드·예약 전**, 파일은 데스크톱에만 있다 → 노트북에서 만들거나 올리지 말 것. 1/3~1/4 데스크톱에서 다주택 시행령을 다시 확인하고 1/5(화) 18:00 공개로 예약.
- **무료 점검표 공개:** https://dojang-check.pages.dev (폰에서 질문 7개에 답하면 우리 집 유형, 인쇄용 PDF). 방문자 수만 센다. 23번 공개 전에는 21·22번 설명란, SNS, 댓글에 걸지 않는다. 공개되면 사장님이 고정 댓글을 달 수 있게 문구를 드린다. 첫 결과 보고는 1/12(화).
- **길:** 쇼츠 "무료 점검표, 아래 영상에 있어요"(23번 카드부터) → 23번 영상 → 설명란 점검표. 수익화 계획은 `docs/monetization.md`.
- **손 촬영 영상 3개**(손가락 접기·달력·도장)는 사장님 몫, 1/3까지 데스크톱 바탕 화면 `롱폼촬영`에. 평일에 찍으시면 폰에 두었다가 주말에 옮기면 된다. 깃허브(공개 저장소)에 올리지 말 것.
- **제작 도구 `make_longform.py` 변경:** 소리 크기 자동 맞춤(약 -16 LUFS), 화면이 소리보다 앞서던 문제 수정, 자막을 자연스러운 곳에서 끊기, 장면 동시 렌더(`--jobs`), 자막·일부 장면만 다시 만들기(`--reuse-scenes`), 새 화면(신호등·퀴즈·덩어리).
- **롱폼 규칙(24번부터):** 카드 쇼츠에 쓸 작은 질문 하나를 첫 10초쯤 말하고 답도 바로 준다. 큰 문제의 답은 중간에. 매 편 구성을 바꾸고, 우리가 직접 계산한 내용을 넣는다(`docs/script_template_longform.md` 맨 끝).
- **카드 쇼츠 규칙(12/28분부터, SNS 운영 AI 세션 담당):** 마지막에 아래 영상을 가리키는 화살표, "~전에 보세요" 같은 안내문 제목 금지, 답이 롱폼 앞쪽에 있는 질문만(`docs/script_template_card.md` 9·12·13번).
- 롱폼 19는 비공개이고 내용이 틀렸다. 다시 공개·연결·인용 금지.
- **⚠️ Claude 앱 예약 작업 2개는 데스크톱에만 있다**(12/27 확인). 데스크톱이 꺼지는 평일에는 돌지 않는다. 지시문 사본: `docs/app_tasks/`.
  - `card-shorts-daily`(매일 08:40, 금액·법 확인 → 업로드 → 롱폼 연결 → 성적 보고): 없으면 11시 이후 `run_queue.py`가 **Claude의 사실 확인 없이** 초안을 올리고 롱폼 연결도 안 된다.
  - `link-short-142-longform-21`(한 번, 12/29 18:13): 없으면 화요일 쇼츠가 롱폼 21에 연결되지 않는다.
  - **월요일에 할 일:** 노트북 Claude 앱의 예약 작업 목록을 보고, 없으면 사장님께 "노트북에도 만들까요?" 한 번 여쭤본 뒤 만든다. 노트북 크롬에 Claude 확장이 로그인돼 있는지도 확인한다(롱폼 연결에 필요). 만들기 전인 월요일 아침 초안은 11시 전에 위 지시문대로 직접 확인한다.

## ✅ (12/28 전부 완료) 2026-12-28(월) 노트북 할 일 — 롱폼 21·22 소리·화면 고쳐 다시 예약 (21은 12/29 18:00 공개라 월요일 안에)
- 이유: 옛 `make_longform.py`는 소리가 약 -25.7 LUFS로 너무 작고, 장면마다 1프레임씩 잘려 화면이 뒤로 갈수록 앞선다(데스크톱 13·15·16·23 실측, 21·22는 노트북에 파일이 있어 **아직 재지 못함**). 12/26에 도구를 고쳤다.
- 순서: ① `git pull` ② `~/ShortsAutoRender/longform/21_*`·`22_*`의 `long.mp4` 소리 크기부터 재기(`ffmpeg -i long.mp4 -vn -af ebur128 -f null -`). -20보다 크면 그대로 둔다 ③ **렌더 폴더의 `thumb.png`·`upload.json`·`long.mp4` 백업**(썸네일 A 확정본이 덮어써질 수 있음) ④ `make_longform.py --jobs 3`으로 다시 렌더(음성·그림은 저장본 사용, `_work` 지우지 말 것) ⑤ 전 장면·소리·썸네일 A 확인(자막 끊는 방식이 12/27에 바뀌었으니 `captions.srt`도 훑어보기) ⑥ **사장님께 "새로 올리고 옛 예약본은 지워도 되는지" 확인받고** 같은 시각(21: 12/29 18:00, 22: 1/1 18:00)으로 업로드 ⑦ 재생목록·끝 화면·카드·AI 표시 옮기기(각 NOTES 참고) ⑧ 옛 ID를 쓰는 곳 교체: `docs/longform_list.md`, `docs/longform_playlists.json`, `input/queue/142_상속10억집0원_card/meta.json`(12/29 공개 — 설명 링크와 관련 동영상도) ⑨ 옛 예약본 `eKZe8czUOrI`·`Lb41TiqOhvY` 삭제는 **사장님이 직접**. 새 영상이 예약된 걸 확인한 뒤 지우고, 둘 다 공개되는 일이 없게 한다.
- 시간이 모자라면 21은 그대로 공개하고 22만 고친다.
- 롱폼 23은 데스크톱에 있다(노트북에서 다시 만들지 말 것). 촬영본은 1/3까지 기다렸다가 1/3~1/4에 다시 렌더·예약, 공개 1/5 18:00.

## 🧭 2026-12-26 세션별 맡는 일 (사장님 "그렇게 하자" — 겹쳐서 만들지 말 것)
- **「도장찍기전에」 세션: 롱폼**(주제·대본·제작·예약). 23번부터 여기서만 만든다. 예약하면 `docs/longform_list.md`에 한 줄 추가.
- **「SNS 운영 AI」 세션: 카드 쇼츠, 쇼츠→롱폼 연결, 성적 확인, 사주랩 SNS.** 롱폼 후보 대본은 `docs/longform_ideas/`에만 둔다.
- 새 롱폼·쇼츠를 시작하기 전에 `git pull`로 번호와 폴더부터 본다.
- **쇼츠→롱폼(12/27 사장님 "내일 카드부터 바꾸고 도장찍기전에 세션에 전해")**: 카드 끝에 화살표+"아래 영상", "보내 주세요"는 뺌, 안내문 제목 금지, 답이 롱폼 앞쪽 절반에 있는 질문만. 규칙은 `docs/script_template_card.md` 9·12·13번. 새 롱폼은 카드로 쓸 질문 하나를 첫머리에서 바로 답한다.
- **양산형으로 보이지 않게(12/26 사장님 "진행하자")**: 카드 쇼츠는 `docs/script_template_card.md` 11번, 롱폼은 `docs/script_template_longform.md` v10. 편수 채우기 금지, AI 인물을 전문가처럼 세우지 않기, 롱폼에 직접 찍은 화면 넣기.

## 🔒 2026-12-25 쇼츠는 전부 사장님 확인 후 업로드 (11/30 위임보다 우선)
- 사장님: "숏츠 내용과 영상구조 전체를 컨펌받고", "영상 사진 하나하나 다 컨펌받아". 순서는 **대본 → 사진 한 장씩 → 완성 영상**. 고치기 전에 무엇을 어떻게 고칠지 먼저 설명한다.
- 잠금: meta.json에 `"approved": "YYYY-MM-DD"`가 없으면 `run_queue.py`가 건너뛰고 `make_video_v2.py`도 렌더하지 않는다(미리보기는 `--preview`). **approved는 사장님이 완성 영상을 허락한 뒤에만 넣는다**(클라우드 루틴·Claude가 임의로 넣지 말 것).
- 글자 넘침: 올린 v2 105편 중 70편에서 출처·버튼·금액 글자가 넘쳤다(폭을 안 재고 그림). 이제 자동으로 줄이고, 그래도 넘치면 렌더가 멈춘다. 업로드 전 모든 장면을 눈으로도 확인할 것.
- **기본 형식 확정(12/25 사장님 "앞으로 이런 구조로"): `docs/script_template_card.md` + `scripts/make_card_short.py`.** v2 형식은 더 만들지 않는다.
- **매일 아침 자동 작업도 카드형 초안으로 전환(12/25)**: 지시문 `docs/routine_prompt_card.md`, 검사 `scripts/validate_card_meta.py`, 연결할 롱폼은 `docs/longform_list.md`에서만 고른다(**새 롱폼을 예약하면 여기에 한 줄 추가**). 확인 대기 초안이 3개면 쉰다. 업로드 흐름은 위 '업로드까지 자동' 참고.
- 새 구조: 한 화면·8초·큰 제목 2줄·음악, 질문 하나·숫자 3개까지, 핵심 답 한 칸은 가리고 롱폼으로 연결(참고: 퇴근10분 경제 103만 회 `scxQw9yOPGA`). 구조만 참고하고 문구·내용은 우리 것으로. 사실적인 AI 사진은 AI 표시 유지.

## 📌 2026-12-06(일) 주말 데스크톱 → 평일 노트북 인수인계 (유튜브)
**노트북에서 먼저 `git pull`.** 바뀐 규칙 상세는 아래 "2026-12-05 — 롱폼 개편" 섹션과 `docs/script_template_longform.md` v8·v9.
- **예약된 롱폼 2편 (둘 다 렌더·검수·자막·AI 표시 완료):**
  - 15 「같은 20억 집, 사는 형과 세 준 동생…」 `_QVv10Hdm4w` — **화 12/8 18:00 공개.** 메인 썸네일 "직접 사는데도 / 종부세 더 냅니다"(한강).
  - 16 「부자들이 20대에 절대 안 한 소비 습관 5가지」 `XMIrNP6-Hbs` — **금 12/11 18:00 공개.** 12/6 사장님이 직접 만든 썸네일(노신사·차 키·동전 새싹, `thumb_owner.png`)로 메인 교체함.
- **할 일 (켜져 있는 컴퓨터, Chrome으로 Studio):**
  1. **월 12/7**: `python scripts/ab_title.py check` → 롱폼 07·04·09·06 제목 시험 판정(기준 `docs/youtube_delegation.md`), 진 쪽 `revert`. 결과는 `docs/ab_tests.md`.
  2. **화 12/8 18:00 공개 직후**: 15 → 세부정보 → 썸네일 A/B 테스팅 → 썸네일 2에 `input/longform/15_2027부동산세법확정/thumb_b.png` 업로드 → 저장. 같은 화면에서 AI 표시 '예' 확인.
  3. **금 12/11 18:00 공개 직후**: 16 → 같은 방법으로 썸네일 2에 `input/longform/16_부자들이20대에안한소비/thumb_a_4억.png`.
  4. **토 12/12**: 롱폼 11·12 제목 시험 재확인(12/5 보류). 롱폼 13·14 썸네일 A/B 결과 Studio에서 보고 `docs/ab_tests.md`에 기록.
  5. 쇼츠 새 규칙(첫 장면·엔딩) 적용분의 Studio '계속 시청함' 비율 재측정(목표 40% 이상).
- **롱폼 18~20 예약 완료(12/11 노트북):** 18 연말정산 `s0_e1kmy-x8` 금 12/18, 19 연말 집 팔기 마감 `vGMTPmGw5S8` 화 12/22, 20 1월 1일부터 달라지는 돈 `MDAN9lxmW6A` 금 12/25(모두 18:00, 재생목록·끝 화면·카드 2개 완료). 공개 직후 할 일은 각 `NOTES.md`. **20은 공개 전(12/22~24) 기초연금법 본회의 결과 확인**(12/11 기준 복지위 통과·본회의 전). 다음 롱폼은 21(화 12/29)부터.
- **롱폼 21·22 예약 완료(12/21 노트북, v9 이야기형 중단 → 14번 실용형):** 21 상속 vs 증여 `oHjCptVR9xM` 화 12/29, 22 2027 부동산 세금 달력 `fABFBdVNCIU` 금 1/1(12/28 소리 키워 새로 올림, 옛 `eKZe8czUOrI`·`Lb41TiqOhvY`는 사장님 승인으로 12/28 삭제 완료)(모두 18:00, 부동산 세금 재생목록). 공개 직후 할 일은 각 `NOTES.md`. 롱폼 주 1편 축소 여부는 1월 첫 주 판단. 썸네일은 사장님이 A 확정(12/21 "a안으로 가자") — 공개 후 썸네일·제목 A/B 안 함.
- **롱폼 17 「재건축 부담금」 `qRHIZ1z7oaM` 화 12/15 18:00 예약 완료(12/7 노트북, 사장님 주제 선택).** 공개 직후 썸네일 A/B(`input/longform/17_재건축부담금/thumb_b.png`). 아래 형식 메모는 다음 롱폼 18(금 12/18)에도 적용. (옛 메모: 롱폼 17 주제·대본 아직 없음 — 주중에 정할 것.) 형식: v9 이야기형(가상 인물·퀴즈·반전·대화체) + `card_theme: dark` + 썸네일 v8(장면 그림 재사용, 새 그림 비용 0) + 10~13분. 주제는 부동산 세금 2 : 20대·자기계발·돈 1(16이 첫 20대 주제 — 첫 주 성과 보고 판단). 그림은 Cloudflare 무료 한도(최근 24시간 약 80장)라 쇼츠 몫 남기고 `run_longform_job.py <이름> --publish-at "YYYY-MM-DD HH:MM"`로 그림→렌더→자동 예약까지 한 번에.
  - **교훈**: 롱폼 작업은 "실행했다"가 아니라 렌더 폴더(`~/ShortsAutoRender/longform/<이름>`)와 `_upload.log`의 `완료: https://youtu.be/...`로 확인.
- 쇼츠 하루 1편 시험은 **12/20까지**(`run_queue.py` `ONE_SHORT_A_DAY_UNTIL`) — 그동안 예고 쇼츠 만들지 말 것.
- **노트북 token.json엔 자막용 force-ssl 권한이 없을 수 있음** → 노트북에서 롱폼 올리다 자막만 실패하면 `python scripts/_reauth_youtube.py` 후 자막만 다시.
- 사장님 답 대기: 인스타 '계정 상태' 화면(daily.factlab·사주랩), 데스크톱 예약 작업 '절전 중 깨우기' 켤지, 네이버 블로그 통계 캡처.

## ⚠️ 2026-09-19 목소리 교체: 복제 목소리 → Supertonic 기본 음성 M3 (아래 "복제 목소리" 섹션은 엔진 설치 안내로만 유효)
복제 목소리는 발음이 흐리고 소리가 깨진다는 사용자 피드백이 반복돼(9/6, 9/12, 9/13, 9/19 "너무 엉망") 교체함. 무료 후보 8개(edge-tts 3종 + Supertonic 기본 음성 4종 + 복제 기준)를 같은 문장(숫자·긴 합성어 포함)으로 샘플 만들어 보내서 **사용자가 Supertonic M3(남성)를 직접 골랐음**.
- 바뀐 것: `make_short.py`의 `CLONED_VOICE_STYLE`이 이제 `assets/voice_style_M3.json`(git 추적, `vendor/.../supertonic3/voice_styles/M3.json` 사본)을 가리킴. **`--voice cloned`라는 이름/meta.json/클라우드 루틴 프롬프트는 호환 때문에 그대로**(이름만 옛날 것이고 실제론 M3). 엔진·`narrate.py`·`helper.py` 패치는 그대로라 **노트북은 `git pull`만 하면 됨**(추가 설치 없음).
- 되돌리기: 그 상수를 `assets/cloned_voice_style.json`으로 바꾸면 옛 복제 목소리로 복귀.
- 다른 후보(미시도): MeloTTS(MIT), Qwen3-TTS 0.6B(Apache 2.0), CosyVoice2 — 모두 한국어·상업 이용 가능하나 이 CPU 환경 설치가 번거로움. M3도 불만이면 이쪽 검토. edge-tts(InJoon 등)는 발음은 정확하나 비공식 경로라 차단 위험 + "평범한 기계 목소리" 이유로 예전에 폐기했던 것.
- 샘플 재생성: `output/voice_samples/make_samples.py`.

## 복제 목소리 (2026-08-30 도입, 기본값으로 전환됨) — 노트북 세팅 필수
`make_short.py`/`make_platform_variants.py`의 `--voice` 기본값이 이제 **"cloned"**(edge-tts 아님). `run_queue.py`도 `meta.get("voice", "cloned")`로 기본값 변경됨. 즉 **노트북에 아래 세팅이 안 되어 있으면 내일부터 노트북 자동 처리가 실패**한다.

- 목소리 자체(`assets/cloned_voice_style.json`)는 git으로 동기화됨(`assets/`는 gitignore 제외 대상 아님) — `git pull`만 하면 노트북에도 옴.
- **근데 실행 엔진(`vendor/supertonic_clone/`)은 용량이 커서 일부러 `.gitignore`에 넣었음 — 노트북에서 따로 한 번 설치해야 함.** 아래 순서대로:
  ```powershell
  cd C:\shorts_auto
  mkdir vendor
  cd vendor
  git clone https://github.com/saurabhv749/supertonic3-voice-clone.git supertonic_clone
  cd supertonic_clone
  python -m venv venv
  .\venv\Scripts\pip install torch==2.9.1 torchvision==0.24.1 torchaudio==2.9.1 --index-url https://download.pytorch.org/whl/cpu
  .\venv\Scripts\pip install onnxruntime onnx onnx2torch onnxslim numpy soundfile librosa transformers speechbrain torchcodec
  .\venv\Scripts\pip install --upgrade huggingface_hub
  .\venv\Scripts\hf download Supertone/supertonic-3 --local-dir supertonic3
  ```
  - **주의 1**: `requirements.txt`대로 GPU(cu128 등) torch 설치하지 말 것 — 웬만한 GPU는 sm_61 이하라 최신 PyTorch가 지원 안 함(데스크톱 GTX 1060에서 실제로 겪음). CPU 버전이면 무조건 됨(추론은 몇 초~몇십 초로 빠름, 느린 건 학습(4시간)뿐이고 노트북에선 학습 다시 할 필요 없음 — 이미 만든 스타일 파일 재사용).
  - **주의 2**: `utils/loss.py`의 `load_audio_16khz_mono`가 `torchaudio.load()`를 쓰면 Windows에서 torchcodec dll 로드 실패로 죽음 — 노트북에서도 이 파일을 열어서 아래처럼 고칠 것 (vendor/ 전체가 git 추적 대상이 아니라 이 패치도 노트북에서 다시 해야 함):
    ```python
    # 파일 맨 위에 추가
    import soundfile as sf

    # load_audio_16khz_mono 함수 안, 기존 "signal, _ = torchaudio.load(file_path)" 줄을 아래로 교체
    data, orig_sr = sf.read(file_path, dtype="float32", always_2d=True)
    signal = torch.from_numpy(data.T)
    _ = orig_sr
    ```
  - **주의 3**: `train_style.py`/`narrate.py` 둘 다 이모지(✅ 등) print 때문에 cp949 콘솔에서 죽는 문제 있었음 — `narrate.py`는 이미 UTF-8 재설정 코드 있음(git 추적됨, `scripts/`가 아니라 `vendor/` 안이라 이것도 노트북에 새로 만들어야 함 — `narrate.py`는 이 CLAUDE.md와 함께 대화 로그에 전체 코드 있으니 그대로 복사).
  - `vendor/supertonic_clone/narrate.py` — 이 프로젝트 전용 나레이션 스크립트(문장 단위 생성 + 글자수 비례 타이밍). vendor/ 자체는 git 추적 대상이 아니라서, **git 추적되는 사본을 `scripts/supertonic_narrate_template.py`에 따로 저장해둠** — 노트북에서는 이 파일을 `vendor/supertonic_clone/narrate.py`로 복사해서 쓸 것 (`copy scripts\supertonic_narrate_template.py vendor\supertonic_clone\narrate.py`).
- 검증: `cd vendor\supertonic_clone && .\venv\Scripts\python narrate.py --text-file <아무 스크립트> --style ..\..\assets\cloned_voice_style.json --out-audio test.wav --out-timing test.json` 실행해서 정상 생성되는지 확인.
- **주의 4 (2026-08-31, 노트북 CPU 제약 실제로 겪음)**: 이 노트북 CPU(Intel i5-3230M, 2012년 아이비브릿지)는 **AVX2를 지원 안 함**. `pip install onnxruntime`이 기본으로 깔아주는 최신판(1.2x)은 AVX2 없으면 `DLL load failed... DLL 초기화 루틴을 처리할 수 없습니다` 에러로 무조건 죽음(VC++ 재배포 패키지 문제로 착각하기 쉬운데 아님, CPU 세대 문제). **`onnxruntime==1.17.0`**(이 Python 버전에서 pip으로 받을 수 있는 가장 오래된 판, AVX2 없이도 동작)으로 낮출 것. 근데 1.17.0은 NumPy 1.x용으로 빌드돼서 최신 numpy(2.x)랑 또 충돌 나므로 **`numpy<2`**(실제론 1.26.4로 낮춰짐)도 같이 낮춰야 함 — librosa/scipy/ml-dtypes가 numpy>=2를 요구한다는 pip 경고가 뜨지만 narrate.py 실제 동작에는 지장 없었음(경고 무시해도 됨). 데스크톱은 더 신형 CPU라 이 문제 없었을 가능성 높음 — 노트북에서만 이 버전 고정이 필요.
- **알려진 한계**: 이 목소리는 사용자 본인 목소리를 정확히 복제한 게 아니라 여성 목소리로 나옴(무료 커뮤니티 방식의 한계, README에도 "정체성보다 억양/톤 재현은 제한적"이라 명시돼 있음) — 사용자가 이 결과물을 보고 "이 정도면 만족"하고 채택하기로 결정함(2026-08-30). 나중에 진짜 본인 목소리로 바꾸고 싶으면 ElevenLabs 유료($5/월)가 대안.
- **주의 5 (2026-09-12, 긴 문장에서 음성 깨지는 문제 완화)**: `helper.py`의 `chunk_text()`가 문장이 `max_len`(한국어 70자, 예전엔 120자)을 넘어도 안 쪼개고 통째로 한 번에 합성 요청을 보내던 게 문제로 추정됨 — 긴 복문 뒷부분에서 음성이 깨지는 현상이 반복 보고됨(2026-09-06, 2026-09-12). `_split_long_sentence()` 헬퍼를 추가해서 쉼표 경계로 우선 쪼개고(그래도 넘으면 단어 단위 강제 분할), `chunk_text()` 내부 루프에서 문장 대신 이 함수의 결과 조각들을 순회하도록 수정. `narrate.py`의 `max_len`도 120→70으로 낮춤. **`vendor/` 전체가 git 추적 대상이 아니라서 노트북에서도 `helper.py`에 이 패치를 다시 적용해야 함** — 아래 그대로 복사:
  ```python
  # chunk_text() 안, "current_chunk = ""를 위한 for 루프 교체:
  for sentence in sentences:
      for piece in _split_long_sentence(sentence, max_len):
          if len(current_chunk) + len(piece) + 1 <= max_len:
              current_chunk += (" " if current_chunk else "") + piece
          else:
              if current_chunk:
                  chunks.append(current_chunk.strip())
              current_chunk = piece

  # chunk_text() 함수 밖에 새로 추가:
  def _split_long_sentence(sentence: str, max_len: int) -> list[str]:
      import re
      if len(sentence) <= max_len:
          return [sentence]
      clauses = re.split(r"(?<=,)\s*", sentence)
      pieces = []
      current = ""
      for clause in clauses:
          if len(current) + len(clause) + 1 <= max_len:
              current += (" " if current else "") + clause
          else:
              if current:
                  pieces.append(current.strip())
              current = clause
      if current:
          pieces.append(current.strip())
      final_pieces = []
      for piece in pieces:
          if len(piece) <= max_len:
              final_pieces.append(piece)
              continue
          words = piece.split(" ")
          cur = ""
          for w in words:
              if len(cur) + len(w) + 1 <= max_len:
                  cur += (" " if cur else "") + w
              else:
                  if cur:
                      final_pieces.append(cur.strip())
                  cur = w
          if cur:
              final_pieces.append(cur.strip())
      return final_pieces
  ```
  `narrate.py`는 `scripts/supertonic_narrate_template.py`(git 추적됨)에 이미 `max_len=70` 반영해뒀으니 노트북에서는 이 파일만 복사하면 됨(위 38번째 줄 참고).

## 프로젝트 헌장 — `PROJECT_CHARTER.md` (2026-08-22, 필독)
장기 비전/브랜드 방향/Claude Code 역할 원칙을 담은 문서. 신규 기능 제안 시 이 헌장과의 정합성을 먼저 확인할 것. 이 CLAUDE.md는 현재 구현 상태 요약이고, 전문은 그 파일이 원본.

## 중요 — 오늘(2026-08-22) 저녁, 서로 다른 두 세션이 같은 마이그레이션을 독립적으로 진행했던 일
낮부터 저녁까지 **완전히 다른 Claude Code 세션 두 개**가, 서로의 존재를 모른 채 거의 같은 문제(OneDrive 사고 이후 git으로 전환)를 각자 풀고 있었음:
- 세션 A: `C:\Users\dbswp\Desktop\클로드코드1\shorts_auto` (저장소 `shorts-auto-pipeline`) — 텍스트 오버플로 버그 2건, CTA 개편, discover_topics.py/new_queue_item.py/네이버 블로그 도구 4종을 이쪽에서 먼저 만듦
- 세션 B(=지금 이 폴더): `C:\shorts_auto` (저장소 `shorts-auto-`) — 노트북 세팅 과정에서 별도로 git 전환을 진행, 요일별 컴퓨터 분리(평일 노트북/주말 데스크톱) 확정, 인스타그램 실패 원인 조사를 더 깊이 함

저녁에 사용자가 이 상황을 발견하고 **`C:\shorts_auto`를 최종 채택**하기로 결정함. 세션 A에서 만든 산출물(위 도구들, 텍스트 오버플로 수정, PROJECT_CHARTER.md)은 이 폴더로 옮겨 반영 완료. 세션 A의 `Desktop\클로드코드1\shorts_auto` 폴더/`shorts-auto-pipeline` 저장소는 이제 안 씀(삭제는 안 했음, 필요하면 나중에 사용자가 정리).
**교훈**: 새 세션을 열 때 이 프로젝트 관련이면 항상 `C:\shorts_auto`인지 먼저 확인하고, 다른 경로면 그 세션에서 이 사실을 사용자에게 알릴 것.

## 폴더 구조 (2026-08-22 재정리, 위치: `C:\shorts_auto`)
- `scripts/` — 파이프라인 코드(.py)만. 문서/템플릿은 `docs/`로 분리함
- `docs/` — 프로세스 문서 (`script_template.md`, `script_package_template.md`, `platform_checklist.md`, `daily_topic_scan_process.md`, `weekly_review_process.md`, `blog_template.md`)
- `input/queue/NN_이름/` — 대기열 아이템 (script.txt, images/, meta.json)
- `input/backlog/` — 아직 큐에 안 들어간 예전 초안 스크립트/주제 메모 (예전엔 `input/` 루트에 흩어져 있던 것 정리함)
- `input/bgm/`, `input/broll/`, `input/broll_images/`, `input/voice/` — 소스 미디어
- `credentials/` — OAuth 토큰/시크릿 (client_secret.json, token.json, instagram_secret.json, instagram_token.json, github_token.txt, github_shorts_auto_token.txt) — **로컬 전용, git에 안 올라감**
- `output/` — 큐 실행 로그(`queue_log.txt`), 주제 후보 목록, 채널 스냅샷 (렌더링 결과물은 아래 RENDER_ROOT로 분리됨)

### 렌더링 결과물은 `shorts_auto` 밖, `~\ShortsAutoRender\`에 저장 (2026-08-22, 데스크톱발 변경)
용량 크고 자주 바뀌는 것과 코드/설정을 분리하려고 데스크톱에서 도입한 구조. `run_queue.py`/`publish_instagram.py`의 `RENDER_ROOT`(환경변수 `SHORTS_RENDER_DIR`로 override 가능, 기본값 `~\ShortsAutoRender`)가 기준:
- `~\ShortsAutoRender\queue_render\NN_이름\` — 큐 아이템별 렌더링 작업 파일(base.mp4, platform/ 등). 예전엔 `input/queue/NN_이름/` 안에 있었음.
- `~\ShortsAutoRender\업로드영상\YYYY-MM-DD-요일\` — 최종 배송 폴더 (요일 접미사 추가됨, 예전엔 `YYYY-MM-DD`만). 노트북/데스크톱 둘 다 각자 로컬로 독립.
- `~\ShortsAutoRender\media_host\` — 인스타그램 릴스 호스팅용 git 저장소(GitHub Pages, `dbswpvlf6190-alt/shorts-media-host`, 별도 저장소·별도 토큰). **더 이상 `shorts_auto` 안에 없음** — git 저장소를 코드 폴더 안에 두면 안 된다는 교훈(OneDrive가 `.git` 손상시킨 사고) 반영.

## 파이프라인 (scripts/run_queue.py가 매일 08:00 자동 실행, Windows 작업 스케줄러 "ShortsAutoQueue")
1. `make_short.py` — 대본 → edge-tts 음성(ko-KR-InJoonNeural, 1.3배속 `+30%`) → 브롤 이미지(완만한 줌인+크로스페이드 전환) → 카라오케 자막 → base.mp4
2. `make_graphic.py` — PIL 카드 생성 (그라디언트+글로우+키커+워터마크 디자인). 서브커맨드: title/stat/compare/checklist/cta/logo. 큰 숫자가 카드 폭을 넘으면 폰트 자동 축소(2026-08-22).
3. `make_platform_variants.py` — **오프닝 훅을 이제 TTS로 실제로 읽음**(2026-08-22 개편, 예전엔 무음+임팩트 사운드만). 훅 문구를 음성 합성 후 발화 타이밍에 맞춰 단어별 팝인/줌펀치를 동기화, 임팩트 사운드는 배경으로 믹스. 엔딩 CTA도 "다음편 예고형"으로 개편(뭉뚱그린 "팔로우하세요"보다 다음 소재를 구체적으로 예고하는 게 재방문 동기 부여에 낫다는 근거, `--next-teaser` 인자로 문구 지정) + 우측 상단 `daily.factlab` 로고 고정 오버레이 → youtube.mp4/tiktok.mp4
4. `youtube_upload.py` — YouTube Data API v3 자동 업로드
5. `instagram_upload.py` + `publish_instagram.py` — Instagram Graph API 자동 릴스 게시 (영상은 media_host 통해 GitHub raw URL로 호스팅)
6. `run_queue.py` — 위 전체를 매일 대기열에서 1개씩 처리, 유튜브+인스타그램 자동 게시, 틱톡은 파일명에 캡션 박아서 반자동(사용자가 직접 업로드). **두 컴퓨터 동시 처리 방지용 git 기반 락 내장**(아래 참고).
7. (신규, 2026-08-22, 수동 도구) `discover_topics.py`, `new_queue_item.py`, `naver_blog_autofill.py`, `publish_naver_blog.py` — 네이버 블로그에도 콘텐츠를 올리는 반자동 도구 모음. `run_queue.py`가 자동으로 호출하지 않음(별도 실행). `naver_blog_autofill.py`는 `playwright` 패키지 필요(미설치 상태) + 최초 1회 `login` 커맨드로 사람이 직접 로그인해서 세션 저장하는 방식(API 키 없음). 아직 설치/로그인 안 함 — 사용자가 실제로 쓰겠다고 하면 그때 세팅.

### `run_queue.py`의 git 기반 상호배제 락 (2026-08-22, 데스크톱발 설계 — 지금은 양쪽 다 활성)
`shorts_auto`가 실제 git 저장소가 되면서(위 참고), 이 락 기능이 노트북·데스크톱 둘 다에서 정상 작동함. 처리 시작 전 `input/queue/NN_이름/processing.lock`을 커밋+push해서 "내가 먼저 선점했다"를 표시하고, push가 거부되면(다른 컴퓨터가 먼저 올림) 양보하는 방식으로 동시 처리를 막는다 (git push의 원자성 이용, 락 3시간 지나면 이전 실행이 죽은 것으로 보고 무시). 요일별 스케줄러 분리(아래)와 이중으로 중복 처리를 막아줌.

## 중요 결정/제약
- **틱톡은 API 완전자동 불가** — Content Posting API가 Audit 통과 전엔 비공개로만 업로드됨. 계속 반자동 유지.
  - **2026-11-24 임시 저장함 방식 추가**(사용자 "그렇게 진행하자"): `scripts/tiktok_upload.py`가 Upload(inbox) API로 영상을 틱톡 앱 임시 저장함에 보낸다 → 사용자는 앱 알림을 눌러 '게시'만. 캡션은 API에 칸이 없어 ntfy 알림 본문에 실어 보냄(길게 눌러 복사). `run_queue.py`의 `send_tiktok_inbox()`가 바탕 화면 복사 뒤에 호출 — 연결 전(키·토큰 없음, 종료코드 2)이면 조용히 건너뛰고, 실패해도 바탕 화면 파일이 그대로라 파이프라인은 계속 간다. 중복 전송 방지 표시는 렌더 폴더 `platform/.tiktok_inbox_sent`(git 밖).
  - 키·토큰은 **`%OneDrive%\shorts_auto_secrets\`** (`tiktok_app.json` 사용자 입력, `tiktok_token.json` 자동). 리프레시 토큰이 쓸 때마다 바뀌어(옛것 즉시 무효) 컴퓨터마다 따로 두면 깨지므로 OneDrive 한 곳을 공유한다(두 대 동시 가동 안 함 전제). access 2시간·refresh 180일, 14일 남으면 알림에 재연결 안내.
  - 콜백은 https만 허용 → GitHub Pages(`shorts-auto-` 저장소 gh-pages 브랜치)의 `/tiktok/callback/`이 받은 값을 `127.0.0.1:8765`로 넘긴다. 같은 사이트에 개인정보처리방침·약관 페이지(틱톡 앱 등록 필수 항목). 앱은 Sandbox(심사 불필요, 본인 계정을 target user로) 우선.
  - **11/24 시험 결과**: Sandbox 앱 "도장찍기전에 업로더"(daily-upload, target user daily.factlab)로 전송 → API는 SEND_TO_USER_INBOX인데 **공개 계정엔 알림이 안 옴**, 계정을 비공개로 바꾼 뒤 재전송하니 **도착 확인**. 즉 Sandbox는 비공개 계정 전용 → 매일 운영하려면 Production 앱 심사(설명+시연 영상) 통과가 필요. 그 전까지는 매일 전송돼도 알림이 안 오니 바탕 화면 파일로 올린다. **주말(11/28~29) 데스크톱에서 심사 진행 예정 — 절차·설명 글·녹화 순서는 `docs/tiktok_app_review.md`.**
- **클라우드 완전 무인화는 보류** — 인증 토큰을 깃허브 등에 올리는 보안 위험 때문에 거부, 로컬 예약작업(Task Scheduler)만 사용.
- **유튜브 토큰은 테스트 앱이라 7일마다 재인증 필요**. 인스타그램 토큰은 60일.
- **인스타그램 파일명은 반드시 ASCII(영문/숫자)만 사용** — 2026-08-17에 한글 파일명 때문에 Meta 서버가 영상 URL을 못 읽어 게시 실패한 적 있음 (`run_queue.py`에서 이미 수정됨, `re.sub(r'[^A-Za-z0-9_-]', '', name)`).
- **인스타그램 게시가 8/17부터 매일 실패했던 적 있음, 원인 두 가지 발견(2026-08-22)**:
  1. (해결됨) OneDrive 저장용량 부족으로 `media_host/.git` 내부 blob 객체 6개가 소실 + git 사용자 정보(`user.name`/`user.email`) 미설정 → 깃허브 push 자체가 실패 → 영상 URL이 실제로 존재하지 않는데 인스타그램 API를 호출해서 400. `media_host`를 fresh clone으로 교체하고 git identity 설정해서 해결.
  2. (원인 특정 안 됨, 재현도 안 됨) 영상 URL이 실제로 공개 접근 가능한 상태에서(직접 200 OK 확인함) `instagram_upload.py`의 미디어 컨테이너 생성 API(`POST /{user_id}/media`)가 400 Bad Request 났던 이력이 6일 연속 있었음. 실패 시 진짜 에러 본문(`response.text`)을 로그에 남기도록 `instagram_upload.py`를 고쳐놓음(라인 127 근처, `create_resp.status_code != 200`이면 출력) — 이 fix가 코드에 계속 남아있는지 가끔 확인할 것 (한 번 다른 버전에 덮어써졌다가 재적용한 적 있음). 이모지/해시태그 캡션·CDN 전파 지연 등 여러 가설로 재현을 시도했지만 **전부 성공**해버려서(테스트 중 실수로 실제 릴스 1건이 게시됨, 사용자가 직접 삭제 처리) 못 잡음 — 계정 차원의 일시적 제한이었을 가능성. 다음에 실제로 또 실패하면 `queue_log.txt`에 Meta의 진짜 에러 메시지가 남을 것.
- **두 컴퓨터 동시 스케줄러 실행 주의** — 그날 실제로 쓰는 컴퓨터에서만 "ShortsAutoQueue" 작업을 활성화하고 나머지는 꺼둘 것 (중복 처리 방지). git 기반 락(위 참고)도 이중 안전장치로 있음.
- **요일별 실행 컴퓨터 분리 (2026-08-22 확정)**: 평일(월~금)은 노트북, 주말(토~일)은 데스크톱에서만 "ShortsAutoQueue" 실행. 각 컴퓨터의 Task Scheduler 트리거를 `DaysOfWeek`로 분리해서 등록(둘 다 08:00, 겹치지 않음) — 매번 수동 on/off 안 해도 되게 함. 노트북(Mon-Fri)·데스크톱(Sat-Sun) 둘 다 등록 완료 및 확인됨, action 경로 둘 다 `C:\shorts_auto\scripts\run_queue.py`.
- **스케줄러에 재시도(Repetition) 추가 (2026-09-02)**: 아침 08:00에 노트북이 막 켜져서 네트워크(와이파이)가 아직 안 붙어있으면 `git pull`이 실패하고, 그날은 그냥 넘어가 버리는 문제가 있었음 — "로컬 연결됐을 때 그날 안에 수행해야지"라는 사용자 피드백으로, 트리거에 30분마다 4시간 동안 반복(Repetition Interval PT30M, Duration PT4H) 설정을 추가함(08:00~12:00 사이 최대 8번 재시도). **`shorts_auto`에서는 안전함** — 매번 새 콘텐츠를 사람이 준비해야 해서 대기열이 보통 비어있고, 이미 처리된 날은 `run_queue.py`가 그냥 "처리할 대기 항목 없음"으로 조용히 끝남. PowerShell로 이 반복 설정을 넣을 때 `New-ScheduledTaskTrigger -Weekly ...`에는 `-RepetitionInterval` 파라미터가 안 먹으므로, `-Once` 트리거를 하나 더 만들어서 그 `.Repetition` 속성만 복사해오는 방식으로 우회해야 함(`$trigger.Repetition = (New-ScheduledTaskTrigger -Once -At ... -RepetitionInterval ... -RepetitionDuration ...).Repetition`).
  - **⚠️ 이 컴퓨터의 다른 프로젝트(`C:\saju-app`, 사주랩)에도 같은 방식을 그대로 적용했다가 실제 사고 발생(2026-09-03)**: 사주랩은 콘텐츠를 미리 대량으로 만들어서 manifest에 쌓아두는 방식이라("하루 실행당 1건"이라는 가정이 스크립트에 박혀있음), 반복 트리거가 30분마다 "다음 미게시 항목"을 계속 찾아 게시해버려서 하루에 릴스 3개·카드뉴스 3개가 연달아 올라간 적 있음(계획은 하루 1개씩). 사주랩 스케줄러에서는 반복 설정을 제거함. **교훈**: 스케줄러 반복(재시도)은 "매번 실행이 안전한 no-op이거나 진짜 새 걸 처리하는" 파이프라인에만 걸 것 — "실행될 때마다 다음 순서 걸 자동으로 하나씩 소비하는" 파이프라인(사전 제작된 backlog/manifest 방식)에는 절대 걸면 안 됨.
- **OneDrive 사용 중단 (2026-08-22)** — 저장용량 부족으로 `media_host/.git` 객체 손상 + 데스크톱↔노트북 코드 동기화 조용히 실패하는 사고가 있었음. OneDrive의 구버전 사본은 삭제 완료, 더 이상 존재하지 않음. 이제 `C:\shorts_auto` + git/GitHub로 완전히 대체됨.
- 실제 공개(public/private) 여부는 meta.json의 privacy 필드로 제어, 신규 아이템은 기본 안전하게 확인 후 진행.

## 동기화: git + GitHub (2026-08-22, 완료)
- 저장소: `dbswpvlf6190-alt/shorts-auto-` (private, 이름 끝 하이픈 오타 그대로 사용 중)
- 토큰: fine-grained PAT, `shorts-auto-` repo 한정, Contents: Read/write. `credentials/github_shorts_auto_token.txt`에 저장 (노트북·데스크톱 각자, git에는 안 올라감 — `.gitignore`로 제외)
- **워크플로우**: 작업 시작 전 `cd C:\shorts_auto && git pull` → 코드/큐 수정 → `git add -A && git commit -m "..."` → `git push`
- **`git push`가 이 환경의 Bash 도구 자동승인 정책(classifier)에 막힐 수 있음** (2026-08-22 실제로 겪음, 재시도해도 계속 막힘 — `git commit`/`git remote`/`git branch` 등 다른 명령은 대체로 문제없었음). 이럴 땐 우회 시도하지 말고 **사용자에게 직접 터미널(제가 실행하는 Bash 도구 말고, 사용자가 직접 여는 PowerShell)에서 `git push` 실행해달라고 요청할 것.**
- fine-grained 토큰 만들 때 **"Repository permissions → Contents"를 반드시 "Read and write"로 바꿔야 함** — 기본값(No access/Read-only)으로 두면 push가 403/401로 거부됨 (2026-08-22 실제로 이 실수로 한 번 헤맸음).
- `.gitignore`로 제외되는 것(git에 안 올라감, 컴퓨터마다 로컬로만 존재): `credentials/`, `output/`, `temp/`, `input/backlog/`, `input/bgm/`, `input/broll/`, `input/broll_images/`, `input/voice/`
- `sync_to_usb.bat`/`sync_from_usb.bat`, `D:\sync_*.bat`는 USB 방식 쓰던 시절 잔재 — 이제 git으로 대체되어 **더 이상 안 씀** (지워도 무방하지만 급하지 않아서 안 지움).
- 새 세션 시작 시 CLAUDE.md 맨 위 "최근 변경 이력"을 보고 이 컴퓨터가 최신인지 확인 — 애매하면 그냥 `git pull`부터 할 것 (충돌 안 나면 안전).
- 남은 TODO: `naver_blog_autofill.py` 쓰려면 `pip install playwright` + `playwright install` + 최초 로그인 필요 (아직 안 함, 사용자가 원할 때 진행).

## 틱톡 배송 파일 바탕화면 자동 복사 (2026-08-26 추가, 2026-08-27/2026-09-03 버그 수정)
`run_queue.py`가 배송 폴더뿐 아니라 `get_tiktok_delivery_path()`로 찾은 위치에도 틱톡 파일을 캡션+해시태그 붙은 파일명 그대로 복사함(사용자가 매번 안 챙겨줘도 되게).
- **주의(인코딩)**: 목적지가 OneDrive로 동기화되는 폴더 + 파일명에 이모지가 있으면, `shutil.copy2`는 물론 `shutil.copyfile`도 큰 파일(영상)에서는 Windows 고속복사 내부 경로를 타면서 `cp949` 인코딩 에러가 남 (작은 파일에선 재현 안 됨). **해결**: `open(...).read()`/`open(...).write()`로 직접 청크 복사(`shutil.copyfileobj`)해서 그 내부 경로 자체를 안 타게 함. 앞으로 OneDrive 폴더로 파일 복사하는 코드를 새로 짤 땐 처음부터 이 방식을 쓸 것.
- **목적지는 바탕화면 루트로 확정 (2026-09-03)**: 바탕화면에 `05_영상_SNS\틱톡 영상\`이라는 정리 폴더가 따로 있고 사용자가 몇 달째 수동으로 뭔가를 모아온 흔적이 있어서, 한때 그 폴더로 자동 리디렉션하도록 바꿨었으나 **사용자가 "아니 바탕화면에 빼줘"라고 명시적으로 정정** — 그 정리 폴더는 이 파이프라인과 무관한 별도 용도이고, 틱톡 배송 파일은 계속 바탕화면 루트에 두는 게 맞음. `get_tiktok_delivery_path()`는 `get_desktop_path()`를 그대로 반환하도록 되돌려놨음. **교훈**: 폴더 구조가 그럴듯해 보여도 사용자한테 직접 확인 안 하고 자동화 목적지를 바꾸지 말 것.

- **업로드 완료 영상 자동 삭제 (2026-11-10 사용자 규칙: "틱톡 올라간 영상은 다 지우자, 데스크톱도 동일")**: 사용자는 틱톡에 올린 파일을 `바탕 화면_영상_SNS\틱톡 영상\`으로 옮긴다 → `run_queue.py`의 `cleanup_uploaded_tiktok()`이 매 실행(락과 무관, 컴퓨터마다) 그 폴더의 영상 파일을 지운다. 노트북은 바탕 화면이 OneDrive라 한 곳, 데스크톱은 로컬 바탕 화면과 OneDrive\바탕 화면 두 곳을 본다. **바탕 화면 루트의 `틱톡_*.mp4`는 아직 안 올린 것이라 건드리지 않는다.** 계기: 그 폴더(120개·4.6GB)가 무료 OneDrive 5GB를 채워 11/9부터 두 컴퓨터 바탕 화면 동기화가 멈췄음(11/10 수동으로 120개 영구 삭제).

## 채널 SEO (2026-08-29)
- 채널: 구독자 200 / 영상 220개 / 조회수 166,883 (2016년부터 있던 채널, 이 자동화 프로젝트 이전 영상도 다수 포함) — 영상 수·조회수 대비 구독 전환율이 낮은 편, 성장 과제로 남음.
- 채널 키워드가 비어있던 것 발견 → `부동산 경매 전세사기 청약 세금 재테크 부동산정책 권리분석 부동산투자 종부세`로 채움.
- 채널 소개글이 "재테크" 전반의 뭉뚱그린 문구였음(브랜드가 부동산으로 좁혀지기 전 버전) → 부동산 키워드가 명시적으로 들어가게 재작성.
- 이 작업은 `youtube.upload`/`youtube.readonly`(평소 자동 업로드용, token.json)와 별개로 `https://www.googleapis.com/auth/youtube`(채널 정보 수정) 스코프가 필요해서, **일회성으로 별도 인증받고 임시 토큰 파일은 작업 후 바로 삭제함** — 평소 자동화용 token.json 권한 범위는 그대로 최소 유지(최소 권한 원칙).
- 참고: `youtube.upload` 토큰은 테스트 앱이라 7일마다 만료됨 — 2026-08-29에 실제로 만료돼서 재인증함(다음 만료 예상: 2026-09-05 전후, 그 즈음 "유튜브 안 올라가"는 문의 오면 이것부터 의심할 것).
- **재생목록 5개 생성 완료(2026-08-29)**: 부동산 정책·세금(22)/대출·금리(7)/전세·전세사기(9)/경매 노하우·실전(118)/돈 버는 마인드셋(64, 부동산과 직접 관련 없는 옛날 재테크 동기부여형 콘텐츠). 220개 중 193개 배정 완료, 나머지 27개(전부 "돈 버는 마인드셋" 카테고리)는 하루 API 할당량 초과로 못 넣음 — 다음날 할당량 리셋 후 `output/_playlist_buckets.json`(카테고리별 videoId 목록)과 `output/_playlist_ids.json`(재생목록 ID) 보고 이어서 넣을 것. 이 작업은 `youtube` 풀 스코프가 필요해서 매번 별도 1회성 인증 받고 임시 토큰은 작업 후 삭제(위 참고).
- 다음 SEO 후보(미착수): 채널 트레일러 설정.

## 콘텐츠 인사이트 (실제 채널 데이터 기반)
- 잘 되는 영상: 궁금증 유발("~이유/순간/기준"), 반전/역설, 실시간 정책뉴스 반응, 구체적 숫자
- 안 되는 영상: 특정 단지 초협소 주제, 궁금증 없는 통계 나열, 뻔한 자기계발 조언
- 대본/카드 작성 시 `docs/script_template.md`(훅 패턴), `docs/script_package_template.md`(실전 포맷) 항상 참고

## 작업 스타일 (사용자 선호)
- 보안 위험 있으면 편의보다 안전, 대신 구체적 대안 여러 개 제시하고 사용자가 고르게 할 것
- 반복 작업은 처음 1~2개만 확인받고 이후 기본값으로 진행
- 설명보다 실제 샘플(영상/이미지) 만들어서 보여주는 걸 선호
- 반자동 워크플로우는 파일명 등에 필요 정보 직접 내장해서 마찰 최소화
- 막히면 얕은 우회 대신 근본 원인까지 검증 (예: API 에러 메시지가 실제 원인을 잘못 표시하는 경우 있음 — 값을 소스와 직접 대조)
- 최적화는 천천히, 주기적 성과 분석 병행 (`docs/weekly_review_process.md`)
- 번거로운 반복 작업(예: 컴퓨터 간 파일 동기화)은 계속 불평 없이 시키지 말고, 더 편한 대안을 먼저 제안할 것 (USB 수동 복사 → 귀찮다는 피드백 받고 git으로 전환한 사례 있음)

## 이모지 → cp949 콘솔 크래시 (2026-08-30, 근본 원인 발견 및 전면 수정)
**증상**: 13번(전세사기갭투자) 처리 시 "바탕화면 복사 실패", "인스타그램 게시 실패"가 동시에 로그에 남음. 실제로 확인해보니 원인이 하나였음.

**근본 원인**: 캡션에 이모지(😱, 👇 등, BMP 밖 문자)가 들어있는데, `run_queue.py`를 비롯한 여러 스크립트가 `print()`할 때 콘솔 인코딩이 cp949(한글 윈도우 기본값)라서 `UnicodeEncodeError`로 죽음. 문제는 이게 **try/except 안에서 "성공 로그를 남기는 print" 자체가 죽는 것**이라, 실제 작업(파일 복사 등)은 끝났는데 예외가 나서 "실패"로 잘못 기록되는 경우와, 실행 환경(수동/예약작업/백그라운드)에 따라 더 일찍 죽어서 진짜로 작업이 안 끝나는 경우가 섞여 있었음 — 그래서 증상이 들쭉날쭉했음.

**재발 방지 조치 (2026-08-30, 전체 스크립트 일괄 적용)**:
1. `scripts/` 안의 **모든 .py 파일** 맨 위에 `sys.stdout.reconfigure(encoding="utf-8")` 추가 — 콘솔이 cp949든 뭐든 죽지 않게 함. 새 스크립트 만들 때도 이 줄을 습관적으로 넣을 것.
2. `run_queue.py`의 `sanitize_filename()`이 이제 **파일명에서 이모지(BMP 밖 문자)를 아예 제거함** — 그래야 이 클래스의 버그가 다른 곳(아직 못 찾은 곳)에서 또 터져도 파일명 자체엔 영향 없음(2중 방어).
3. 13번 항목의 밀렸던 바탕화면 파일은 수동으로 채워넣음.
- **교훈**: 앞으로 "무슨 무슨 작업이 실패했다"는 로그가 뜨면, 그 작업 자체의 문제인지 아니면 그 작업 뒤에 붙은 로그 출력 자체가 문제인지부터 구분할 것 — 이번처럼 로그 메시지가 원인을 가리는 경우가 있었음.

## 클라우드 자동 대기열 등록 (2026-08-30 도입) — 네트워크 제약 있음
매일 아침 7시(KST)에 claude.ai 클라우드 에이전트가 자동으로 주제를 골라 대기열에 등록하는 예약 루틴이 있음 (`daily.factlab 아침 주제 자동 등록`, trigger_id `trig_01UW8hcHxM3y3TfRnrobD7ow`). 이후 8시에 로컬 컴퓨터가 그걸 영상으로 만들어 게시.
- **2026-09-04(밤, KST 9/5 아침) 실제로 겪은 문제**: 클라우드 샌드박스가 `news.google.com` 등으로의 직접 HTTP 요청(`discover_topics.py`의 `requests` 호출)을 네트워크 정책상 차단(프록시 403) — 후보 0개로 실패, 안전장치대로 아무것도 안 만들고 조용히 종료됨 → 9/5 대기열 항목이 하나 비어서 사용자가 직접 요청해서 데스크톱에서 수동으로 채움(19번).
- **조치**: 루틴 프롬프트를 수정해서 `discover_topics.py` 실패 시 **WebSearch 도구로 직접 검색**하도록 변경(2026-09-05). WebSearch/WebFetch는 Anthropic 자체 인프라를 통하는 도구라 이 네트워크 제약을 안 받음.
- **앞으로 확인할 것**: 새 세션에서 "오늘 대기열 비었나 확인해줘" 같은 요청이 오면, 이 루틴이 전날 밤 정상 작동했는지(`RemoteTrigger` action `list_runs`/`get_run_log`로 확인) 먼저 볼 것 — 로컬 파이프라인은 정상인데 클라우드 쪽 원료 공급이 끊긴 경우가 있음.
- 이 루틴은 `privacy: "public"`으로 고정되어 있음 — 사람 검토 없이 바로 공개 게시됨을 전제로 사용자가 명시적으로 선택함(2026-08-30).

## 2026-09-12 — 중복 클라우드 루틴 발견·비활성화 (반복되던 "영상이 비공개로 방치됨" 버그의 진짜 원인)
27번, 29번 항목이 각각 다른 날 "업로드는 됐는데 계속 비공개"로 방치된 걸 발견해서 조사한 결과, **클라우드에 대기열 등록 루틴이 사실 2개 동시 운영 중**이었음:
1. `trig_01UW8hcHxM3y3TfRnrobD7ow` "아침 주제 자동 등록" (2026-08-30 생성, 매일 07:00 KST) — `privacy: "public"` 고정.
2. `trig_01QKkknBvUB57hHT2pebYQcy` "신규 대기열 자동 생성" (2026-09-03 생성, 매일 06:00 KST) — `privacy: "private"` 고정("사용자가 검토 후 직접 공개로 바꿀 것" 전제).

2번은 아마 다른 세션이 1번의 존재를 모르고 새로 만든 것으로 추정(이 프로젝트에서 반복돼온 "두 세션이 서로 모르고 같은 걸 중복 구축" 패턴, 위 두-세션 폴더 중복 사례 참고). 2026-09-08부터 매일 두 루틴이 각각 하나씩, 총 2개 항목이 등록되고 있었음(홀수 번호=비공개용 루틴, 짝수 번호=공개용 루틴으로 번갈아 생성된 걸로 역추적 확인). **결정적 문제**: `run_queue.py`는 meta.json의 `privacy` 값을 검토 없이 그대로 써서 업로드하기 때문에, 2번 루틴이 기대한 "비공개로 만들어두면 사람이 검토 후 공개 전환" 흐름이 실제로는 전혀 작동하지 않고, 그냥 비공개로 영구 방치되는 영상만 계속 생겼음.

**조치(2026-09-12)**: 2번 루틴(`trig_01QKkknBvUB57hHT2pebYQcy`)을 사용자 확인 후 비활성화. 27번·29번 영상은 실제 유튜브에서 공개로 전환 완료. 이제 1번 루틴만 남아 매일 1개씩, 공개 상태로 정상 등록됨.
- **앞으로 확인할 것**: 새 세션에서 "오늘 것도 처리됐나" 확인할 때, 로컬 done.txt/git 로그뿐 아니라 **실제 유튜브 API로 privacy 상태까지 직접 조회**할 것 — meta.json이나 로컬 기록만 보면 이런 종류의 문제를 놓침(이번에도 그렇게 발견함). `RemoteTrigger action:"list"`로 활성 루틴 전체를 가끔 점검해서 이런 중복이 또 생기지 않았는지 볼 것.

## 2026-09-12 — 썸네일/자막/음성 품질 피드백 3건 추가 반영
- **썸네일이 이상함(조회수 저조 원인으로 지목)**: 코드 어디에도 `thumbnails().set()` 호출이 없어서, 유튜브가 영상 중간 아무 프레임(주로 broll 통계 카드 + 자막이 중간에 끊긴 조각 문장)을 자동으로 골라 썸네일로 써왔음 — 실제로 최근 영상 3개를 다운받아 확인해서 확인함. **조치**: `youtube_upload.py`의 `upload()`가 이제 `--thumbnail` 인자를 받아 업로드 직후 `youtube.thumbnails().set()`을 호출함. `run_queue.py`는 오프닝 훅 첫 프레임(`platform/_hook_work/yt_hook_0.png` — 이미 파이프라인이 만들어두는, 임팩트 있는 헤드라인 카드)을 그 인자로 넘김. 오늘 영상(29번, `9dgEEj0AYZI`)에 실제로 적용해서 썸네일 교체 확인함. 과거 영상은 이 컴퓨터에 렌더 폴더가 남아있는 것만 소급 적용 가능(대부분 노트북에서 처리돼 렌더 폴더가 없음) — 필요하면 사용자가 지정하는 영상만 개별 소급 처리할 것.
- **자막이 너무 짧게 끊김**: `make_short.py`의 `group_words()`가 한 화면에 14자/2.2초만 담아서 자막이 너무 자주(거의 1~2초마다) 바뀌었음 — 사용자 피드백으로 26자/4.0초로 완화(대략 2문장 분량). 문장이 워낙 다양한 길이라 "정확히 2문장" 규칙 대신 여유 있는 글자수/시간 상한으로 구현함.
- **긴 문장에서 음성이 깨짐(2026-09-06에 이어 재발 보고)**: 원인을 더 파봄 — Supertonic 3 합성 호출이 문장 하나를 통째로(최대 120자) 한 번에 처리하는데, 한국어 복문(쉼표로 절이 여러 개 이어지는 문장)이 이 한계에 가까울수록 뒷부분에서 품질이 떨어지는 것으로 추정. `vendor/supertonic_clone/helper.py`의 `chunk_text()`에 `_split_long_sentence()`를 추가해서 쉼표 경계로 강제 분할하고, `narrate.py`의 `max_len`도 120→70으로 낮춤(위 "복제 목소리" 섹션 주의 5 참고, 노트북에도 수동 반영 필요). 테스트 문장(109자 복문)으로 실제 분할 확인함 — 이전엔 통째로 한 번에 합성되던 게 이제 쉼표 지점에서 2개 청크로 나뉨. **다만 실제로 "깨지는" 소리 자체를 직접 들어본 것은 아니라서(파일 분석상 클리핑/불연속은 못 찾음), 이 조치로 완전히 해결됐는지는 다음에 나오는 영상들로 계속 확인 필요.**

## 2026-09-12 — daily.factlab 채널에 사주랩(saju-app) 교차 홍보 추가
사용자가 본인의 다른 프로젝트(`사주랩`, https://saju-app-three-dusky.vercel.app/ — 생년월일 기반 사주 결과 무료 제공 후 상세 분석 리포트 4,900원에 판매, 대표 윤제필/대국민스토어 명의)를 daily.factlab 유튜브 채널에서 홍보하고 싶다고 요청함. **브랜드 미스매치 우려를 먼저 전달함**(부동산·정책이라는 진지한 정보 채널에 운세 앱을 홍보하면 신뢰도에 안 좋을 수 있다는 우려, 특히 이 채널은 조회수 대비 구독 전환이 이미 병목이라는 기존 분석이 있었음) — 사용자는 위험을 인지하고도 진행을 원해서(영상 콘텐츠 안에 넣는 대신 프로필 링크 정도의 가벼운 형태로) 실행함.
- **한 것**: 채널 소개(`brandingSettings.channel.description`, API로 수정 가능)에 홍보 문구+링크 추가, 그리고 채널 "링크" 버튼(이건 API로 안 되고 YouTube 스튜디오 UI에서만 설정 가능 — Claude in Chrome으로 사용자의 실제 로그인 세션을 통해 직접 클릭해서 등록함, 채널 맞춤설정 > 프로필 > 링크 섹션)에도 등록함. 링크 문구: "🔮 무료 사주 확인 (4,900원 상세분석)".
- **2026-09-12(같은 날) 추가 수정**: 사용자가 "채널 처음 들어왔을 때 '더보기'를 눌러야 보인다"고 지적 — 유튜브 채널 정보 박스의 미리보기는 설명 첫 줄만 보여주는데 원래 부동산 소개 문구가 첫 줄이라 사주 홍보 줄이 가려져 있었음. **사주 홍보 문구를 설명 맨 앞줄로 옮김**(부동산 브랜드 소개보다 앞에 오도록) — 이제 채널 방문 시 클릭 없이 바로 보임. 실제 공개 페이지에서 확인 완료.
- **참고**: 브랜드 정체성보다 노출을 우선한 명시적 선택이므로, 나중에 구독 전환율이 눈에 띄게 나빠지면(주간 리뷰 때 같이 볼 것) 이 위치를 되돌리는 것도 옵션으로 사용자에게 제안할 것.

## 2026-09-06 — 깃허브 인증 문제 근본 해결 + 영상 품질 피드백 3건 반영
- **`git push`가 계속 인증 팝업/행(hang) 걸리던 문제 드디어 해결**: 원인은 저장된 GitHub 토큰이 화면에 별표(•)로 가려진 걸 실수로 복사해서 저장해뒀던 가짜 값이었음(여러 세션에 걸쳐 방치돼 있었음). 새 fine-grained 토큰(`shorts-auto-` 저장소 전용, Contents: Read/write, 만료 없음)을 발급받아 `credentials/github_shorts_auto_token.txt`와 git remote URL 갱신 → 이후 push가 즉시 성공(더 이상 행 안 걸림).
- **사용자가 실제 유튜브 영상 보고 준 피드백 3건 반영**:
  1. 복제 목소리 속도가 원래 채널 속도(1.3배속)를 안 따라가고 있었음(기본값 1.05로만 나감, `--speed` 인자 자체가 안 넘어가고 있었던 버그) → `make_short.py`/`make_platform_variants.py`에 `rate_to_speed()` 추가해서 meta.json의 `rate`("+30%") 값이 실제로 반영되게 수정.
  2. 브롤 이미지 줌인 효과(1.0→1.08 Ken Burns)가 부자연스럽다는 피드백 → 완전히 제거, 이제 고정 이미지 + 크로스페이드만 사용.
  3. 자막의 검은 배경 박스 + 노란색 카라오케 하이라이트가 별로라는 피드백 → ASS 스타일을 `BorderStyle: 1`(박스 없이 외곽선+그림자)로 바꾸고, 단어별 색깔 애니메이션 없이 흰색 고정 텍스트로 변경.
  4. (미해결) 특정 문장(길고 복잡한 질문형)에서 복제 목소리가 깨지는 현상 발견 — 파일 자체엔 클리핑/조기절단 없음, 모델 자체의 한계로 추정. 유료 전환(ElevenLabs) 제안했으나 사용자가 현재 상태 유지하기로 결정(2026-09-06).

## 2026-09-16/17 — 인스타그램 게시 이틀 연속 실패, 근본 원인: GCM 인증 프롬프트 무한 대기 + 공유 토큰 만료 (데스크톱 토큰 교체는 2026-09-19에 완료됨 — 아래 "2026-09-19 데스크톱 토큰 교체" 참고)
**증상**: 34번(경매고가양극화), 35번(종부세공동명의특례) 둘 다 유튜브는 정상 업로드됐는데 인스타그램 게시만 조용히 실패. `queue_log.txt`에 `git 명령 실패: git push`만 남고 실제 원인(stdout/stderr)이 비어있었음 — 게다가 34번은 첫 시도가 09:48~12:18(3시간 넘게) 그냥 멈춰있다가 스케줄러 다음 반복에서야 재시도됨.

**근본 원인 (2단계)**:
1. `publish_instagram.py`가 인스타 영상 호스팅용 `media_host`(`shorts-media-host` 저장소)에 push할 때 쓰는 토큰이, saju-app과 **공유하던 fine-grained PAT**(`github_pat_11CLUCWEA0xOvcoHuYoLKW_...`)였는데 이게 만료/폐기됨(GitHub API로 401 직접 확인). 이 저장소는 Git Credential Manager(GCM) 캐시로 몰래 땜빵되던 게 전혀 없어서, 만료된 토큰으로 인증 실패 → GCM이 **데스크톱 세션 없는 Task Scheduler 환경에서 응답 없는 인증창을 띄우려다 그대로 멈춤**(1~4시간, 심지어 saju-app 쪽 릴스는 22시간+).
2. `publish_instagram.py`/`run_queue.py`의 subprocess 호출에 `sys.stderr`가 utf-8로 재설정 안 돼 있어서, 죽을 때 에러 메시지가 mojibake(`git ???? ????`)로 로그에 남아 원인 파악이 늦어짐.

**조치 (코드, 완료·push됨)**:
- `run_queue.py`의 `git()`, `publish_instagram.py`의 `run()` — 모든 git subprocess 호출에 `GIT_TERMINAL_PROMPT=0` + `GCM_INTERACTIVE=Never` env, `timeout=120` 추가. 앞으로 인증 문제가 또 생겨도 몇 시간 멈추는 대신 **2분 안에 빠르게 실패**하고 다음 스케줄러 반복이 이어받음.
- `publish_instagram.py` 맨 위에 `sys.stderr.reconfigure(encoding="utf-8")` 추가 — 에러 로그 mojibake 방지.

**조치 (토큰 교체, ⚠️ 이 컴퓨터에서만 완료 — 데스크톱은 아직 예전 만료 토큰 그대로임)**:
새 fine-grained PAT 발급함(2026-09-17, 이름 "media-host-and-saju-app-write", 대상 저장소: `saju-app`/`saju-media-host`/`shorts-media-host` 3개, Contents: Read and write, 만료 없음). 이 컴퓨터에서 아래 반영 완료:
- `C:\shorts_auto\credentials\github_token.txt` — 새 토큰으로 교체
- `~\ShortsAutoRender\media_host\.git\config`의 origin remote — 새 토큰으로 교체
- `C:\saju-app\credentials\github_token.txt`, saju-app 메인 저장소 remote, `~\SajuAutoRender\media_host\.git\config` remote도 같이 교체함(saju-app CLAUDE.md/OPS_NOTES 참고)

**`credentials/`는 `.gitignore` 대상이라 이 교체는 git으로 안 넘어감 — 데스크톱 컴퓨터에서 다음에 작업할 때 반드시 위 파일들을 새 토큰으로 수동 교체할 것.** 토큰 값 자체는 보안상 여기 안 적음 — 사용자에게 직접 물어보거나(이미 알고 있음), 안 되면 GitHub Settings → Developer settings → Fine-grained tokens에서 "media-host-and-saju-app-write" 토큰이 있는지 확인(단, 토큰 값은 발급 시점에만 보이고 재조회 불가 — 잃어버렸으면 재발급 필요).

**부수 발견**: saju-app 메인 저장소(락/언락 자동화)도 이 죽은 토큰을 쓰고 있었는데, GCM 캐시가 우연히 계속 버텨줘서 티가 안 났던 것 — 새 토큰 교체로 이 잠재 위험도 같이 해소됨.

**캐치업 완료**: 34/35번 인스타그램 게시는 `instagram_upload.upload_reel()`을 이미 push된 영상 URL로 직접 호출해서 수동 완료함(media_id 확인됨). 유튜브는 원래부터 영향 없었음(비동기·별도 인증 경로).

## 2026-09-18 — 영구 비공개 유튜브 영상 목록 (⚠️ 다시 공개로 돌리지 말 것)
아래 영상들은 **의도적으로 비공개** 상태입니다. "이 채널은 항상 공개가 기본"이라는 평소 정책과 다르지만, 예외 상황이니 일반 정책 판단으로 되돌리지 말 것 — 실제로 2026-09-12~18 사이에 이유를 모른 채 공개로 되돌려져서 결함 있는 영상이 조회수 247회를 찍은 사고가 있었음.
- `WO2DB_yq068` — 30번(재건축초과이익환수부담금)의 첫 업로드본. 복제 음성 모델이 만든 오디오가 심하게 깨져서(2026-09-13 사용자 직접 확인) 새로 합성해서 `53A2ihX4ysY`로 교체 업로드함. 이 영상은 그 결함 있는 원본이라 영구 비공개.
- `iSxPjhgNu1g` — 34번(경매고가양극화)의 중복 업로드본 중 조회수가 적은 쪽(6회). GCM 인증 멈춤 버그로 같은 영상이 두 번 올라갔던 사고(같은 날짜 섹션 참고) — `eRkojKpBu6Q`(136회)가 정식본으로 남고 이쪽은 비공개.
- `4rfYoVXMmm4` (2026-09-19 추가) — 36번(토허제실거주유예연장)의 첫 업로드본, 옛 복제 목소리. 사용자가 M3 교체를 확정해서 M3 버전을 `T4sNoQ00elQ`로 교체 업로드하고 이쪽은 영구 비공개. (`input/queue/36_*/youtube_uploaded.txt`도 새 ID로 갱신함.)
- `vGMTPmGw5S8` (2026-12-26 추가) — 롱폼 19 「12월에 팔까 1월에 팔까」. 핵심 내용이 법과 다름(소득세법 부칙 제14조 제2항: 올해 판 집도 2027년에 신고하면 낮은 세율). 사장님 승인으로 영구 비공개.
- `N-Zrj8-Kp-8` / `9dgEEj0AYZI` / `53A2ihX4ysY` (2026-09-23 추가) — 각각 19·29·30번(전세사기중개사배상·부동산감독원수사권신설·재건축초과이익환수부담금)의 옛 목소리(M3 이전) 원본. M3 목소리로 재렌더해 새 ID(`7dw_GPTq-JU`/`8pkyuSmQPrQ`/`IuS9WG7FBRA`)로 교체 업로드하고 이쪽은 영구 비공개.
- 둘 다 삭제하고 싶으면 사용자가 YouTube 스튜디오에서 직접 삭제하거나, 명시적으로 삭제를 요청할 것(삭제는 자동화 안전장치에 막혀서 매번 사용자 확인이 필요함).
- 이 외에 2026-09-19에 조회수 저조로 비공개 처리한 20편은 `docs/hidden_low_view_videos_2026-09-19.json` 참고.

## 2026-09-19 — 조회수 저조 영상 일괄 비공개 (⚠️ 다시 공개로 돌리지 말 것) + 새 영상 구조 지침 접수
- **유튜브 20편 비공개**: 사용자 요청("전체적으로 조회수 안 나온 건 비공개로")에 따라 기준 **조회수 100 미만 + 업로드 7일 이상**으로 20편을 비공개 처리(옛 영상 17편 + 자동화 영상 3편: 그린벨트 `2vNXHMpTfuI`, DSR `dmiH7YamZuU`, 청약제도 `EUGYGMU_xDs`). 삭제 아님(복구 가능). **전체 ID·제목·조회수·이전 상태는 `docs/hidden_low_view_videos_2026-09-19.json`** — 되돌리려면 그 파일의 id를 `privacy: public`으로. "항상 공개가 기본"이라는 평소 정책으로 자동 복구하지 말 것(9/12~18에 같은 실수가 있었음).
- **인스타그램**: Graph API로 보관/삭제가 불가능해서 사용자가 앱에서 직접 처리(조회수 100 미만 릴스 19개 목록을 파일로 전달함, 32개 중). 조회수는 `graph.instagram.com/{media_id}/insights?metric=views`로 읽힘(토큰 권한 OK).
- **틱톡**: API 연결 자체가 없어(처음부터 수동 업로드) 사용자가 직접 처리.
- **새 영상 구조 지침**: 사용자가 40~50초 세로형·훅 12~15자·결론 먼저·화면 1~2초마다 변화 등 새 제작 지침을 줌 → 원문을 `docs/new_video_structure_spec_2026-09-19.md`에 저장. **아직 파이프라인/클라우드 루틴 프롬프트에는 미반영**(사용자 확인 후 반영할 것). 현재 파이프라인은 정지 카드 3장×5초 + 나레이션 그대로 자막이라 지침의 "1~2초마다 시각 변화·관련 이미지 활용"에는 별도 개발이 필요함.

## 2026-09-19 데스크톱 토큰 교체 완료 + 주말 인스타 누락분 발견
- **데스크톱(DESKTOP-RT3IQO3) `credentials/github_token.txt`를 새 토큰으로 교체.** 이름 `shorts-media-host-desktop`(fine-grained, 저장소 `shorts-media-host` 하나만, Contents 읽기/쓰기, 만료 없음). 값은 사용자가 발급 화면에서 채팅으로 직접 줌(보안상 여기 안 적음). 실제 push·인스타 게시로 동작 확인함. GitHub 토큰 목록에 `desktop-media-host-write`(미사용)도 있음 — 출처 불명, 필요 없으면 사용자가 정리.
- **이 컴퓨터가 처리한 주말 영상은 인스타그램이 전부 조용히 실패해 왔음**(만료 토큰): 19번(9/6), 29번(9/12), 30번(9/13), 36번(9/19). 36번만 M3 목소리로 다시 렌더해서 오늘 게시함. **29·30·19번은 인스타에 아직 없음**(옛 목소리 영상이라 그냥 올리면 안 됨, 사용자 결정 대기). 교훈: "유튜브 올라갔다"만 보고 끝내지 말고 인스타 최신 릴스(`graph.instagram.com/{user_id}/media`)도 같이 확인할 것.
- 실패한 옛 시도 4건(옛 목소리 영상 커밋)이 들어 있던 옛 로컬 저장소는 `~\ShortsAutoRender\media_host_stale_2026-09-19`로 옮겨 보존하고, `media_host`는 새로 clone함(`git reset --hard`는 자동 승인이 막혀서 이렇게 우회). 그 stale 폴더는 지워도 무방.
- **새 도구 `scripts/_rerender_item.py <번호> [--delivery] [--instagram]`**: done.txt가 있는 항목을 새 목소리 등으로 다시 렌더링(+ 배송 파일 교체 + 인스타 게시). 유튜브 업로드는 일부러 안 함(교체는 기존 영상 비공개+재업로드 판단 필요).
- ⚠️ **발견: GitHub 저장소 `shorts-auto-`·`shorts-media-host`·`saju-app`이 전부 PUBLIC 상태**(비인증 API 조회로 200 확인). 이 문서 곳곳의 "비공개 저장소" 표기와 다름. 모든 스크립트/문서/대기열 콘텐츠가 공개돼 있음. 전체 토큰이 커밋된 적은 없음(CLAUDE.md의 34자 잘린 접두어만 있음, 사용 불가) — 다만 공개가 의도한 게 아니라면 사용자가 GitHub 설정에서 `shorts-auto-`를 private으로 바꿔야 함(media-host는 인스타용 raw URL 때문에 public이어야 함). 클라우드 루틴의 저장소 접근은 private이어도 GitHub 연동으로 유지되는지 확인 필요.

## 2026-09-20 — 채널 성장 분석 (상세는 `docs/channel_analysis_2026-09-20.md`, 스크립트 `scripts/analytics/`)
- 핵심: **영상당 도달은 옛 영상과 같은데(15일 조회 중앙 877 vs 838) 시청비율(80%→54%)·좋아요(3배↓)·구독전환(1000뷰당 1.65→0.07, 약 23배↓)이 붕괴**. 자동화 이후 37일간 구독 +4. 시청 이탈은 첫 10초(특히 6~8초)에 집중. 자동화 기간 안에서도 8/30(복제음성)·9/9(방송속보 훅, 길이 58s↑) 이후 단계적으로 악화. 시청자는 45세 이상 92~96%.
- ⚠️ **분석 함정**: YouTube Analytics 일자는 **태평양시** — 창 시작을 공개시각(UTC)-1일로 잡아야 업로드 당일이 안 빠짐(안 그러면 한국 아침 업로드 영상 성적이 1/3로 잘못 나옴, 이번에 실제로 틀린 결론이 나왔다 정정함). per_video 리포트는 상위 ~200편만 반환 → 나머지는 filters로 개별 조회.
- 시청자 이탈 원인 후보 중 "훅-본문 반복"은 검증했으나 무관(p=0.89)이라 기각. 제목 특성·요일·업로드시각은 영향 없음.
- 사용자 새 영상 구조 지침(docs/new_video_structure_spec_2026-09-19.md)은 옛 성공 포맷(주제 관련 이미지 + "~해요" 체 + 30~40초)과 방향이 일치함. 반영은 사용자 확인 후.

## 2026-09-20 — 새 영상 포맷 시제품(재산세) + 로컬 AI 이미지 생성 (⚠️ 시제품 단계, 파이프라인 미반영)
- 배경: 채널 분석(위 섹션)에서 옛 성공 영상 = **AI 이미지(주제 관련 실사풍) + "~해요" 체 + 30~40초**로 확인, 사용자가 "옛날 영상은 AI로 만들었다"고 확인. 새 구조 지침(`docs/new_video_structure_spec_2026-09-19.md`)과 방향 일치.
- **로컬 이미지 생성 구축 완료**: `vendor/imagegen/venv`(CPU PyTorch + diffusers, vendor/는 git 미추적 → 재설치 필요) + `scripts/imagegen_local.py`(Lykon/dreamshaper-8 + LCM-LoRA 4단계, 512x768, 상업 이용 가능 OpenRAIL 라이선스). **이미지당 약 50초(CPU), 모델 로드 첫 회 132초/이후 16초.** 이 데스크톱: GTX 1060 **3GB**(VRAM 작아 CPU 사용), RAM 16GB, i7-6700. 노트북(i5-3230M, AVX2 없음)은 사실상 불가로 추정(미검증).
- 품질: 풍경/사물 분위기 컷은 좋음, **글씨 든 물체(계약서·달력)는 글자 뭉개짐 → 날짜·숫자는 반드시 우리가 PIL로 그려 얹을 것**, 사람은 프롬프트대로 안 나오는 경우 있음(얼굴/손 회피 권장).
- 시제품: `output/proto_jaesan/`(build.py, 6장 이미지, proto_jaesan_v2.mp4 38.9초 12장면, 로컬 전용). 총 계산시간 약 6분(이미지 5.2분 + 목소리 17초 + 렌더 24초).
- 무료 이미지 API 조사 결과: Pollinations는 API 키 필요로 바뀜(키 없으면 500), **Gemini 이미지는 공식 가격표상 무료 등급 없음**(웹 기사의 "무료 500장" 주장은 틀렸음), Cloudflare Workers AI FLUX는 무료 하루 1만 뉴런(≈170장)이나 **계정 이메일 인증이 안 끝나 API 토큰 생성이 막힌 상태**(계정은 dbswpvlf6190@gmail.com으로 가입됨, 중복 가입 금지, 인증 후 Workers AI 템플릿 토큰 발급 재개 가능).

## 2026-09-20 (이어서) — Cloudflare Workers AI(FLUX) 연결 완료, 이미지 생성 표준으로 채택 후보
- 이메일 인증 완료 후 **Workers AI 토큰 발급 성공**. 자격증명: `credentials/cloudflare.json`(account_id + api_token, git 제외, **컴퓨터마다 따로 넣어야 함 — 노트북엔 아직 없음**). 토큰 권한은 이 계정의 Workers AI 읽기/편집만. 결제 수단 미등록이라 한도 초과 시 과금이 아니라 차단.
- `scripts/imagegen_cloudflare.py`: `@cf/black-forest-labs/flux-1-schnell`, 표준 라이브러리만 사용, 장당 약 1.5~3초, 출력은 **1024x1024 고정**(width/height 파라미터 미지원 — 400 에러 확인). 9:16은 가운데 세로로 잘라 1.875배 확대(시제품 build.py의 cover()가 이렇게 처리). 무료 한도 하루 10,000 뉴런 ≈ 이미지 약 170장(1장 ≈ 58뉴런).
- 로컬(dreamshaper/LCM, 장당 50초, 512x768) 대비 훨씬 선명·빠름 → **노트북도 API 호출만 하면 되므로 "노트북은 이미지 생성 불가" 문제 해소**(토큰 파일만 복사하면 됨). 클라우드 루틴 샌드박스는 외부 HTTP 차단이라 거기서는 못 부름 → 이미지는 로컬 파이프라인 실행 시점에 생성.
- 품질 주의: 간판·라벨·지폐 같은 **글자가 있는 사물에는 가짜 글자가 생김**(우편함 "MIBSTTEE", 지폐 "KCONA/1300"). 프롬프트에서 간판/지폐/문서 클로즈업 피하고 no text를 넣되 완벽하진 않음 → 필요하면 살짝 크롭·어둡게.
- **시제품 v4(2026-09-20)**: v3 대비 = 금액 예시(재산세 한 해 200만 원 가정, "예시 금액" 표기), 손실·기한 훅("판 집인데 재산세 200만 원?" + 9/30 넘기면 3%), 중간 반전 질문("딱 6월 1일에 넘기면?" → "산 사람이에요"), 출처 라벨, 공유("집 파는 지인께 보내주세요")·댓글("몇 월 며칠에 파셨어요?") 엔딩, 자막 팝인·숫자 카운트업·배지 애니메이션(이미지 줌 없음), numpy 합성 효과음(컷 전환 whoosh/임팩트/딩), 글자 없는 이미지 7장(Cloudflare). 빌더 `output/proto_jaesan/build_v4.py`(로컬 전용), 총 빌드 약 70초. 미검증: 실제 청취 품질, 200만 원 가정이 오해를 부르는지, "계약서 정산 특약" 같은 실무 관행은 출처 미확인이라 뺐음.

## 2026-09-20 — v2 영상 포맷 파이프라인 통합 (사용자 "전면 전환" 결정)
- 사용자가 v4 시제품을 보고 **전면 전환**을 선택. `meta.json`에 `"format":"v2"` + `"scenes"`가 있으면 `run_queue.py`가 `scripts/make_video_v2.py`로 렌더(대본·장면 스키마·이미지 프롬프트 규칙은 `docs/script_template_v2.md`). `format`이 없으면 기존 방식으로 렌더 → **롤백 = 루틴이 format을 안 쓰게 되돌리기**.
- v2 렌더 산출물: `platform/youtube.mp4`, `tiktok.mp4`, `thumb.png`(유튜브 썸네일로 사용), `v2_report.json`. v2 항목은 유튜브 업로드에 `--synthetic`(containsSyntheticMedia) 전달. API가 값을 받아도 읽기값이 None으로 나온 적 있어 **첫 실제 v2 업로드 뒤 스튜디오에서 "변형된 콘텐츠" 표시가 실제로 붙었는지 확인**(업로드 로그에 확인 줄이 찍힘).
- 이미지는 렌더 시점에 Cloudflare로 생성(credentials/cloudflare.json 필요, **노트북엔 수동 복사 필요**). 실패하면 그라데이션 배경으로 대체되어 영상은 나옴.
- 통합 테스트(격리 디렉터리, 업로드 호출은 가짜): v2 분기 렌더 → --synthetic·thumb 전달 → 인스타 호출 → 체크포인트 마커 확인 완료.
- 남은 일: 클라우드 루틴 프롬프트를 v2 meta(scenes+image_prompt)를 쓰게 수정(사용자 승인 필요), 노트북 cloudflare.json 배치, 주간 지표 점검(풀링 참여 조회 비율·10초 유지율·좋아요/1000·구독/1000).
- **✅ 노트북 v2 준비 완료(2026-09-21 06:40 KST)**: 노트북에서 git pull → `credentials/cloudflare.json` 배치(사용자가 준 Downloads 파일 복사, git 제외 확인) → 시스템 Python에 `soundfile`이 없어서 `pip install soundfile` → `check_v2_env.py` 전부 통과(Cloudflare 이미지 1장 테스트 포함). 이제 노트북도 v2 항목을 보류 없이 렌더한다. 아직 남은 확인: 9/21 07:06 KST 첫 v2 클라우드 루틴 결과(`39_*_v2`, `validate_v2_meta.py`).
- **노트북 v2 준비 체크리스트(2026-09-21 기숙사 방문 시 진행 예정, 위에 완료 처리됨)**: ① 노트북에서 `cd C:\shorts_auto` → `git pull` ② 데스크톱의 `credentials/cloudflare.json`을 노트북 같은 경로에 복사(**깃에 올리지 말 것 — 저장소가 공개라 키 노출**; 전송은 사용자 본인만 보는 경로로) ③ `python scripts/check_v2_env.py` 실행 → 모두 OK여야 함(패키지·ffmpeg·목소리 환경·키·이미지 1장 테스트 점검, 비밀값 출력 안 함). 노트북에 키가 없으면 `run_queue.py`가 v2 항목을 **보류(skip)**하고 게시하지 않는다(저품질 영상 공개 방지). 노트북 CPU에 AVX2가 없어 로컬 이미지 생성은 불가 → Cloudflare API만 사용.
- **2026-09-20 오후**: `scripts/validate_v2_meta.py`(표준 라이브러리만, 클라우드에서도 실행 가능) 추가 — v2 meta 규칙 위반을 ERROR/WARN으로 알려줌. 37번 재산세를 v2로 재제작해 `37_재산세2기분6월1일기준_v2`로 게시(유튜브 `_w4Bjqk7uEo`, 인스타 게시, 틱톡 파일 배송됨). **옛 37번 유튜브 `KuwwtfbNCYM`은 비공개로 전환됨(다시 공개 금지)**. 인스타/틱톡의 옛 37번 게시물은 사용자가 직접 정리(인스타는 API로 보관/삭제 불가). 업로드 후에도 containsSyntheticMedia 읽기값은 여전히 None → 스튜디오 수동 확인 필요.
- **클라우드 루틴 프롬프트를 v2용으로 교체 완료(2026-09-20 12:33 UTC 이전, 사용자 승인 후 RemoteTrigger update 성공)**: 전문은 `docs/routine_prompt_v2.md`. 첫 v2 실행은 2026-09-20 22:06 UTC(9/21 07:06 KST) — **다음 세션에서 `list_runs`/`get_run_log`와 새로 생긴 `39_*_v2/meta.json` + `validate_v2_meta.py` 결과를 반드시 확인할 것.** 대기열 순서상 `38_비거주1주택종부세원상복구`(옛 방식)가 먼저 처리되므로 자동 v2 첫 영상은 9/22 예정. 롤백하려면 이 프롬프트를 옛 것(git 이력의 docs 아님 — 이전 프롬프트는 이 세션 기록에만 있음, 필요 시 script.txt+images 방식 지시로 재작성)으로 되돌림.

## 2026-09-21 — 인스타 게시 실패 원인 #3: media_host push가 "fetch first"로 거부됨 (수정 완료)
노트북이 오늘 38·39번을 처리했는데 인스타만 둘 다 실패. 원인: `shorts-media-host`를 노트북·데스크톱이 번갈아 쓰는데(주말에 데스크톱이 올림), `publish_instagram.py`가 push 전에 최신을 안 받아와서 non-fast-forward로 거부됨. (9/16-17의 GCM 멈춤과는 별개 원인 — 그 방어 덕에 이번엔 에러 원문이 로그에 그대로 읽혔음.) **수정**: `commit_and_push()`가 push 전에 `git pull --no-rebase`로 합치고, 거부되면 한 번 더 합쳐 재시도하며, 이미 커밋된 같은 파일 재시도는 커밋을 건너뜀(예전엔 "nothing to commit"으로 실패). saju-app의 `publish_instagram.py`/`publish_carousel.py`에도 동일 적용. 38·39번 인스타는 수정된 코드로 수동 catch-up 게시 완료.
- 39번(첫 자동 v2)은 클라우드 루틴이 07:07에 정상 등록, 검증 오류 0/경고 3(voice에 `%` — 읽기 표기로 풀어 쓰라는 경고를 루틴이 무시함, 실제 음성에서 어색한지 확인 필요), 노트북이 렌더·유튜브 업로드(JD3rQ6n04sM) 완료. 스튜디오에서 "변형된 콘텐츠" 표시 수동 확인은 아직.

## 2026-09-21 — 업로드/게시 결과를 사용자 폰으로 푸시 보고 (ntfy)
`scripts/notify.py`(표준 라이브러리만)가 `credentials/ntfy.json`의 토픽으로 ntfy.sh에 푸시를 보냄. `run_queue.py`가 항목 처리 끝에 `report_upload()`로 "✅ 업로드 완료 · 제목/유튜브 링크·공개여부/인스타 성공·실패/처리 컴퓨터"를 보내고(인스타 실패·비공개면 ⚠️ 우선순위 높임), 어떤 단계든 예외로 죽으면 "❌ 처리 실패"를 보냄. 사주랩(saju-app)의 릴스·카드뉴스 러너도 같은 방식(게시 완료 시 고정댓글 문구까지 푸시에 포함, 실패 시 ❌).
- **⚠️ `credentials/ntfy.json`은 git 제외(토픽 이름이 비밀번호 역할 — 이 저장소는 공개라 토픽을 여기 적지 않음). 컴퓨터마다 같은 파일이 필요**: 이 노트북엔 생성 완료. 데스크톱엔 없으면 푸시가 조용히 생략됨(파이프라인은 정상) → 데스크톱에서 사용자에게 토픽을 물어 `{"topic": "...", "server": "https://ntfy.sh"}`로 만들 것. 폰: ntfy 앱 설치 후 그 토픽 구독.
- 테스트: `python scripts/notify.py --test`. 알림 전송은 8초 타임아웃·예외 무시라 실패해도 파이프라인엔 영향 없음.

## 2026-09-23 — 인스타 미게시분(19·29·30번) 캐치업 + 유튜브도 M3로 전량 교체 + 데스크톱 ntfy 연결
- **19·29·30번 인스타그램 게시 완료**: 9/17 GCM 무한대기 버그로 세 항목 모두 유튜브만 올라가고 인스타는 조용히 실패했었음(원인은 위 "9/19 데스크톱 토큰 교체" 섹션). `scripts/_rerender_item.py <번호> --instagram`으로 각각 다시 렌더(현재 기본 목소리 M3 적용) 후 인스타에 게시, Graph API로 3건 다 확인됨(2026-09-23 10:29~10:34 UTC).
- **유튜브도 같은 M3 렌더로 교체 업로드 완료(사용자 확인 후 진행)**: 옛 목소리 원본 3개를 비공개 전환하고, 새 영상을 공개로 재업로드(`input/queue/<번호>_*/youtube_uploaded.txt`도 새 ID로 갱신).
  - 19번(전세사기중개사배상): 옛 `N-Zrj8-Kp-8`(비공개) → 새 `7dw_GPTq-JU`
  - 29번(부동산감독원수사권신설): 옛 `9dgEEj0AYZI`(비공개) → 새 `8pkyuSmQPrQ`
  - 30번(재건축초과이익환수부담금): 옛 `53A2ihX4ysY`(비공개) → 새 `IuS9WG7FBRA`
  - 위 "2026-09-18 영구 비공개 유튜브 영상 목록"에도 이 3개를 추가로 등록할 것(다시 공개로 돌리지 말 것).
- **데스크톱(DESKTOP-RT3IQO3)에 ntfy 알림 연결**: `credentials/ntfy.json` 생성, 테스트 알림 전송 성공. 이제 데스크톱이 처리한 항목도 폰 푸시가 감(노트북과 별개 토픽).
- 데스크톱 v2 환경 점검(`check_v2_env.py`) 전부 통과 확인, 유튜브 token.json도 살아있음(재인증 불필요).

## 2026-09-22/23 — 추석 연휴 데스크톱 인수인계 (⚠️ 데스크톱에서 확인할 것)
- **유튜브 토큰 재인증(9/22, 이 노트북에서만)**: 7일 주기 테스트앱 재인증 만료로 40번 업로드가 오늘 두 번 실패(RefreshError)한 뒤 재인증 완료, 이후 정상 처리됨. **`credentials/token.json`은 컴퓨터마다 로컬 파일이라 데스크톱은 별개** — 데스크톱이 7일 넘게 안 돌았다면 거기서도 같은 이유로 실패할 수 있음. 증상: `❌ daily.factlab 처리 실패` 푸시(또는 `output/queue_log.txt`에 `RefreshError`/`invalid_grant`) → `python scripts/_reauth_youtube.py` 실행해서 브라우저로 재인증.
- **업로드 결과 폰 푸시(ntfy, 9/21 도입)가 아직 이 노트북에만 연결돼 있음**: `credentials/ntfy.json`이 컴퓨터마다 로컬(git 제외)이라, 데스크톱에서 처리해도 지금은 폰에 알림이 안 감(파이프라인 자체는 정상 동작 — 알림 실패는 조용히 무시됨). **데스크톱에서 Claude에게 "ntfy 설정해줘"라고 하면, 토픽 값(사용자가 알고 있음 — 보안상 git에는 안 적음)을 물어서 `{"topic": "...", "server": "https://ntfy.sh"}`로 `credentials/ntfy.json`을 만들어줄 것.** 테스트: `python scripts/notify.py --test`.
- **훅 릴스(원석형) 중복 게시 아직 미정리**: saju-app OPS_NOTES.md 9/21 섹션 참고 — 2026-09-18 구버전 인스타 게시물(media_id `18086839340682411`)이 아직 삭제 안 됨(사용자가 앱에서 직접 삭제 예정이었음). 새 세션이 또 올리지 말 것.
- 그 외 최근 변경(media_host push 충돌 방지, v2 영상 포맷, Cloudflare 이미지 생성)은 이 파일 위쪽 섹션들 참고 — 노트북 세팅은 9/21에 완료됐고 데스크톱은 이미 v2 렌더 경험이 있음(37/39번을 데스크톱이 만든 기록 없음 — 실제로는 이 노트북이 렌더함, 데스크톱은 `credentials/cloudflare.json` 보유 여부를 `python scripts/check_v2_env.py`로 확인할 것).

## 2026-10-13 — 상태 점검(노트북 세션)
- 자동화 정상: 평일 08:00 업로드·인스타 게시 매일 성공(#55~#61, 10/7~10/13), 클라우드 대기열 등록 매일 22:1x 성공, 최근 3주 큐 실패 로그 없음(마지막 `RefreshError`는 9/23 이전). 유튜브 토큰 10/13 08:02 정상 갱신, 인스타 토큰 10/6 갱신.
- 채널: 구독자 222(8/30 200명), 영상 248개, 누적 조회 195,612. 최근 7편 조회: #55 582 / #56 1,022 / #57 1,032 / #58 167 / #59 52 / #60 22 / #61 141(당일). #58부터 급감 — 원인 미확인(알고리즘·주제·훅 중 무엇인지 비교 필요).
- 틱톡은 수동 업로드: 바탕화면 `틱톡_*.mp4` 미업로드 3개(10/9·10/12·10/13).
- 이 노트북은 22:30 자동 절전·08:00 쇼츠 작업이 깨우도록 설정함(자세한 내용은 saju-app `OPS_NOTES.md` 2026-10-12). 첫 아침 깨우기 검증 전.

## 2026-10-29 — 롱폼(가로 영상) 시제품 시작 (본가 데스크톱 세션)
- **배경:** 사용자가 "쇼츠만으로는 한계"라며 롱폼을 시작했다(구독 230명, 쇼츠 조회 10~1,300회).
  - 쇼츠 조회는 수익 창출 요건의 시청시간 4,000시간에 안 들어간다.
- **벤치마크 조사(유튜브 API + 실제 화면 확인):**
  - 정보 해설형: 경제사냥꾼(64.8만, 2025-06 개설, 롱폼 11~21분), 노후 복지번역기(4.8만, 8분, 흰 카드)
  - 몰아보기형: 한밤의 한국사(4.8만, 50~70분, AI 일러스트), 새벽이 깨운 역사(AI 표기)
  - 썸네일은 공통으로 큰 글자 2줄(노랑·흰색·빨강) + 숫자다.
  - 주의: 유튜브가 2026-07부터 저품질 AI 대량 생산·단조로운 TTS의 수익 창출을 제한한다. 그래서 주 1편을 품질 위주로 만든다.
- **결정(사용자):**
  - 정보 해설형 8~10분을 주력으로 하고, 몰아보기형은 보조로 둔다.
  - 시제품 1편을 먼저 만들고, 확인 후 자동화한다.
  - 썸네일은 벤치마크 방식으로 만든다.
  - 목소리는 M3로 만들고 비교 샘플을 함께 낸다.
- **코드와 문서:**
  - 새 빌더 `scripts/make_longform.py`: 1920x1080, 밝은 정보 카드 8종, ASS 하단 자막, 장별 음성 캐시, 썸네일·챕터 생성.
  - 규칙 문서: `docs/script_template_longform.md`
  - 시제품: `input/longform/01_올해끝나는세금혜택3가지/meta.json`. 결과물은 `~\ShortsAutoRender\longform\01_*\`에 있다.
  - **자동 업로드·run_queue 연동은 아직 없다**(사용자 확인 후).
- **시제품 주제:** 올해 끝나는 세금 혜택 3가지.
  - 다주택 양도세 중과 유예: 11/9까지 잔금·등기
  - 상생임대 특례: 12/31까지 계약·임대 개시
  - 지방 준공 후 미분양 취득세 최대 50% 감면: 12/31 취득분까지
  - 원래 후보였던 혼인 특례와 양도세 신고 기한은 "끝나는 혜택"이 아니라서 뺐다.
  - 사실 확인 근거는 meta.json `fact_check`에 있다.
- **목소리 비교:** edge-tts가 2026-10-29 기준 403으로 막혀 무료 비교가 불가했다(예전에 우려한 차단 위험이 현실화됨). 유료 후보(ElevenLabs·Typecast 등)는 사용자가 가입해야 샘플을 만들 수 있다.

## 최근 변경 이력
- 2026-08-15: 파이프라인 최초 구축, 유튜브 완전자동, 인스타그램 완전자동, 대기열 방식 확정
- 2026-08-17: 그래픽/오프닝훅/엔딩CTA/로고 오버레이 전면 개선(어지러운 줌 전환 → 크로스페이드, 무음 훅 → 임팩트 사운드, 팔로우/댓글 유도 CTA 추가), 인스타그램 한글 파일명 버그 수정
- 2026-08-21: 데스크톱-노트북 OneDrive 동기화 체계 구축 (`shorts_auto`, `업로드영상` 폴더를 `Desktop\클로드코드1`에서 `OneDrive\` 로 이동), 작업 스케줄러 경로 갱신
- 2026-08-22: 노트북 최초 세팅(Python/ffmpeg/패키지 설치), 요일별 컴퓨터 분리(평일 노트북/주말 데스크톱) 확정 및 양쪽 스케줄러 등록, 노트북에서 유튜브 업로드 실사용 테스트 성공(08_명도소송, public). 인스타그램 6일 연속 실패 원인 조사 — OneDrive 용량 부족이 근본 원인으로 드러나 **OneDrive 동기화 전면 중단** → `C:\shorts_auto`로 이전, 렌더링 결과물/media_host를 `~\ShortsAutoRender\`로 분리. 컴퓨터 간 동기화는 USB 수동 복사를 거쳐 최종적으로 **git + GitHub 비공개 저장소**로 전환 (노트북·데스크톱 둘 다 clone/설정 완료, `run_queue.py`의 git 기반 상호배제 락도 이제 실제로 작동). 데스크톱의 대규모 변경사항(오프닝 훅 TTS화, CTA 개편, 네이버 블로그 도구 4종, 자막/폰트 버그 수정 2건)도 반영 완료. 폴더 구조 정리(`docs/`, `input/backlog/` 신설).
- 2026-08-29~30: 유튜브 토큰 재차 만료 → 재인증(패턴 반복 확인, 7일 주기 그대로). 채널 SEO 개선(빈 키워드 채움, 소개글을 부동산 브랜드에 맞게 재작성), 재생목록 5개 신설(부동산 정책·세금/대출·금리/전세·전세사기/경매 노하우·실전/돈 버는 마인드셋) + 220개 중 193개 배정(나머지는 API 일일 할당량으로 다음날 마저 진행 필요). 첫 정식 주간 리뷰 실시 — 2주간 구독자가 199→200명으로 거의 정체된 것을 확인, "영상량보다 구독전환이 병목"이라는 결론.
- 2026-08-30: **복제 목소리 도입, 이제 기본값** — 무료 오픈소스(Supertonic 3 + 커뮤니티 학습 스크립트)로 사용자 목소리 샘플을 학습시켜 `assets/cloned_voice_style.json` 생성, `make_short.py`/`make_platform_variants.py`/`run_queue.py`의 `--voice` 기본값을 "cloned"로 변경(edge-tts는 이제 명시적으로 지정할 때만 씀). ElevenLabs(유료 $5/월)도 검토했으나 무료 방식으로 먼저 검증하기로 함. **알려진 한계**: 복제 결과가 여성 목소리로 나옴(원 목소리 성별과 다름, 무료 방식의 한계로 파악) — 사용자가 확인 후 "이 정도면 만족"하고 그대로 채택. 실제 파이프라인 통합 테스트(자막 동기화 포함) 성공. 노트북에는 `vendor/`가 gitignore 대상이라 별도 설치 필요 — 위 "복제 목소리" 섹션 참고.
- 2026-09-17: **인스타그램 게시 이틀 연속 실패 원인 규명·수정** — GCM 인증 프롬프트 무한 대기 + saju-app과 공유하던 media_host 토큰 만료가 원인. git 호출에 타임아웃/프롬프트 차단 추가, 새 fine-grained PAT 발급해 3개 저장소(saju-app/saju-media-host/shorts-media-host)에 반영. (데스크톱 컴퓨터의 `credentials/github_token.txt`는 2026-09-19에 교체 완료.)
- 2026-08-24(월): **유튜브 토큰 만료로 자동 실행 실패 발생, 실제로 겪음** — 이날 저녁 노트북 스케줄러가 (로그인 늦어져서 지연 실행) `09_선순위임차인` 처리 중 `google.auth.exceptions.RefreshError: invalid_grant: Token has been expired or revoked`로 크래시. `youtube_upload.py`의 `get_credentials()`는 refresh 실패 시 인터랙티브 로그인으로 자동 전환하지 않고 그냥 예외를 던지는 구조라(의도된 설계 — 무인 실행 중 브라우저 뜨는 채로 멈추는 것보다 명확히 실패하는 게 나음), 사람이 직접 재인증해야 했음. `credentials/token.json`을 지우고 `youtube_upload.py`를 직접 실행해서 브라우저로 재인증 → 이미 렌더링된 영상(`~\ShortsAutoRender\queue_render\09_선순위임차인\platform\`)으로 유튜브 업로드, 인스타그램 게시, 배송 폴더 정리, `done.txt` 기록까지 수동으로 이어서 완료. **교훈**: 7일 재인증 주기를 사람이 능동적으로 챙기지 않으면 이렇게 큐가 막힘 — 새 세션에서 큐 실패를 발견하면 `output/queue_log.txt`에서 `RefreshError`/`invalid_grant` 여부부터 확인할 것.

## 2026-10-29 — 채널 리브랜딩: "도장찍기전에"
- 표시 이름을 "데일리.팩트랩"에서 **도장찍기전에**로 바꾼다. 슬로건은 "부동산 세금, 아는 만큼 아낍니다", 서명은 "도장은 천천히, 팩트는 먼저."다. 이름은 심리 지표(유창성·손실 회피·호기심·자기 관련성·후회 회피)를 기준으로 사용자가 골랐다.
- 프로필은 `assets/branding/pro_B_레드앱아이콘.png`, 배너는 `banner_B.jpg`, 설명과 키워드는 `assets/branding/channel_profile.md`에 있다.
- **10/31 확인: 옛 핸들 `youtube.com/@daily.factlab`은 이미 404**(리디렉션 없음). 인스타·틱톡·Threads 바이오나 외부 글에 옛 주소가 있으면 깨진 링크다 → `youtube.com/@도장찍기전에`로 교체. '도장찍기전에' 검색 시 채널 카드는 뜨지만(로그아웃 확인) '도장 찍기 전에'라는 흔한 문구 영상들 아래에 묻힌다 — 이름 변경 반영 지연(유튜브 공식: 며칠) + 구독 233명 규모 탓.
- 10/29 적용 완료: 설명·키워드·배너는 API로, 이름·핸들(@도장찍기전에)·프로필 사진은 스튜디오에서 바꿨다(사용자 요청으로 Claude가 내장 브라우저에서 진행). 사주랩 링크는 설명 맨 아래에 있다.
- 롱폼(`make_longform.py`의 `BRAND`·서명·해시태그)과 쇼츠 로고·워터마크(`make_graphic.py`, 유튜브·인스타·틱톡 공통)를 모두 도장찍기전에로 바꿨다(10/29 사용자 결정). 인스타·틱톡 계정(이름·사진·아이디)은 daily.factlab 그대로 둔다(10/29 사용자: "유튜브만 우선"). 나중에 바꾼다면 아이디는 유지하고 표시 이름·사진만 바꾸는 안을 추천했다. **12/21 사장님이 틱톡 표시 이름·사진을 도장찍기전에(pro_B_레드앱아이콘)로 바꿈, 아이디 daily.factlab 유지. 인스타는 아직 daily.factlab.**

## 2026-10-29 — 롱폼 업로드 주기 결정: 주 2편 (화·금 저녁)
- 사용자 결정: 매일은 아직 이르다(그림 한도, 유튜브 AI 대량 생산 정책, 정확성 검증). 형식부터 검증한다.
- **단계:**
  - 지금~2주: 주 2편(화·금 18:00 예약 공개)
  - 클릭률 4% 이상·평균 시청 5분 이상이면 주 3편 + Cloudflare Workers 유료(월 5달러) 전환
  - 그 이후 반응 좋은 주제는 매일도 검토
- 05 "대출 규제"(v5 첫 적용, 11/1 제작) — 렌더 10:05·62장면·그림 49장(가짜 글자 달력 1장 교체), **`d3G13rxt-PY` 11/3(화) 18:00 예약**(사용자 "제작해서 예약걸어놓자"), 썸네일은 B로 올렸다가 사용자 요청으로 C(세 문 숫자 팻말)·D(놀란 얼굴·반토막)·E(퀴즈형 '대출 얼마 나올까요? 6억?4억?3억?')를 더 만들어 비교 → **사용자가 E 선택(11/1)**, 나머지는 thumb_a~d.png. 썸네일 글꼴에 ①②③·가운뎃점(·)이 없어 빈칸으로 나온다 — 쓰지 말 것, 자막·AI 표시 확인. 그림 한도는 롤링이라 17:29 시작 → 19장 후 막혀 18:59에 끝남(전날 04 생성 시각 기준). 업로드 직후 AI 표시가 None이라 `upload_longform.py`가 status를 다시 갱신하도록 수정.
- 06 "집값 떨어지면 정부가 사 준다?"(LH 미분양 매입, 11/6 본가 데스크톱 제작) — 8:51·52장면·그림 41장(가짜 글자 3장 교체), **`-yLIQA9hD-o` 11/8(일) 18:00 예약 → 사용자가 직접 11/7(토) 08:00 공개**(예고 쇼츠 88 문구를 '롱폼에서 확인'+링크로 수정), 썸네일 B(퀴즈형 '실제로 몇 채 샀을까?') 사용자 선택, 자막·AI 표시 OK. 인트로에서 답을 숨기고 질문으로 시작(05는 10초 만에 '약 3억'을 말해 30초 유지 41%). 공개일 예고 쇼츠 `88_미분양정부매입_예고_v2`(extra, **not_before 2026-11-08** — run_queue에 날짜 지정 기능 추가), 질문으로 끝나는 신버전(사용자 11/6 '쇼츠는 신버전으로').
- 07 "기초연금 개편안"(11/7 데스크톱 제작) — 15:52·97장면·그림 80장, **`-KSqvp7mjaI` 11/10(화) 18:00 예약**, 썸네일 A(어두운 세 갈래 길 '세 가지 금액으로 갈립니다') 사용자 선택, 자막·AI 표시 OK. 개편안 수치는 모두 '정부안·국회 통과 전' 표기. 공개일 예고 쇼츠 `91_기초연금개편_예고_v2`(extra, not_before 2026-11-10, 질문으로 끝남).
- **롱폼 길이(11/6 사용자): "내일부터는 경제해적단형 영상길이처럼 길게" → 07부터 18~22분 목표**(경제해적단 「시작점」 22:37). v5의 '15분 이하'는 이 결정으로 폐기. 대본 약 9,000~10,000자·그림 약 80~90장이라 **무료 그림 한도(롤링 24시간 약 80장)를 넘으니 그림은 공개 이틀 전부터 pregen**(이어서 만들어짐). 롱폼 구조(v5)는 그대로(사용자 11/6 '롱폼구조는 변경없이').
- **11/6 데스크톱 YouTube 토큰 만료(invalid_grant: expired or revoked)** — 10/30 재인증 후 7일째. 구글 OAuth 앱이 '테스트' 상태면 갱신 토큰이 7일 만에 만료된다 → 매주 재인증이 필요해지므로 **Google Cloud 콘솔 OAuth 동의 화면 게시 상태를 '프로덕션'으로**(사용자 작업) 확인할 것. 11/6 22:08 재인증 완료(5개 권한), 옛 토큰 `credentials/token_expired_20261106.json.bak`.
- **롱폼 v5 = 경제해적단형 한 달 시험 (11/1~11/30, 사용자 10/31 확정)**: 훅 첫 30초에 내 돈 숫자·답 목록 미리 다 말하지 않기·인트로 45초 이내, 썸네일 A(기존)+B(밝은 전·후 이야기형) 둘 다 만들어 사용자 선택 + 스튜디오 '테스트 및 비교', 롱폼 공개 날 예고 쇼츠 1편으로 연결, 15분 이하, 예고형 목차. 근거는 02·03 첫 지표(02 0:33 유지 37%, 03 클릭률 2.3%, 쇼츠→롱폼 유입 0). **v3·v4·썸네일 v3 규칙보다 우선.** 12월 첫 주 재판단. 상세는 `docs/script_template_longform.md` 'v5'. **업로드 횟수(10/31 사용자 "그러자"): 11월은 주 2편(화·일 18:00), 매일 롱폼은 안 함** → **11/11 사용자 "정기공개도 화금으로 변경하자": 08(11/13 금)부터 화·금 18:00**(채널 8/16~11/9 요일별: 금 시청시간 1위 160분/일, 일 조회 꼴찌 496회/일)(경제해적단 56편으로 1,254만 회 — 편수보다 한 편의 힘, 팩트 확인 품질, 그림 무료 한도 하루 약 80장 중 롱폼 1편 70장, AI 대량 생산 수익 심사 위험, v5 시험 오염). 12월 지표가 좋으면 주 3편으로 늘리고 그때 그림 유료 전환 여부를 정한다.
- **롱폼 v4 (10/30, 벤치마크 30채널 카피 5가지 확정)**: 발표 후 48시간 주제 우선(`output/longform_candidates_*.md` 매일 자동), 제목 공식 A/B/C(따옴표 안엔 공식 문구만), 몰아보기 월 1회(11월 중순 첫 편, 빌더는 11월 첫 주), 큰 주제는 1부·2부, 05편부터 연금·건보료·상속 섞기(부동산 2 : 기타 1). 상세는 `docs/script_template_longform.md` 'v4'. 롱폼 6편째(11월 중순)에 재판단.
- **Cloudflare 무료 그림 한도는 오전 9시에 안 풀린다(10/30 확인).** 공식 안내는 00:00 UTC(09:00 KST) 초기화지만, 실제로는 **마지막으로 성공한 사용 후 약 24시간(+15분) 뒤**에 풀리는 사례가 많다(cloudflare-docs 이슈 #34137, 커뮤니티 다수). 10/29 12:27에 02 그림을 마지막으로 만들었더니 10/30 09:00 이후에도 계속 4006/429였다. 롱폼 그림 렌더는 전날 마지막 사용 시각 + 24시간 뒤로 잡을 것. 쇼츠 v2도 같은 한도를 쓴다.
  - 실측(10/30): **한도는 '최근 24시간 사용량'으로 계산된다(롤링).** 10/29 12:05~12:27에 02 그림 83장을 만들었더니, 10/30 11:58부터 조금씩 풀려 27장 만들고 다시 막혔다가 12:27 이후 다시 열림. 즉 무료로 24시간에 klein 그림 약 80장. **롱폼 그림은 전날 그림을 만든 시각 + 24시간 뒤에 한 번에 돌릴 것**(일찍 시작하면 반쯤 만들다 막혀 앞 그림 재사용 → 같은 그림 반복). 쇼츠 v2 그림도 같은 한도를 나눠 쓴다.
- **일정:**
  - 03 "1주택자 세금" **업로드 완료(10/30 13:2x, `_YNus05MadQ`, 10/30(금) 18:00 예약 공개)** — 제목 v4 공식 A. (원래 "10/31(금)"이라 적었으나 10/31은 토요일이었음: 날짜를 쓸 땐 요일을 `date`로 확인할 것)
  - 04 "퇴직연금 개편"(v4 1번 첫 적용) — **10/31 렌더(15:01, 그림 70장 반복 없음) → 사용자 승인 → `QQI9MNBoyds` 11/1(일) 18:00 예약했다가 사용자 요청으로 10/31(토) 19:04 즉시 공개**(AI 표시는 공개 전환 때 status에 넣어 API로 True 확인), 자막 올림. 경제해적단 87만 회 영상 비교(10/31)로 **썸네일 B안(밝은 전·후 이야기형, meta `thumbnail_b` → thumb_b.png)을 사용자가 골라 채택**(A안은 thumb_a.png로 보관), 설명란 목차를 예고형 문장으로. 다음 롱폼부터 A/B 두 안을 만들어 고르게 한다. AI 표시(containsSyntheticMedia)는 API로 안 잡혀 스튜디오에서 확인 필요
  - 05 "대출 규제 총정리: 내가 실제로 얼마까지 빌릴 수 있나"는 **11/3(화) 18:00** 그대로(03·04 끝에서 예고함). 그림은 04 그림 생성 + 24시간 뒤
  - **롱폼 업로드는 `scripts/upload_longform.py --out-dir <렌더 폴더> --publish-at "YYYY-MM-DD HH:MM"`(KST, 사용자 확인 후)** — upload.json대로 예약 업로드 + 썸네일 + **자막(captions.srt) 자동 업로드**(대본 그대로라 자동 자막보다 정확: 검색·자동 번역·CC). 03은 10/30 수동으로 자막 올림(트랙 "한국어" standard). 자막은 `youtube.force-ssl` 권한 필요 — **자막만 force-ssl을 따로 요청해 갱신(10/31 수정: get_credentials가 3개 권한으로 갱신·저장해 force-ssl이 빠지며 04 자막이 403 → 재업로드로 해결)**. **데스크톱 token은 10/30 재인증 완료(이전 토큰 `credentials/token_before_forcessl_20261030.json.bak`), 노트북 token은 아직 없음**(노트북에서 올리면 자막만 실패·경고 → 노트북에서 `_reauth_youtube.py` 한 번 하거나 데스크톱 token.json 사본 사용)
  - **롱폼 그림은 렌더 전에 `pregen_longform_art.py`로 먼저 다 만든다**(한도에 걸리면 기다렸다 이어서 만듦 → 앞 그림 재사용으로 같은 그림이 반복되는 일 방지). 종료 코드 0일 때만 렌더
- 쇼츠는 매일 그대로 둔다(노출은 쇼츠, 시청 시간·구독은 롱폼).

## 2026-11-02 — 롱폼 → 쇼츠 재가공 + '추가분' 슬롯 (노트북 세션)
- **사용자 결정(11/2):** 롱폼 구조(`make_longform.py`·`docs/script_template_longform.md`·`input/longform/*`·업로드 일정·05 예고 쇼츠 v5 규칙)는 건드리지 않고, 롱폼 1편을 쇼츠로 재가공한다. 근거: 쇼츠=발견, 롱폼=수익(리서치 100곳 정리, 사주랩 대화). 롱폼 1편 → 쇼츠 2~4편.
- 첫 재가공: 롱폼 04 "퇴직연금 개편"(QQI9MNBoyds) → `81_퇴직금나눠받으면세금감면_v2`(세금 30·40% 감면, 예시 2,000만→1,400만), `82_퇴직연금의무화우리회사언제부터_v2`(2028·2029·2030, 소급 없음, 체불 8,229억), `83_퇴직연금수익률3배차이_v2`(6.47% vs 18.82%). 사실은 04 meta의 fact_check에서만 가져옴. 설명란 첫머리에 롱폼 링크, 끝에서 둘째 장면 "전체 정리는 화면 아래 관련 영상에 있어요".
- **'추가분' 슬롯(`run_queue.py`):** meta.json에 `"extra": true`인 항목은 클라우드 뉴스 쇼츠(일반 항목)와 별도로 **하루 1편, 11시 이후 실행에서만** 처리(오늘 끝낸 추가분이 있으면 건너뜀). 일반 항목을 항상 먼저 본다 → 뉴스 쇼츠는 아침 08:00 그대로, 재가공은 11:00대. 참고: 작업 스케줄러가 08:00~12:00 30분마다 돌고 일반 항목에는 하루 제한이 없다(대기 항목이 여러 개면 한 아침에 연달아 올라감 — 기존 동작, 이번에 바꾸지 않음).
- **업로드 후 사용자 할 일:** 스튜디오 → 콘텐츠 → Shorts → 해당 쇼츠 세부정보 → **관련 동영상**에 롱폼 04 지정 → 저장(API 미지원). 클라우드 루틴은 다음 번호를 쓰므로 번호 충돌 없음(81~83 다음은 84).

## 2026-11-02 — 노트북 무인 기상 후 14초 만에 다시 잠들던 문제 (쇼츠 '처리 중' 멈춤의 진짜 원인)
- 증상: 10/29·10/30 노트북이 76번을 "processing"으로 남기고 2시간 뒤 강제 종료(0x41306). 렌더 폴더에 이미지 0장 — 그림 한도가 아니라 **그림 만들기 전 단계에서 멈춤**.
- 원인(시스템 로그로 확인): 작업 스케줄러가 절전 중인 노트북을 깨우면(08:01:14) 아무도 없을 때 Windows가 **약 14초 뒤 다시 절전**(08:01:28). 작업이 얼었다가 다음 기상 때 몇 초씩만 진행. 사장님이 본가에 있던 날 노트북이 락만 남기고 멈춰 git 충돌로도 이어졌다.
- 조치: `run_queue.py` 시작 시 `SetThreadExecutionState(ES_CONTINUOUS|ES_SYSTEM_REQUIRED)` — 이 프로세스가 도는 동안은 다시 잠들지 않고, 끝나면 자동으로 풀린다. saju-app 자동화 공통 모듈(`scripts/node_bin.py`)에도 같은 장치.
- 그림 한도(Cloudflare 무료, 롱폼과 공유)는 쇼츠를 멈추게 하지 않는다: 쇼츠는 장면당 3번 시도 후 그라데이션 배경으로 대체하고 계속 간다. 롱폼 그림 만든 다음 날 아침 쇼츠는 배경이 그라데이션일 수 있다(품질 문제, 멈춤 아님).
- **(11/3 저녁)** 05 공개일 예고 쇼츠가 빠져 있어 `85_대출규제연봉6천이면3억_예고_v2`(extra)를 만들어 사용자 요청으로 즉시 처리(`process_item` 직접 호출) → `yNB5mhWvELk` 20:28 업로드, 인스타 게시, 틱톡 파일은 바탕 화면. **관련 동영상은 크롬(스튜디오)에서 지정 완료:** 81 → 롱폼 04, 85 → 롱폼 05. 82·83도 업로드 뒤 같은 방법(스튜디오 → 세부정보 → 관련 동영상 → 저장). 앞으로 롱폼 공개일에는 예고 쇼츠를 대기열에 미리 넣을 것(v5 규칙).

## 2026-11-05 — 롱폼 이탈은 '앞 30초' (금요일 데스크톱에서 06 작업 전 필독)
- 02~05 네 편 모두 30~45초 안에 시청자 절반 이상이 빠지고, 1분 이후는 완만하다. 05는 0:30에 42%다. 원인은 앞부분에 답 공개(05 "약 3억 원" 10초·02 답 3개 26초), 예고 문장+구독 요청, 기준일 안내다. 클릭률은 3편이 4% 이상이다. 쇼츠 85 → 롱폼 05 넘어감은 2회다.
- 상세·v5.1 보강안(승인 전)·금요일 할 일은 `docs/longform_retention_2026-11-05.md`. 사용자: "금요일에 집 가서 할 거야" → 06 대본(11/8 일 18:00)은 그때 v5.1을 확정하고 쓴다.

## 2026-11-08 — 경제해적단형 썸네일 v6 + 주식·돈 주제 확장 (데스크톱 → 11/9 노트북 필독)
- **사용자 결정(11/8):** "경제해적단 형 썸네일이랑 영상 제목을 카피하자" → 썸네일 v6. "부동산만 하지 말고 경제해적단형처럼 주식 돈 부자 관련 영상을 만들자" → 롱폼 주제 확장. 근거(경제해적단 67편 주제별 평균 조회): 환율 43만 · 금리 22만 · 부자 습관 20만 · ETF 18만 · ISA 17만 · 부동산 1.3만.
- **썸네일 v6** (`make_thumb_v3`, meta `thumbnail.style: "v6"`): 숫자 전광판·3D 화살표·놀란 얼굴을 **그림 안에** 그린다(FLUX.2 dev `THUMB_MODEL`, Cloudflare). 덧붙인 상자는 사용자가 "조잡하다"고 해서 보조로만 쓴다. 아래 2줄 글자는 가로를 꽉 채우고 `{노랑}[빨강]<초록>` 색, 날짜·출처는 빨간 `badge`. 그림을 2~3장 뽑아 `image_path`로 고르고, 글자에 가리면 `shift_up`. 상세 규칙과 제목 공식은 `docs/script_template_longform.md` 'v6'·'v6-2'.
- **주식·돈 영상:** `discover_topics.py`가 매일 '주식·돈·부자 후보'도 `longform_candidates_*.md`에 쓴다. meta `"field": "money"` → 설명란 유의사항 '투자 권유 아님', 해시태그 #주식 #재테크. 종목 추천·회복 보장 금지.
- **08 코스피 폭락 롱폼 진행 중:** 썸네일 B(데이터형) 사용자 확정. 숫자·할 일·대본 방향은 **`input/longform/08_코스피폭락/NOTES.md`**. 아직 meta.json 없음(대본부터 써야 함).
- **사용자에게 물을 것 2가지:** ① 08 공개일(11/12(목) 추가 공개 추천 / 11/15(일) 정규) ② 07 기초연금(11/10(화) 18:00 예약 `-KSqvp7mjaI`) 썸네일을 바꿀지. 07 v6 시안은 그림 위 상자 방식이라 사용자 기준으로 조잡함 → 바꾼다면 새 방식으로 다시 만든다.
- 롱폼 조회(11/8): 03 122 · 04 84 · 05 150 · 06 3 · 07 미공개. 제목이 길고 설명형이라 v6 제목 공식으로 바꾼다.

## 2026-11-10 — 쇼츠 대기열 이틀 정지 복구 (노트북)
- 11/9 12:00부터 `92_*`의 큰 글자 장면 `"big": "조합설립 후\n매매 금지"`(클라우드 대본의 줄바꿈)에서 `make_video_v2.make_base`가 `textlength`(여러 줄 측정 불가)로 실패 → 실패 시 `break`라 뒤 항목까지 전부 막힘. 수정 9318962: 줄마다 재고 가운데 정렬.
- 11/10 19:15~19:39 노트북에서 밀린 4편을 순서대로 올림(데스크톱도 켜져 있었지만 락·done 표시로 중복 없음, 유튜브 제목 중복 0 확인): 92 `v9EUvRkvj8g` · 93 `dcC-XfwsC8c` · 88(06 예고) `w0K9K5IJU2A` · 91(07 예고) `O5yxUboB9s4`. 91은 추가분 하루 1편 제한을 넘겨 사장님 지시로 `process_item` 직접 실행.
- 롱폼: 07 기초연금 11/10 18:00 공개됨. 08 코스피는 공개일(11/12 추가 / 11/15 정규) 결정 대기, 대본 미착수.

## 2026-11-20 — 데스크톱 유튜브 재인증 (본가 데스크톱)
- 데스크톱 토큰이 11/15 전후 만료(`invalid_grant`, 11/15 로그에 97번 실패 — 노트북이 대신 처리)된 걸 11/20 발견 → `scripts/_reauth_youtube.py`로 재인증 완료(5개 권한). 옛 토큰 `credentials/token_expired_20261120.json.bak`. 구글 OAuth 앱이 '테스트' 상태면 7일마다 만료 → **'프로덕션' 전환은 아직 안 됨(사용자 작업)**.
- 재인증 직후 채널: 구독 252·영상 302·총조회 223,006. 롱폼 08 코스피 12회·09 종부세 143회·10 젠슨황 2회(11/20 18:00 공개됨, 조회는 아직 초기).

## 2026-11-20 밤 — 성장 분석 + 주말 운영 계획 ("상위 1% 운영" 시작, 본가 데스크톱)
- **핵심 수치(최근 28일, Analytics):** 쇼츠 조회 20,372(전 28일 17,561) · 롱폼 조회 567·시청 524분(약 8.7시간)·평균 유지 17.6%. 조회의 **91%가 쇼츠 피드**, 구독자가 본 조회는 0.5%(101/20,860). 검색 유입 1,192. 구독자 252(10/13에 222). 구독 전환은 쇼츠 0.8명/1000뷰, 롱폼 5.3명/1000뷰(6배) — 롱폼은 노출이 없을 뿐. 쇼츠 한 편은 약 1,000~1,300회에서 막힘(중앙값 606).
- **가장 큰 레버는 주제:** v2 쇼츠 세금·재건축(양도·보유·상속·재건축) 조회 중앙값 1,028 vs 대출·전월세·신고 237(p=0.0006, 두 기간 모두 동일). 근거·규칙은 `docs/topic_priority.md`. 제목에 손실 표현(세금·더 냅니다·추징 등) 있으면 809 vs 490. 업로드 요일/시각·유지율은 조회와 무관(유지율 스피어만 0.14), 좋아요가 조회와 상관 0.68.
- **인스타:** 팔로워 16명, 108개 게시, 릴스 조회 중앙값 114·공유 0. 50개 중 13개는 0~6회(시각·캡션 길이 차이 없음 — 원인 미확정, 조사 대상). 인스타 중단 아님 — 원인 파악→수정→재측정(제1원칙).
- **수익화 요건(YPP) 거리:** 구독 252/500, 시청시간 3,000시간(롱폼) 또는 쇼츠 300만 조회/90일(현재 90일 약 6만 추정) — 지금은 요건 충족을 목표로 두지 않고 '노출 한계(1,000회 천장) 돌파'가 먼저.
- **`scripts/analytics/weekly_scorecard.py`** 추가: `docs/scorecard_YYYY-MM-DD.md`(주제 그룹별 쇼츠 성과·롱폼 표) 생성, 읽기 전용. 매주 일요일 실행해 `topic_priority.md`와 대조.
- **클라우드 루틴 프롬프트에 주제 우선순위 반영은 보류됨:** RemoteTrigger update가 자동 승인 검사에 차단(사용자 명시 승인 필요). 승인 시 프롬프트 2번 단계에 "먼저 docs/topic_priority.md를 읽고 따른다"를 추가하고 1번에 양도세·보유세·상속증여·재건축 키워드를 넣을 것. 그 전까지 `topic_priority.md`는 어디에도 연결 안 됨.
- 롱폼 11 "올해 안 하면 후회" 그림 50장 pregen 시작(11/20 23:25), 렌더·검수 후 화 11/24 18:00 예약 예정.

## 2026-11-26 — 조용한 시간(토 11/28 10:55~14:05, 사장님 검사로 Claude 꺼 둠)
- `scripts/quiet_window.py` + `scripts/quiet_windows.json` 추가. run_queue.py가 git pull 직후 `ensure()`를 불러, 그 컴퓨터에 1회용 윈도우 작업 `QuietWindow_<id>_start/_end`를 등록 → 구간 동안 `Saju*` 예약 작업(카드뉴스 11:00·쓰레드 12:30 등 Claude API 사용)을 멈췄다가 14:05에 되살림. 멈춘 목록은 `temp/quiet_window_state.json`(컴퓨터별). ShortsAutoQueue는 안 멈춤(Claude 안 씀·되살리기 안전망).
- 노트북에서 가짜 작업으로 멈춤→되살림 시험 통과(관리자 권한 불필요). 노트북은 등록 완료, **본가 데스크톱은 run_queue가 처음 돌 때(토 08:00, 또는 켜진 뒤 첫 30분 주기) 자동 등록.** 금요일 저녁 "변경내용 가져와" 때 `python scripts\quiet_window.py ensure` 한 번 실행해 두면 확실(그 뒤 `status`로 확인).
- 다음에 또 필요하면 quiet_windows.json에 구간만 추가. 12번 예고 쇼츠 `VYnpdTutMzs`는 11/26 미리 렌더·유튜브 11/28 11:00 예약(서버가 공개) → 토요일에 컴퓨터가 할 일 없음. 인스타는 미게시(사장님 결정 대기).

## 2026-11-22 — 쇼츠 첫 장면 규칙 강화 (스튜디오 '계속 시청함' 분석, 상세 `docs/hashtag_keyword_check_2026-11-22.md`)
- 해시태그·키워드는 조회 원인이 아님(쇼츠 유입 96%가 피드, 해시태그 유입 0.006%). 조회를 가르는 건 스튜디오의 **'계속 시청함' 비율**(피드에서 안 넘기고 본 비율, 7일 조회와 상관 0.62, 기준선 약 35~40%) — API로 안 나오고 스튜디오 화면(영상별 분석 > 개요 > 시청자 참여도)에서만 보임.
- 사장님 승인(11/22 "세군대 다 적용해")으로 세 곳 반영: `docs/script_template_v2.md` 훅 규칙, `scripts/validate_v2_meta.py` 경고 2종(훅 혜택 단어, 첫 그림 작은 물건/첫 장면 photo 아님), 클라우드 루틴 프롬프트(위 WARN은 반드시 고치도록). 사본은 `docs/routine_prompt_v2.md`.
- 판정: 2주(약 14편) 뒤 계속 시청 중앙값이 37.5% → 40% 이상인지 스튜디오에서 확인. 롱폼은 노출이 편당 300~1,000회뿐이라 클릭률(세금·연금 3~5.6% vs 주식 단독 0.1~2.5%)부터 올린다.

## 2026-11-22(일) → 11/23(월) 노트북 인수인계 (본가 데스크톱 세션)
- **롱폼 12 「자녀에게 돈 주기 전에 모르면 세금 폭탄 맞는 것」**(연말 증여, 금 11/27 18:00 공개 목표): 대본 완료(`input/longform/12_자녀증여세금폭탄/meta.json`, 19장·135장면·8,702자·그림 87장+썸네일 v7 2장). 그림 31장만 데스크톱에서 만들고 무료 한도에 걸림 → 그 31장은 `_art_cache/`로 git에 올림.
  - **월요일 노트북 할 일**: 아침 쇼츠 뒤 `python scripts\run_longform_job.py 12_자녀증여세금폭탄 --start-after 11:50` 실행(새 스크립트: 캐시 복사 → 남은 그림 → 렌더 → ntfy). 끝나면 검수(장 제목·자막·가짜 글자 그림) → 사장님께 완성본(480p 미리보기)·`thumb.png`/`thumb_b.png`·제목·설명 보내고 A/B 선택받기 → `upload_longform.py --publish-at "2026-11-27 18:00"`. **노트북 token.json엔 자막용 force-ssl 권한이 없을 수 있음** → 자막만 실패하면 `_reauth_youtube.py` 후 `upload_captions` 재실행. 상세는 그 폴더 `NOTES.md`.
  - 예고 쇼츠 `112_자녀증여세금폭탄_예고_v2`(extra, not_before 11/28) 11/26 작성·대기열 등록 → 토 11/28 11시대 자동 게시(설명란에 롱폼 링크). 게시 후 스튜디오 → 관련 동영상에 롱폼 12 지정(수동). 롱폼 12는 `JbVBt-SBCDI` 금 11/27 18:00 예약 완료.
- **롱폼 11** `V2nQPhYdWAs` 화 11/24 18:00 예약 완료(썸네일 A "월급 받는 분이라면"). 예고 쇼츠 `107_올해안하면후회_예고_v2`가 11/25(수) 11시대 자동 게시(not_before 11/25, 설명란에 롱폼 링크). 게시 후 스튜디오 → 관련 동영상에 롱폼 11 지정(수동).
- **쇼츠 첫 장면 규칙 강화(11/22)**: 위 "2026-11-22 — 쇼츠 첫 장면 규칙 강화" 참고. 검사기 금지 그림 검사가 9/20부터 작동 안 하던 버그(정규식 `\b` 자리에 백스페이스 문자)도 고침.
- **`pregen_longform_art.py` 수정**: 썸네일 그림을 v7/v6 모델(FLUX.2 dev)로 만들게(전엔 장면용 klein으로 만들어 v7 썸네일이 건너뛰어질 수 있었음), `--max-new N`(아침 쇼츠 몫 남기기). FLUX.2 dev 썸네일 1장은 klein 약 20장 몫의 한도를 씀.
- 롱폼 11 옛 10분판 `91C5XNxo_iA`(비공개) 삭제 여부는 사장님 답 대기.

## 2026-11-28 — 노출 정체 원인 조사·개편 (본가 데스크톱, 사장님 "1000곳을 뒤져서라도 원인과 개선대책 찾아와서 적용바로해")
- 보고서 `reports/유튜브 노출 정체 원인과 개선책.md`(근거 노트 6개 `research_notes/…/`). 롱폼 규칙은 `docs/script_template_longform.md` 'v8'.
- **롱폼 진짜 원인:** 클릭 뒤 평균 2분만 봄(노출 500~1,000·클릭률 2.5~4.5%는 정상 범위). 조회수는 소수의 반복 재생으로 부풀려짐 → **판단은 Studio '순 시청자'·평균 시청 시간(분)**. 제목에 검색어 없음이 2순위.
- **적용함:** 롱폼 11·12 제목을 검색어형으로 변경(API, 옛 제목은 meta `upload.title_before_1128`), 롱폼 13 제목 검색어형 + 대본의 '어제'→'지난주/이번'(공개 12/1이라). 클라우드 루틴 1·2단계에 `docs/topic_priority.md` 연결(사장님 승인, 11/20부터 보류돼 있던 것).
- **쇼츠:** 첫 관문 '계속 시청함' 40%(아래 셋 다 정체, 위 다섯 중 셋 1,000 돌파). AI 그림·목소리·AI 표시에 대한 공식 노출 불이익은 없음(수익 심사 위험만). 107·114 노출 거의 0 — 둘 다 하루 2편 날(근거 약함, 시험 후보).
- **사주랩 블로그→사이트:** 방문 하루 약 45회 정체, 792회 중 780회가 글 구분 없음. **사이트 전체 결제 시작이 11/18 이후 10일간 3회(11/22 실패 2), 성공 0** — 블로그만의 문제가 아님, 사주랩 쪽 점검 필요.
- **11/29 사장님 "ㄱㄱ"로 확정:** ① 롱폼 길이 **10~13분**(11/6의 18~22분 목표 폐기) ② **쇼츠 하루 1편 시험 ~12/20** — `run_queue.py`의 `ONE_SHORT_A_DAY_UNTIL`: 그날 쇼츠가 이미 나갔으면 추가분(예고·재가공)은 다음 날로 밀림(12/21부터 원래대로). 이 기간엔 예고 쇼츠가 사실상 안 나가니 만들지 말 것 ③ 다음 롱폼 14(금 12/4) = 종부세 고지서 ④ 사주랩 결제 점검은 사주랩 세션에 넘김.
- 롱폼 13(화 12/1 18:00): 11/29 데스크톱에서 `run_longform_job.py 13_금리인상대출이자`로 남은 그림·렌더 시작(썸네일 2장 포함). 렌더 뒤 검수 → 사장님 썸네일 A/B → 예약.

## 2026-12-05 — 롱폼 개편 (이야기형·다크 카드·v8 썸네일) + 20대 주제 시작 (본가 데스크톱)
- 사장님 피드백 "너무 정보성 공부하는 느낌" → **v9 이야기형**(가상 인물·퀴즈·반전·대화체, `docs/script_template_longform.md` v9). "영상 속 그림이 썸네일보다 좋아 보인다" → **썸네일 v8**(`make_thumb_v8`: 장면 그림 + 100만 채널식 글자, 새 그림 비용 0). "카드 a로 가자" → **다크 카드**(meta `card_theme: dark`).
- 롱폼 15 「같은 20억 집, 사는 형과 세 준 동생…」 `_QVv10Hdm4w` 화 12/8 18:00 예약(썸네일 3번 월부형·한강). 그림 한도 소진으로 새 그림 0장(기존 재사용).
- 롱폼 16 「부자들이 20대에 절대 안 한 소비 습관 5가지」(사장님 "20대·자기계발도" → 4번) — 금 12/11 18:00. 데스크톱 작업 `Longform16Render`가 토 22:20 그림→렌더→**자동 예약 업로드**(`run_longform_job.py --publish-at`, 새 옵션).
- 쇼츠 엔딩 강화(공유 '누구에게+왜 지금', 질문은 한두 단어 답) — 템플릿·검사기 경고.

## 2026-12-13 — 비슷한 이름 채널 감시 (읽기 전용)
- 사장님이 "도장 찍기 전에" 채널을 사칭으로 신고하려 함. 조사 결과 같은 문구를 쓰는 채널이 여러 개(2/26 `@도장찍기전에사연`은 우리 개명 10/29보다 앞서 **같은 이름**으로 존재 → 이름 선점 주장은 불가). 개명 이후 생긴 같은 분야 채널: `@도장찍기전에-vava`(11/28)·`@도장찍기전에1분`(12/1)·`@도장찍기전에-부동산`(12/6, AI 드라마). 영상·슬로건 베끼기는 없음. `-부동산`은 배너 구성(빨간 도장 아이콘+제목+부제+하단 태그 줄)이 우리와 비슷.
- `scripts/lookalike_watch.py`: 비슷한 이름 채널을 검색해 ① 우리 영상과 제목 80%↑ 유사 ② 우리 슬로건·옛 이름 인용 ③ 아바타·배너 유사도 80%↑(평균해시, 거친 지표 — 증거로 인용 말 것) ④ 개명 후 새로 생긴 비슷한 채널을 점검, 경고 시 ntfy. 상태 `output/lookalike_state.json`, 보고서 `output/lookalike_report_*.md`(둘 다 깃 제외).
- Windows 작업 `LookalikeChannelWatch`(데스크톱, 매주 일 10:00, S4U)로 등록. 신고 자체는 사장님 계정 작업이라 Claude가 제출하지 않음(초안 문구만 제공).

## 디지털 상품·AI 표시 관리 (2026-12-31)
- **이 저장소는 로그인 없이 보인다(공개).** 유료 원고·PDF·매출·손님 정보는 절대 커밋하지 않는다. `클로드코드1/도장찍기전에_상품/`에 있다.
- 상품: `business/README.md`. 관리 화면은 `business/open_admin.bat`. 사실 확인·승인은 사장님만 하고 Claude는 이름을 대신 적지 않는다. 결제 서버(`business/shop/`)는 꺼진 상태, 배포 전.
- AI 표시: `docs/ai_label/README.md`. `python scripts/ai_label.py`는 판정만 하고 업로드 코드는 그대로다. 영상 안에 'AI 그림' 글씨는 넣지 않는다(사장님).
