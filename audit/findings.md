# 통합 목록 (findings) — v0.3 (2026-12-11 09:30, 2차 블라인드 재조사·보강 반영)

- 출처: 트랙 보고서 `reports/T-S1.md`, `T-C1.md`~`T-C5.md`(기준 커밋 00583c3). 교차 검증 `reports/V1-astra.md`(FAIL: 정정 필요), `reports/V2-opus.md`(PARTIAL). 두 검증의 지적은 main이 원문으로 다시 확인했다.
- F 번호 대응: 보고서의 `F-T-C1-xx`·`F-T-C3-xx`는 이 문서에서 `F-C1-xx`·`F-C3-xx`로 줄여 쓴다.
- 담당자 배분: [assignments.md](assignments.md)
- 영향: **차단** = 개발 재개 차단, **필수** = 제출 필수, **후** = 제출 후. 판정: 확정 / 기각 / 보류.

## 0. 12/11 오전 결정 순서 (두 검증자 공통 제안)

1. **G16** 미검수 자동 생성 계획의 조리 시작 (안전) — G3·G4의 전제
2. **G3** 안전 최소 시간 값·기산 작업 (안전)
3. **G4** 기준 인분
4. **G2** 단계 제목·상세·분량
5. **G5** 메뉴 인식 3건
6. **G6** 단일 출처(D-0) · **G7** 버전·이벤트 층
7. **G1** OpenAPI 재생성 (위 결정 반영 뒤)

## 0-1. 2차 조사 대조 (블라인드 재조사)

1차 결과를 보지 않은 다른 워커가 원문만으로 다시 조사했다(`reports/R2-*.md`). **차단 쟁점 6개 모두 1차 결론과 일치**했고, 아래 사실이 새로 확인됐다(main 원문 확인).

| G | 블라인드 결과 | 새로 확인한 사실 |
|---|---|---|
| G16 | 일치 (astra) | 가라아게 대표 시연 계획은 **DB 미등록 외부 원문**에서 자동 생성한 것(`ext-b474ad2f3d840b82`, db_registered=false). D1·D4는 verified 레시피만 허용 |
| G3 | 일치 (astra) | 최소 시간 값을 올리는 것만으로는 안 된다: `validator.py:85`가 자동 생성 정책의 0이 아닌 `min_elapsed_sec`를 `GENERATED_POLICY_MISMATCH`로 거부. Planning 생성·Cooking 검증을 함께 바꿔야 한다 |
| G4 | 일치 (astra) | CSV 출처: 식품안전나라 1,150·농정원 537·TheMealDB 790·한식진흥원 223. **가라아게와 맞는 CSV 키 0개**. 12/5 기록 DB는 imported 1,675·기준 인분 0 |
| G2 | 일치 (opus) | 단계별 재료 참조 필드는 어느 명세에도 없다 |
| G5 | 일치 (opus) | 메뉴명 검색은 SQL `strpos` 부분 일치(catalog.py). 앱에서 외부 웹 검색이 일어나는 곳은 `POST /v1/menu-plans`뿐 |
| G1 | 일치 (opus) | 커밋된 openapi.json과 생성본을 비교하는 테스트가 없다. 이미지에 openapi.json 없음 |

**합격 테스트 후보**(D6 대응, `reports/R2-r2-c2-sonnet-2.md` 4·5절): 쟁점별 재사용 가능한 테스트와 새로 필요한 테스트, D-001로 바뀌어야 할 테스트 목록, TC-19 대체안 5개 항목.

## 0-2. 안지성 LangGraph 설계 설명서 v1.1 대조 (12/11 수령, main 검토)

자료: `sources/50_team_delivery/agent_graph_안지성/LangGraph_설계_설명서_v1.1.md`(이하 LG). 문서 스스로 "논리 설계이며 코드 감사가 아니다"(LG:298)라고 밝힌다. D5보다 최신의 Agent 설계 진술로 참고한다.

| G | LG 내용 | findings와의 관계 |
|---|---|---|
| G3 / D-001 | Cooking에 `사용자 추가 질문·측정 요청`(LG:195·212), "완료에 필요한 … 측정값"(LG:208), 중심온도 입력 검증 보고(LG:271) | **D-001 반영 필요**: 측정 요청을 "직접 확인 요청"으로. LG:208 "가열 단계의 안전 하한은 별도 검증"은 G3에서 최소 시간을 가열 작업에 두는 선택지와 같은 방향 |
| G16 | Cooking은 READY + Backend 실행 계약 + 사용자 시작 확인만 받는다(LG:237). 웹 레시피 원문 검증 성공은 READY를 보장하지 않는다(LG:114) | 미검수 자동 생성 계획의 시작 허용 여부는 **말하지 않는다**. G16 결정 여전히 필요 |
| G5 | 동일 메뉴가 없고 "웹 탐색이 허용된 경우에만" 외부 탐색(LG:62·93·109) | 허용 조건의 주체(요청 필드·플래그)는 정하지 않음. 코드 기본값 `allow_external=True`와 연동 계약의 `allow_external=False` 차이는 G5 그대로 |
| G4 | `기준 인분 존재` → 없으면 사용자 확인 또는 제한 사유, 미확인이면 부족 상태로 계획 계속(LG:149–152) | 코드(원본 → 사용자 확인 → LIMITED)와 **일치** |
| G8 | 영속 상태는 PostgreSQL/pgvector(LG:252) | 실제 세션 상태는 SQLite `records`. **G8과 충돌**(문서 수정 필요) |
| G9 / G15 | 조리 중 전체 일정 재계산 없음, 경과 시간 안내 중심(LG:173·240·259) | v5와 **일치**. D1·D2·D3·D6의 재계산·경과 시간 문구를 고치는 근거 |
| G2 | "단계별 원카드 데이터 구성"(LG:139)만 있고 카드 필드(제목·설명·분량)는 정의 없음 | G2 결정 대기 그대로 |
| G7 | 작업 상태·계획 판정·사진 결과·세션 상태는 별개 개념(LG:257) | G7 대응표 작성에 그대로 쓸 수 있음 |
| 기타 | 가전: 상태 조회 ThinQ 실제, 설정 전송 Mock, 사용자 승인 뒤에만(LG:183·239) | v5와 일치. 코드는 S08 안내만(G10·F-C4-07) |

LG의 노드 ↔ 실제 코드 대응과 "코드에서 확인할 점" 9개 답은 [`reports/LG-mapping.md`](reports/LG-mapping.md)(워커 3명 독립 조사 + 리뷰 2명). 새로 드러난 것: **가전 작업과 조리 중 사진 확인은 앱 세션에서 동작하지 않는다**(G10·G12), 자동 생성 계획에서 서버 최소 시간이 걸리지 않는다(G3).

## A. 개발 재개 차단

| G | 쟁점 | 관련 F | 사실 (검증 반영) | 선택지·추천 | 결정 종류 | 판정 |
|---|---|---|---|---|---|---|
| G16 | **미검수 자동 생성 계획으로 조리 시작** | F-S1-13 | v5:633은 "검증되지 않은 자동 생성 계획의 무조건 실행"을 제외. 코드의 자동 생성 계획은 `verified:False, human_reviewed:False`(autogen.py:321)인데 READY면 시작 가능(CS:216–219). D4:165·169는 imported의 개인화·일정 생성·인분 임의 채움 금지. **대표 시연 가라아게가 이 경로**(통합 보고서 58·63) | ① 시연 메뉴만 허용(플래그·표시 문구) ② 검수된 레시피만 ③ 현행 유지. v5는 "무조건" 실행만 제외하므로 ①이 가능한 해석 | **안전·개별** | 확정(V1·V2) |
| G3 | **B2 D-001·D-002 적용과 안전 최소 시간** | F-C1-02·03·04, F-C2-21, F-C4-02·14, F-C5-1, F-S1-31·보완절 | 실행 경로가 안전 단계에서 측정을 요구(autogen.py:306·312, validator.py:194–202, agent_cooking.py:172–184). **저장 JSON Schema에는 measurement 필드가 없다**(추가 필드 금지, cooking-event/response.schema.json) — v0.1의 "Schema에도 남음"은 **기각**. 자동 생성 정책 `min_elapsed_sec`=0(autogen.py:415), 검사는 **해당 작업 자신의 started_at부터**(engine.py:206). 75℃·60초(safety_rules.json:7)는 측정 유지값. D3 `safety_check.method`에 사용자 확인 없음(API:93). `MEASURE`가 재촬영 초과·연장 한도에도 쓰임(API:205·217·312). 앱은 `SAFETY_MINIMUM_UNMET` 전용 안내 없음(F-C4-14) | 결정할 것: (a) 최소 시간을 **가열 작업**에 둘지 **SAFETY 확인 작업**에 둘지(확인 작업은 가열 뒤 시작하므로 가열 시간을 세지 못함) (b) 값 (c) `MEASURE`는 값 유지·의미를 "직접 확인"으로(T-S1) (d) D3 EVT-13 삭제, `task_completed + safety_confirmed` 정의 | **안전·개별** | 확정 |
| G4 | **B3 기준 인분** | T-S1 B3, F-C1-05·06, F-C2-19, F-C3-10·11·12, F-C4-03, F-C5-3 | 코드: 원본→사용자 입력→결측 LIMITED, 출처 SOURCE/USER_CONFIRMED/UNKNOWN(autogen.py:195–203·322). D3·OpenAPI에 `base_servings` 없음. **입력 범위가 셋**: 화면 1·2·3·4·6, HTTP 정수 1–20, Agent Decimal. 김주원 CSV 2,700행은 빈 값 없으나 **출처가 원본 600·추정 236·기본값 1,864** → 그대로 DB에 넣으면 SOURCE로 표시됨. 운영 카탈로그와 **키 대응 후보는 있다**(CSV:1159 MF-8 ↔ MF-8-v1, 원천 ID 8) — v0.1의 "이을 키 없음"은 **기각**, 전체 매핑은 미확인. D4:165·169(imported는 인분 임의 채움 금지)와 사용자 입력 환산이 직접 충돌 | 원본 우선 + 결측만 사용자 확인 + 출처 기록. 추가로 정할 것: imported 레시피에서 사용자 입력 환산을 허용할지(D4:169 수정 여부), 입력 범위 하나로 통일, CSV는 원본 600건만 DB 보완 후보 | 한부용 결정 | 확정 |
| G2 | **B1 단계 제목·상세·분량** | T-S1 B1, F-C1-01, F-C2-18, F-C4-01 | 요구는 D1:46·56에 있으나 **필드 정의**가 없다. **label이 두 가지**: Planning `CookingTask.label`은 작업 분류값이고 정책이 사용(autogen.py:415 `label=='SAFETY'`), Session `tasks[].label`은 instruction 복사(agent_cooking.py:71). 분량은 처음 쓰는 재료만 instruction 뒤에 덧붙음(autogen.py:245–249). 앱은 Session label을 카드·음성에 씀 | ① Planning에 `title`·단계별 `ingredients[{name,amount_text}]` 신규, Backend가 같은 task ID로 투영, Session `label`은 호환용 유지(T-C1·C2·C4) ② Backend가 기존 데이터로 조합(T-S1). Planning label은 제목으로 재사용 금지. 합격: 같은 재료 재사용·분량 미상 단계에서 총량 중복 표시 없음 | 한부용 결정 | 확정 |
| G5 | **B4 메뉴 인식 3건** | F-C1-07~10, F-C2-12·16·17, F-C4-04·05, F-C5-4·7 | `run_menu_request`(#138)는 Backend 호출 0건. **기본값이 `allow_external=True`**(menu_flow.py:60). 메뉴명=카탈로그 부분 일치, 자연어=TEXT 후보, 요리 사진=이름만 받고 앱 재검색. D3에 `recognitions/text`·`menu-plans` 없음. compose에 `TEXT_RECOGNITION_ENABLED`·`AGENT_MENU_PLANNING` 없음 → 코드 기본값으로는 503(config.py), 실제 dev 주입은 미확인. `menu-plans` 요청은 기본 `allow_external=true`, 결과 `executable=false`(F-C2-17). 알레르기·조건 탈락 분기의 사유 매핑 차이(F-C1-10) | 안1: 기존 동기 TEXT에 `decision`·`menu`·`decision_reason` 추가, 사진은 기존 Celery Job 확장, 호출부에서 `allow_external=False` **명시**. 미등록 단일 메뉴(EXTERNAL_SEARCH_DISABLED)에만 미리보기 제안, 알레르기·제외 조건에는 웹 제안 금지(RC:93–96). 3건 제출 포함 여부와 dev 플래그 결정 | 한부용 결정 + 인프라 확인 | 확정 |
| G6 | **단일 출처(D-0)** — 명세 정본은 Notion(원래 기준, D-003 확인). **타입 기준(OpenAPI·schemas·계약서)은 결정 대기** | F-S1-09·25·26, F-C5-9 | API:12(타입→OpenAPI 생성, 충돌 시 계약 먼저 수정), D5:33(`app.schemas.contracts`), agent-backend-handoff.md:3(그 문서와 충돌할 때 소스·Schema 우선)이 정본의 역할·우선순위를 서로 다르게 적는다. Agent 쪽에서 D5 v2.3을 본 진술은 확인 안 됨 | D-0에서 편집 원본, 경계별 타입, 생성 산출물, 충돌 시 처리 순서를 지정(명세 정본은 Notion으로 확정(D-003). 남은 것: 타입 기준과 생성 OpenAPI). 판·링크 정비(F-S1-26, F-C5-9)는 별도 | 한부용 결정 | 확정 |
| G7 | **버전·이벤트 층 정의** | F-S1-02·06·08, F-C1-11, F-C2-27 | `plan_version` **의미가 다름**: D4는 계획 버전(기본 1)+별도 state_version, D3는 상태 버전(생성 시 0), 코드는 세션·Agent 두 버전(agent_cooking.py:5–6). 이벤트 이름은 API(EVT)와 CS에서 일부만 같음. 진입점 목록은 AGENT·D5·코드가 모두 다름 | 관찰된 대응표는 main이 작성 가능. 버전 의미·초기값은 결정 필요. EVT-10·11(보류·해제)은 G12, EVT-13은 G3에서 개별 결정 | 한부용 결정(v0.1의 자동 추천은 **기각**) | 확정 |
| G1 | **openapi.json이 코드보다 뒤처짐** | F-S1-07, F-C2-28, F-C4-15, F-C5-5 | 라우터 7개 경로 누락(main.py:279·286·423·524·529·534·619). `Complete`에 `safety_confirmed`·`measurement` 없음, 세션 생성은 구 `CreateSession` 참조, `base_servings`·`auto_generate`·`guide_mode` 없음 | **G2~G5 결정과 D-001 반영 뒤** 라우터에서 재생성하고 CI 차이 검사 추가. 지금 재생성하면 없앨 측정 필드가 계약에 박힌다 | 절차만 자동 추천 | 확정 |

## B. DB 명세(D4)와 실제 저장

| G | 쟁점 | 관련 F | 사실 요약 | 추천안 | 영향 |
|---|---|---|---|---|---|
| G8 | D4 PostgreSQL 16표 ↔ 실제 SQLite `records` JSON (D4:11 세션당 레시피 1개는 D3 API:116 recipe_ids 1~2와도 충돌) | F-S1-01·03·04, F-C3-01~03·05~09, F-C5-2 | 세션·작업·작업 결과·동의·추천을 SQLite `records`(kind별 JSON)에 저장(#4부터, #13이 PostgreSQL 전환을 후속으로 남김). PostgreSQL은 사용자·가전·레시피·메뉴요청 DDL. 볼륨 `records:/data`. D4는 세션당 레시피 1개, 코드는 최대 2개 | **제출 전 이전 비추천**. D4에 현재 저장 구조를 "알려진 차이"로 명시하고 운영 정본 이전은 제출 후. 게스트 토큰 만료 후 이력 재접근 기대를 정할 것 | 필수(문서화), 후(이전) |

## C. 제출 필수 (차단 아님)

| G | 쟁점 | 관련 F | 요약 |
|---|---|---|---|
| G9 | v5 제외 기능이 명세에 남음: 전체 일정 재계산 | F-S1-11, F-C2-23 | v5:424·629 제외 ↔ D1·D2·D3·D6 잔존. 3.3 규칙상 삭제 추천(제거는 한부용 확인) |
| G10 | 명세에만 있는 API 10개 | F-C2-02~09, F-C4-07·08·10·13 | appliance-candidates, 가전 삭제·상태, preference-options, me/preferences(GET·PUT·recipes), sessions/{}/videos(코드는 reference-video), final-photo, utterances. 제출 포함 여부를 하나씩 결정 |
| G11 | 코드에만 있는 API(나머지는 G5·G17·D에 있음) + 음성 | F-C2-01·14, F-S1-23, F-C4-11 | questions·voice-intent(=utterances 분리), cooking-speech, guest-tokens, catalog/appliances. D3에 반영 |
| G12 | 조리 사진·안전 보류 | F-C2-22·24, F-C4-12, F-S1-05 | 상세 Agent 세션은 서버가 사진을 거절하는데 화면은 촬영을 연다. `SAFETY_HOLD`·위험 신고 경로 미구현. **안전·개별 결정** |
| G13 | 오류 코드·멱등·동의 (F-C4-14는 G3 소비자 작업으로 교차 참조) | F-C2-25·29, F-C4-14, F-S1-30 | D3 오류 표와 코드 차이, 409 사유가 앱에서 사라짐, 일부 POST 멱등 키 없음 |
| G14 | dev 플래그 | F-C5-4·6, F-C2-29 | compose.ec2.yaml에 `AGENT_MODULE`·`TEXT_RECOGNITION_ENABLED`·`AGENT_MENU_PLANNING`·링크 플래그 없음 → 기본 fixture·503 추정. **한부용(인프라) 확인 대상** |
| G15 | 화면 규칙 상충 | F-S1-12·17·18·19·20 | 경과 시간 표시(v5 표시 ↔ D1·D2 미표시), 재촬영 한도(2 ↔ 3), 사진 보존(7일 ↔ 처리 후 삭제), preferences 키, 가전 enum |
| G17 | 작업 폴링·완료 요약·추천 | F-C2-13·20·26, F-C4-09·13·16, F-C1-12 | 소비자 계약(폴링 간격·한도, 완료 요약 필드, 추천 세트) 문서화 |
| G18 | **Android 3기능 범위**(김아현 "실기기 확인 대기") | R2 F-C1-102~105 | 유튜브 공유 수신은 v5·D1 포함이나 **웹(PWA) share_target만 있고 APK에는 공유 수신 intent 없음**. 원쿡 호출어는 D1·D2에서 "기술 검증 후"(미정), 웹만 구현. **손동작 인식은 v5·D1·D2·D6 어디에도 근거 없음**(폼보드에만 있음), 웹만 구현 → 공유 수신 경로(PWA로 시연할지 APK에 추가할지)와 호출어·손동작의 제출 포함 여부 결정 — 김아현|
| G19 | **폼보드를 기준으로 쓸지** | R2 F-C1-101·106·108 | 폼보드 V1·V2(12/8·9)는 v5보다 입력 범위가 좁고, V3·V4는 넓어졌지만 손짓·완료 후 공유·플레이팅 팁 등 v5에 없는 것을 추가. 화면 코드는 v7 시안 기반(#68) → v5 → D1 → D2를 기준으로 두고, 폼보드는 시연·발표 자료로 쓰는 안 — 한부용 결정|

## D. 제출 후·범위 결정

- B5 로그인(F-S1 B5, F-C2-10, F-C4-06, F-C5 B5): **차단 아님**. 소셜 로그인(#114 준비 중 안내)은 범위 결정. 게스트 발급·만료·동의 복구는 제출 인증 계약으로 D3에 추가. T-C2의 "만료 게스트 허용"은 **기각**(guests.py:29–37이 만료를 거름, main.py:139–147 401).
- F-S1-10, 14, 15, 21, 22, 24, 27, 28, 29, F-C2-11·15, F-C3-04: 문구 정리·범위 결정.

## E. PR 정리 (T-C5)

- #129·#130: #134(825fb0f)에 흡수. 닫기 전 두 PR head가 통합 기준(4d53d1c, 6c84613) 이후 바뀌었는지 확인. #129의 2개 파일(`test_contract.py`, `generated-planning-cooking-draft.md`)만 필요 여부 확인.
- #74·#90: 옛 문서 PR, 담당자 판단으로 종료 또는 보관.

## F. 작업 문서 정정 (main 처리, 완료)

- D-001 근거 줄: D2:103 → **D2:101**, D3:261 → **API:259** (T-S1·T-C4·T-C5 공통 지적) — `decisions.md` 수정함.
- D-001 Flutter 대상에 `frontend/assets/prototype_v7/navigation.js:226` 추가(T-C5) — 수정함.
- `recognition-integration-contract.md`는 모노레포 `docs/contracts/`가 아니라 `docs/evidence/recognition/final/`에 있다(T-C2).
- "김주원은 PR 없음" → 작업 명세 1장 정정함("Requested by 주원" PR 5건, T-C5).
- D-002 최소 시간 검사 위치 `engine.py:22` → `engine.py:206`(22행은 메시지), v5 근거 399행 → 397행(로컬 사본 399), CS 대상에 231행 추가, 작업 명세 B5의 D3 327행 → 325행 — 수정함(V1·V2).
