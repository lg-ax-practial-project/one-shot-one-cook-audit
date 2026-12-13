# 파트 명세: Backend API·세션·DB

- 담당: 김민 (`alsdldhkdwk3-commits`)
- 상태: **12/13 구현·검증 현황 갱신. 코드 main ea98a354(#154) 기준. PostgreSQL 실제 전환과 DEV 화면 검증은 아래 현황 참조.**
- 이전 제출 기록: **제출 완료 (12/12, 단톡 — audit push 403으로 한부용이 기록, 김민 로컬 커밋 `a5d8f2f`) · 명세 v0.5에 반영(D-007·D-008)**. 올린 내용이 임시 개발 명세서에 반영되면 `audit/decisions.md`에 기록된다(D-005).
- 코드 범위(`one-shot-one-cook`): `backend/app/**`, `backend/migrations/**`, `backend/openapi.json`

## 확정된 기준 (결정표)

- D-003·D-004: 진행 중 개발 기준은 [임시 개발 명세서](../specs/README.md)(최종 아님)와 [결정표](../../audit/decisions.md), 공식본은 팀 Notion `개발 명세서`. 이 문서는 내 할 일·의견 기록용이다.
- D-001·D-002: `app/schemas/contracts.py`, `app/services/agent_cooking.py` 측정 분기 제거, `safety_confirmed` 유지

## 12/13 현재 현황

| 항목 | 구현·검증 결과 | 남은 일 |
|---|---|---|
| 인분·카레 검색 | #153 변경은 #158 통합으로 반영. Planning이 중첩 원본 인분 근거를 읽도록 후속 반영 | DEV 앱의 인분 변경 표시 확인 |
| G2 조리 카드 | #156 변경은 #158에 통합. 같은 task_id로 title·ingredients 전달, 기존 label은 설명. 예전 세션 title=null·ingredients=[] | DEV 화면 표시 확인 |
| D-001·D-002 | #155와 Backend 변경이 #158에 통합. 사용자 익힘 확인 없이 완료 거절, 확인 후 완료하는 로컬 흐름 통과 | DEV 실제 조리 흐름 확인 |
| G5 인식 | TEXT의 decision·menu·decision_reason, 사진 작업의 판정·후보 전달. 후보마다 recipe_version 포함 | 서로 다른 버전 2·7을 Recognition→Backend로 보존하는 로컬 시험 통과(모의 제공자). 실제 DEV 사진 시험은 별도 |
| G1 OpenAPI | #158에서 생성 파일 갱신. 코드 라우터와 비교 확인 | DEV 노출 계약 확인 |
| G8 PostgreSQL | #154 main 병합·DEV 배포 성공, /ready 통과. 현재 기본값은 SQLite | 한부용과 전환 시간·권한·백업·마이그레이션·API/워커 설정 조율 후 실제 전환 |

검증 근거(김민, 12/13): 최신 main과 #154를 합친 로컬 SQLite 전체 테스트 1,134 passed / 4 skipped / 3 xfailed. 같은 코드의 시험 전용 PostgreSQL 16에서 Backend 테스트 101 passed. 이전 재실행·충돌 롤백·사용자 분리 포함. 자동 테스트는 외부 AI 모의 응답을 사용했다. 12/12 실제 OpenAI 글·사진 인식과 Gemini 음성 검증 결과는 #154 및 #156 설명에 기록돼 있다. 배포 성공은 GitHub deploy/dev 상태 및 /ready 결과로 확인했으며, 전체 DEV 화면 동작 확인과 구별한다.

코드 근거: [통합 #158](https://github.com/lg-ax-practial-project/one-shot-one-cook/pull/158), [저장소 전환 #154](https://github.com/lg-ax-practial-project/one-shot-one-cook/pull/154). #153·#155·#156은 통합 후 닫혔다.

### 참고 자료 (12/11 한부용, 코드 저장소 PR·팀 기록에서 확인)

김민이 12/9~12/10에 이미 한 작업 중 아래 결정과 관련된 것. 의견을 쓸 때 참고하고, 틀린 내용이 있으면 고쳐 준다.

| PR (병합일) | 내용 | 관련 |
|---|---|---|
| #137 (12/10) | Planning 검증 실패 후 재시도 개선. **치킨 가라아게 `maff-chicken-karaage-v1` 2인분**을 실제 OpenAI `gpt-4.1-mini`로 단독 2회 READY, FastAPI → Redis → Celery 1회 READY, 같은 세션 `/start` 200. dev 화면·조리 완료는 미검증 | 대표 가라아게 레시피 선택(안지성 2절 2-1), G16 |
| #139 (12/10) | 상세 Planning에서 검수 표시된 amount·unit을 우선 적용, 기존 레시피는 원문 수량 해석. MF-8-v2 1~4인분 READY | G4 기준 인분·분량 |
| #127 (12/10) | 사용자 가전 모델 등록·조회 API | G10 가전 API, G11 코드에만 있는 API |
| #126 (12/9) | 맞춤 계획 503 오류 해결, dev 배포(`gpt-4.1-mini`) | G17 작업 폴링 |

- 팀 기록(12/8): 영상 분석·조리 중 음성은 Gemini, 나머지는 OpenAI로 정리. 12/10 조리 시작 검증용 `AGENT_COOKING_ENABLED` 켜기로 함(#141).
- 확인 필요: #137의 READY는 `maff-chicken-karaage-v1`(공유 DB, 검수 표시 `imported`) 기준이다. audit이 적은 다른 후보 `ext-b474ad2f3d840b82`와 어느 쪽을 시연에 쓸지 의견을 4절에 적어 준다.

## 12/11 내가 할 일 (모든 팀원 같은 형식)

순서대로 하고, (12/11 당시 절차. 12/12부터는 PR 없이 `git pull` 후 main에 바로 push한다.) 결과와 의견을 이 문서에 적어 PR로 올린다(브랜치 `spec/backend-1211`, 한부용이 검토·머지). git이 어려우면 단톡으로 한부용에게 보내면 한부용이 기록한다. **마감: 12/12 11:00** — WIP push, 실행 결과, 결정 의견 모두(12/12 15:00 1차 리허설 전) (전체 일정은 [assignments](../../audit/assignments.md)).

### 1. 작업 중인 코드 올리기 (WIP 브랜치)

- 로컬에만 있는 작업을 `one-shot-one-cook` 저장소에 브랜치 `wip/min-<주제>`로 push한다. **main에 merge하지 않는다.** PR을 열 필요도 없다.
- 브랜치가 없으면 "없음"이라고 적는다.

> **내 WIP 브랜치**:
> - 브랜치 이름: 없음 (제출할 WIP 없음)
> - 담긴 작업 한 줄: -

### 2. 코드 실행 확인

audit은 코드를 실행하지 않고 읽기만 했다. 아래를 **main(00583c3)과 내 WIP 브랜치**에서 실행해 결과를 적는다. 접속 정보·키·IP는 적지 않는다.

| # | 실행 | 확인할 것 | main 결과 | WIP 결과 |
|---|---|---|---|---|
| 1 | `backend\test.cmd` (= compose api 컨테이너에서 `pytest tests/test_contract.py`) | 계약 테스트 통과 여부 | 통과 53건 (00583c3·최신 main `c7ab52e` 둘 다) | WIP 없음 |
| 2 | `cd backend; docker compose -f compose.yaml exec -T api python -m pytest -q tests/test_agent_cooking.py` | Agent 세션 테스트 통과 여부 | 통과 6건 (00583c3·`c7ab52e` 둘 다). audit 추가 확인 1건도 통과 | WIP 없음 |
| 3 | Agent 조리 세션에 `appliance_approved` 이벤트 전송 | HTTP 이벤트 타입에 없어 **입력 검증에서 422 `INVALID_INPUT`**으로 막히는지(`contracts.py:291-311`). 타입에 있는 다른 이벤트는 서비스에서 `EVENT_NOT_SUPPORTED`(`sessions.py:197`)인지 구분(G10) | 422 `INVALID_INPUT` | WIP 없음 |
| 4 | Agent 조리 세션에 조리 사진 업로드 | `PHOTO_CHECK_UNAVAILABLE`로 거절되는지(G12) | 409 `PHOTO_CHECK_UNAVAILABLE`. 거절 뒤 세션 상태·버전 변화 없음 | WIP 없음 |
| 5 | 실행 서버 `/openapi.json`을 받아 커밋된 `backend/openapi.json`과 diff | 누락 경로·필드 목록이 audit 결과(경로 7개)와 같은지(G1) | `/openapi.json` 200. 저장된 `openapi.json`에서 경로 7개와 일부 요청·응답 필드 누락 확인 | WIP 없음 |
| 6 | dev DB 조회: 레시피 중 `base_servings` 있는 건수, 가전 요구 단계가 있는 레시피 수 | G4·G10 실제 데이터 규모(값만 기록, 접속 정보는 적지 않음) | 미검증 | WIP 없음 |

- 실행 환경(김민): 로컬 Python 3.12, 시험용 Agent, 임시 SQLite. compose 컨테이너가 아니라 로컬에서 같은 테스트를 실행했다.
- 검증하지 못한 것: 로컬 Docker Compose, 외부 AI 실호출, dev DB의 기준 인분·가전 요구 레시피 건수(6번), 실기기.

### 3. 결정 의견 (내 담당)

#### G1. openapi.json이 코드보다 뒤처짐(경로 7개·필드 누락)

- 선택지: G2~G5·D-001 반영 뒤 라우터에서 재생성 + CI 차이 검사
- audit 추천: 절차 동의 여부만
- 담당: 김민. 이 문서에 올린 내용대로 명세에 반영한다
- 자세히: [findings](../../audit/findings.md)

> **내 의견** (김민)
> - 고른 안: D-001과 관련 API 계약을 반영한 뒤 재생성하고, CI에서 생성본과 저장본의 차이를 검사한다.
> - 이유: 제거 예정인 측정 필드 때문에 프론트가 연동을 두 번 수정하는 일을 줄이려는 목적.
> - 우려·추가로 필요한 정보: -

#### G8. D4 PostgreSQL 16표 ↔ 실제 SQLite `records`

- 선택지: 제출 전 이전 안 함, D4에 '알려진 차이' 명시, 이전은 제출 후
- audit 추천: 좌측
- 담당: 김민. 이 문서에 올린 내용대로 명세에 반영한다
- 자세히: [findings](../../audit/findings.md)

> **내 의견** (김민)
> - 고른 안: 제출 전에는 SQLite를 유지하고 현행 저장 구조를 D4에 명시한다. PostgreSQL 이전은 제출 후로 미룬다.
> - 이유: 남은 시간은 재접속·이력 조회 검증에 쓴다.
> - 우려·추가로 필요한 정보: -
> - **12/12 변경** (단톡 제출, 한부용 기록): PostgreSQL 단일화로 바꾼다. 향후 회원가입·로그인과 데이터 관리를 고려했고, 로컬에서 단일화 구현·테스트를 마쳤다(PR #154 로컬 검증·CI 통과). 실제 DB 이전과 dev 서버 적용은 한부용과 일정을 맞춘다.

#### G10. 명세에만 있는 API 10개 + **가전 작업이 앱 세션에서 진행 불가**

- 선택지: ① 가전 흐름 제출 포함(Backend 이벤트 전달 + 화면) ② 제외하고 v5·명세 문구 정리
- audit 추천: 결정 필요(작업량 고려)
- 담당: 공동: 김민(API·이벤트 전달)·김아현(가전 화면)·한부용(Cooking 가전 처리), 다르면 안지성 조율. API 쪽은 이 문서에 올린 내용대로 반영한다
- 자세히: [findings](../../audit/findings.md)

> **내 의견** (김민)
> - 고른 안: 이번 제출은 가전 등록·조회와 모델별 설정 안내까지. 승인·모의 전송은 후속으로 미룬다. 참고 영상은 현재 `GET /v1/reference-video`를 D3에 적고, 나머지 명세 전용 API는 제출 포함 여부를 항목별로 표시한다.
> - 이유: (원문에 별도 이유 없음)
> - 우려·추가로 필요한 정보: -

#### G11. 코드에만 있는 API + 음성

- 선택지: 명세에 추가 또는 코드 제거
- audit 추천: 명세에 추가
- 담당: 김민. 이 문서에 올린 내용대로 명세에 반영한다
- 자세히: [findings](../../audit/findings.md)

> **내 의견** (김민)
> - 고른 안: 실제 사용하는 API의 경로·요청·응답·오류를 D3에 추가하고, 이번 제출에서 사용하는 범위를 표시한다.
> - 이유: (원문에 별도 이유 없음)
> - 우려·추가로 필요한 정보: -

#### G13. 오류 코드·멱등·동의

- 선택지: 코드 기준으로 명세 정리
- audit 추천: 코드 기준
- 담당: 김민. 이 문서에 올린 내용대로 명세에 반영한다
- 자세히: [findings](../../audit/findings.md)

> **내 의견** (김민)
> - 고른 안: 현재 API 동작을 기준으로 오류별 앱 대응, `Idempotency-Key`가 필요한 요청, 사진 처리·이력 저장에 필요한 동의를 D3에 명시한다. 확정된 안전 변경은 결정표를 따른다.
> - 이유: (원문에 별도 이유 없음)
> - 우려·추가로 필요한 정보: -

#### G17. 작업 폴링·완료 요약·추천 소비 계약

- 선택지: 코드 기준 명세화
- audit 추천: 코드 기준
- 담당: 김민. 이 문서에 올린 내용대로 명세에 반영한다
- 자세히: [findings](../../audit/findings.md)

> **내 의견** (김민)
> - 고른 안: 작업 상태 조회·재조회, 완료 응답, 추천 더보기는 현행 동작을 D3에 기록한다.
> - 이유: (원문에 별도 이유 없음)
> - 우려·추가로 필요한 정보: 완료 요약에 빠진 필드는 김아현과 합의한다.

#### G2 (Backend 투영). Planning이 만든 단계 제목·분량을 같은 task ID로 Session에 옮기는 일

> **내 의견** (김민)
> - 고른 안: Planning이 만든 제목·설명·단계별 재료와 분량을 같은 `task_id`로 전달하고 기존 `label`은 유지한다. 근거 없는 분량은 추정하지 않는다.
> - 이유: (원문에 별도 이유 없음)
> - 우려·추가로 필요한 정보: 필드명·자료형·누락 표시는 안지성·김아현과 합의한다.

#### G4 (생성 요청). 새 세션 생성 시 `base_servings` 전달(지금은 `auto_generate`일 때만, `contracts.py:62-69`)

> **내 의견** (김민)
> - 고른 안: 기준 인분은 상세 계획 생성 때만 받는다. DB 원본값을 우선하고, 없으면 사용자에게 확인해 출처를 기록한다. 확인할 수 없으면 원본 분량을 유지한다.
> - 이유: (원문에 별도 이유 없음)
> - 우려·추가로 필요한 정보: 입력 범위는 김주원·김아현과 합의한다.

#### G5 (HTTP 응답). Agent `run_menu_request`는 `decision`을 반환하지만 HTTP TEXT 응답엔 없음 — 노출 방식

> **내 의견** (김민)
> - 고른 안: 기존 TEXT 응답에 `decision`·`menu`·`decision_reason`을 추가하고, 완성 음식 사진은 기존 작업 결과에 판정과 후보를 담는다. DB를 먼저 조회하고 외부 검색은 명시적으로 허용된 경우에만 한다. 알레르기·제외 조건으로 탈락한 경우에는 웹 검색을 제안하지 않는다.
> - 이유: (원문에 별도 이유 없음)
> - 우려·추가로 필요한 정보: 외부 검색의 비동기 처리 여부는 안지성과 합의한다.

#### G7 (버전). `plan_version`·`task_revision` 의미와 초기값

> **내 의견** (김민)
> - 고른 안: 외부 세션 `plan_version`은 0부터 시작하는 현행 동작을 유지한다.
> - 이유: (원문에 별도 이유 없음)
> - 우려·추가로 필요한 정보: 내부 Cooking 버전과 `task_revision`의 초기값·갱신 조건은 한부용과 확인해 D3·D4에 명시한다.

#### G12 (사진 거절). Agent 세션 사진 `PHOTO_CHECK_UNAVAILABLE` 유지 또는 연결

> **내 의견** (김민)
> - 고른 안: 이번 제출에서는 Agent 조리 세션의 409 `PHOTO_CHECK_UNAVAILABLE` 응답을 유지하고, 해당 세션에서만 사진 버튼을 숨기는 방향을 제안한다. 담당자 제출 전에는 구현을 보류한다.
> - 이유: (원문에 별도 이유 없음)
> - 우려·추가로 필요한 정보: 김아현은 사진 기능 연결 의견을 제출했다. 이번 시연에서 Agent 조리 세션에서만 버튼을 숨기고 사진 없이 진행하는 안내를 둘 수 있을지 김아현·한부용과 먼저 맞추고 싶다. 어떤 세션에서 버튼을 숨길지 구분하는 기준도 확인 필요.

### 4. 다른 파트 항목 의견 (선택)

다른 사람 담당 G에 의견이 있으면 G 번호와 함께 적는다.

> - G?:

### 5. 제출

1. 위 칸을 채운다.
2. `git pull` 후 main에 바로 커밋·push한다(12/12부터 PR 필요 없음). AI로 작업했다면 handoff도 함께 올린다.
3. 한부용이 올린 내용을 임시 개발 명세서에 반영해 `audit/decisions.md`에 기록한다(D-005). 다른 파트와 다르면 팀장 안지성이 조율한다.

- 코드 작업 목록이 채워져 개발을 시작할 때: 이 세션에서 handoff를 쓰고, 코드 저장소에서 **새 개발 세션**을 연다(AGENTS.md 1-7, 에이전트가 시작 프롬프트를 준다).
- 언제든: 막히거나 다른 사람이 정해야 할 것이 생기면 Issue(결정 요청·전달 사항)와 단톡 메시지 초안을 에이전트에게 쓰게 하고, 확인 후 올린다(AGENTS.md 1-5)

## LangGraph 대조에서 나온 내 항목 (12/11, 근거: [LG-mapping](../../audit/reports/LG-mapping.md))

- **G10**: Agent 조리 세션이 `task_completed`만 받는다(`sessions.py:196-197`). 가전 승인·`appliance_started`가 Agent에 닿지 않아 **가전 작업은 앱에서 시작 불가**. 가전 흐름을 제출 범위에 넣으면 이벤트 전달 필요.
- **G12**: Agent 조리 세션이 사진을 `PHOTO_CHECK_UNAVAILABLE`로 거절(`sessions.py:140-141`).
- **G4**: `replan`은 인분·취향만 받아 기준 인분을 나중에 보완할 수 없다(`sessions.py:106-123`).
- **G1·G2 관련**: 세션 생성 입력에 `recipe_version` 없음(`contracts.py:36-62`).
- 참고: Backend는 한 번에 한 작업만 시작(설명서의 병행 단계와 다름).

## 이 파트의 명세

### 백엔드 제출 범위와 실제 계약 (12/13)

| 흐름 | 앱 호출과 처리 |
|---|---|
| 동의·세션 | `GET /v1/me`로 동의 상태 조회, `POST /v1/me/consents`로 동의 저장. `POST /v1/sessions`로 계획 접수, `GET /v1/sessions/{session_id}`로 최신 상태 조회. |
| 조리 진행·완료 | `POST /v1/sessions/{id}/start` → `POST /v1/sessions/{id}/events`에서 작업 완료 → `POST /v1/sessions/{id}/finish`. 최신 `plan_version`을 보내고, 충돌 시 최신 세션을 읽는다. 익힘 확인 단계 완료에는 `safety_confirmed: true`가 필요하다. 진행 중인 이전 측정 계획은 기존 경로로 유지한다. |
| 작업 조회 | 202 응답의 `job_id`로 `GET /v1/jobs/{job_id}`를 조회한다. 조회 HTTP 200은 작업 성공과 별개다. `queued`·`processing`은 대기, `waiting_input`은 추가 입력 대기, `completed`는 `result`, `failed`는 `error.code`와 `error.message`를 사용한다. |
| 메뉴 입력·인식 | `POST /v1/recognitions/text`는 즉시 응답한다. 링크·사진은 `POST /v1/menu-recognitions`로 접수하고 작업 결과를 조회한다. 완성 음식 사진 결과는 판정·후보와 다음 행동을 제공한다. 외부 검색을 지원하는 메뉴 계획 요청 `POST /v1/menu-plans`는 `allow_external: true`를 명시해야 검색을 허용한다. |
| 조리 카드 | 세션 `tasks[]`의 동일 `task_id`에 `title`, `ingredients[{name, amount_text}]`를 전달한다. 예전 세션은 제목 null, 재료 빈 배열이다. 기존 `label`은 설명으로 유지한다. G2 v1.1 통합 코드 기준. |
| 이력·추천 | `GET /v1/sessions`로 이력 조회. `POST /v1/recommendations`의 `recommendation_set_id`와 `next_cursor`가 있으면 `GET /v1/recommendations/{set_id}?cursor=…`로 다음 페이지를 조회한다. 새 입력을 확정하면 새 추천 결과로 교체한다. |
| 오류·중복 제출 | 변경 요청 중 스키마에 헤더가 있는 API는 UUID v4 `Idempotency-Key`가 필요하다. 같은 작업의 전송 재시도에는 같은 키를 사용하고 새 작업에는 새 키를 발급한다. 실패는 `error.code`와 `error.message`를 기준으로 처리한다. 상태·버전 충돌은 재조회하고, 안전 확인 누락 시 사용자 확인을 받는다. |

근거는 코드 저장소 `backend/app/api/main.py`, `backend/app/schemas/contracts.py`, `backend/app/services/recommendations.py` 및 main ea98a354다. 새 필드의 DEV 화면 검증은 별도로 기록한다. 공통 D3·D4 변경은 한부용이 반영한다.

## 코드 작업 목록

아래 표는 12/12 작업 정의이며, 12/13 상태를 덧붙였다. 코드 `one-shot-one-cook` main `c7ab52e`. 위에서부터 한다. 근거는 [결정표](../../audit/decisions.md)와 [임시 개발 명세서 v0.5](../specs/README.md)다. **지금 가능**은 바로 개발해도 된다. **기다림**은 적힌 사람이 정하기 전에는 구현하지 않는다. 브랜치는 `dev/<이름>-<주제>`로 만든다.

| # | 할 일 | 파일 | 합격 기준 | 근거 |
|---|---|---|---|---|
| 1 | **구현 반영·로컬 검증 완료(#158), DEV 검증 진행**. 기존 선행 조건은 **한부용 1번·안지성 2번 뒤**(`agent_cooking.py`가 Agent의 `CORE_MEASUREMENT_REQUIRED` 코드로 분기한다): 중심온도 측정 분기 제거, `SAFETY_CONFIRMATION`은 그대로 쓴다 | `app/schemas/contracts.py`, `app/services/agent_cooking.py`, `tests/test_agent_cooking.py` | 계약·Agent 조리 테스트 통과. 측정 없이 완료 가능, 안전 확인이 없으면 `SAFETY_CONFIRMATION_REQUIRED` | D-001·D-002 |
| 2 | **구현 반영·로컬 검증 완료(#158), DEV 검증 진행**. 기존 선행 조건은 **안지성 1번 뒤**(자리표시 필드로 먼저 시작해도 됨): 세션에 단계 제목·설명·단계별 재료와 분량을 같은 `task_id`로 전달하고, `label`은 유지. 근거 없는 분량은 만들지 않음 | 세션 투영 코드, 계약 테스트 | 값이 있으면 그대로 전달, 분량을 추정하지 않음. 필드 이름·자료형·누락 표시는 안지성 제시대로 | D-007 G2 |
| 3 | **구현 반영·로컬 검증 완료(#158)**: TEXT 응답에 `decision`·`menu`·`decision_reason` 추가, 완성 음식 사진은 기존 작업 결과에 판정·후보 | recognitions TEXT 응답, 사진 작업 결과 | 세 필드가 응답에 있다. 외부 검색은 명시 허용 시만(`allow_external` 기본 False) | D-007 G5 |
| 4 | **갱신 반영(#158), DEV 계약 확인 진행**: `openapi.json` 재생성 | `backend/openapi.json` | 실행 서버 `/openapi.json`과 차이 없음. CI 차이 검사는 한부용과 맞춤 | D-008 G1 |
| 5 | **12/13 본 문서에 API 계약·검증 현황 반영**: 실제 쓰는 API·오류·`Idempotency-Key`·동의·작업 상태·완료·추천 더보기를 이 문서 "이 파트의 명세"에 적는다. 한부용이 D3·D4에 옮긴다 | 이 문서 | 이번 제출 사용 범위 표시 | D-008 G8·G10·G11·G13·G17 |
| - | **기다림**: G12 사진 버튼(안지성 조율), G13 안전 최소 시간 오류 코드(G3), G4 기준 인분 입력(김주원), G5 비동기 여부(안지성과), G7 Cooking 버전(한부용) | | | |

## 다른 파트와의 경계

(결정 후 작성: 생산자·소비자, 필드 이름, 전환 순서)

### G8 실제 전환 준비 (12/13)

- DATABASE_URL과 RECORDS_BACKEND=postgresql을 API·워커에 함께 적용한다.
- 새 요청 중지·작업 배출·SQLite 백업 후 기존 DB 이력과 0003·0004 적용 범위를 확인한다.
- records·guest_tokens·receipts·outbox의 건수와 내용을 이전 도구로 대조한다. 새 쓰기 이후 복귀는 변경분 이관을 검토한다.
- 배포 이미지에는 scripts·migrations가 없어 같은 커밋의 별도 이전 실행 환경을 준비한다.
- 권한·전환 시각은 한부용 답변 대기이며, 공용 DB 이전은 실행 전이다.


## DEV 앱 검증 결과 (12/13)

코드 main ea98a354 배포 후, 김민의 Codex 브라우저에서 새 체험 사용자로 실제 웹 앱을 시험했다. 조리 이력 저장을 선택하고 테스트 사진 보관은 선택하지 않았다.

| 순서 | 기대 결과 | 실제 결과 |
|---|---|---|
| 시작·동의 | 체험 진입과 동의 저장 | 메뉴 입력 화면 진입 확인 |
| 가전 목록 | 등록 목록 또는 정상 빈 목록 | 목록을 불러오지 못했다는 안내 |
| 카레라이스 직접 입력 | 검색 결과에서 메뉴 선택 | 로딩 후 메뉴 입력 화면에 머묾. 검색 결과 화면으로 진행하지 못함 |
| 이력 조회 | 새 사용자의 빈 이력 | 빈 이력 화면 확인 |
| 별도 API 진단 | 게스트 토큰·사용자·카탈로그 정상 | 토큰 발급 201, GET /v1/me 200. GET /v1/user-appliances 및 GET /v1/catalog/recipes는 503 CATALOG_UNAVAILABLE |
| 로컬 카탈로그 연결 진단 | 연결 성공 | 기존 로컬 설정으로 읽기 전용 SELECT 1을 시도했으나 ConnectionTimeout |

**차단 사유** — 가전·레시피 DB 조회 실패로 메뉴 선택 이후 조리 시작·익힘 확인·완료·저장·재조회는 실행하지 못했다. 배포의 /ready 통과와 별개로 카탈로그 접근 확인이 필요하다.

**한부용 확인 요청** — DEV API·워커에서 PostgreSQL 네트워크 연결·DB 기동 상태·접속 설정·조회 권한을 확인한다. 현재 응답만으로 세부 원인을 확정하지 않았다. 복구 후 같은 흐름을 다시 시험하고 실제 PostgreSQL 기록 전환은 별도 일정에 따른다.

**프론트 공유 사항** — 메뉴 검색 실패 후 결과 화면으로 진행하지 못한 상태를 확인했다. 재시험 때 오류 안내가 사용자에게 유지되는지도 김아현과 확인한다.
