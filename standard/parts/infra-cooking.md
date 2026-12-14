# 파트 명세: 총괄·인프라·Cooking

- 담당: 한부용 (`HBy-cloud`)
- 상태: **의견 제출(12/12) · 명세 v0.6에 반영(D-009)** — G3 값은 팀장 확정 대기. 실행 확인 3번 완료(12/12). 올린 내용을 임시 개발 명세서에 반영하고 `audit/decisions.md`에 기록한다(D-005).
- 코드 범위(`one-shot-one-cook`): `infra`, CI/CD, `backend/agent/cooking/**`(12/8 인수인계, 12/14 제출)

## 확정된 기준 (결정표)

- D-003·D-004: 진행 중 개발 기준은 [임시 개발 명세서](../specs/README.md)(최종 아님)와 [결정표](../../audit/decisions.md), 공식본은 팀 Notion `개발 명세서`. 이 문서는 내 할 일·의견 기록용이다.
- D-001 중심온도 측정 제거, D-002 사용자 안전 확인 + 안전 최소 시간. G3은 안지성이 실제 가열 작업 적용·가열 시작 기산을 제안했고(D-006), 적용 작업·최소 시간 값·기산 이벤트는 팀 안전 결정 대기다(값은 비워 둠)
- D-006: 안지성 제출의 G16 실행 조건 반영됨. Cooking 시작 검사는 내 몫

## 담당 제출 대기 (내가 올릴 것)

- 내 파트에 걸린 항목: G3(최소 시간 값·Cooking 검증 — 담당 제출 전 구현 금지), G12(Cooking 사진·안전 — 담당 제출 전 구현 금지), G16(Cooking 시작 검사), G1·G6(OpenAPI·타입 기준), G9(재계산 삭제), G14(dev 플래그) → [임시 개발 명세서](../specs/README.md)

★G6 단일 출처, ★G7 버전 의미(김민과 공동), ★G16 Cooking 시작 검사·★G3 최소 시간 값, G14 dev 플래그, G9, G19 폼보드(김주원과 공동) — 자세한 사실·선택지는 [findings](../../audit/findings.md), 배분은 [assignments](../../audit/assignments.md).

## 12/11 내가 할 일 (모든 팀원 같은 형식)

순서대로 하고, 결과와 의견을 이 문서에 적어 `main`에 push한다(PR 불필요). **마감: 12/12 11:00** — WIP push, 실행 결과, 결정 의견 모두(12/12 15:00 1차 리허설 전) (전체 일정은 [assignments](../../audit/assignments.md)).

### 1. 작업 중인 코드 올리기 (WIP 브랜치)

- 로컬에만 있는 작업을 `one-shot-one-cook` 저장소에 브랜치 `wip/buyong-cooking-<주제>`로 push한다. **main에 merge하지 않는다.** PR을 열 필요도 없다.
- 브랜치가 없으면 "없음"이라고 적는다.

> **내 WIP 브랜치**:
> - 브랜치 이름: 없음(12/12 확인: 로컬·원격 모두 `wip/buyong-*` 없음, 작업 트리 깨끗함)
> - 담긴 작업 한 줄: -

### 2. 코드 실행 확인

audit은 코드를 실행하지 않고 읽기만 했다. 아래를 **main(00583c3)과 내 WIP 브랜치**에서 실행해 결과를 적는다. 접속 정보·키·IP는 적지 않는다.

| # | 실행 | 확인할 것 | main 결과 | WIP 결과 |
|---|---|---|---|---|
| 1 | `cd backend; python -m pytest -q agent/tests/test_cooking_engine.py agent/tests/test_cooking_appliance_safety.py` | Cooking 엔진·안전 테스트 통과 여부 | 50개 통과 (main `c7ab52e`, 12/12 로컬) | - (WIP 없음) |
| 2 | 자동 생성 정책에 `min_elapsed_sec`를 0이 아닌 값으로 넣어 검증 | `GENERATED_POLICY_MISMATCH`로 거절 재현(G3) | 재현됨: 60초를 넣으면 `GENERATED_POLICY_MISMATCH`(`validator.py:85`가 0초만 허용) | - |
| 3 | dev compose(`compose.ec2.yaml`) 플래그와 실제 dev 서버 설정 비교 | G14 목록(값·IP·키는 문서에 적지 않음) | 12/12 dev 서버 api·worker 컨테이너 확인: `AGENT_COOKING_ENABLED=1`, `DETAILED_PLANNING_ENABLED=1`, `AGENT_MODULE=app.services.fixture_agent`(고정 응답). `TEXT_RECOGNITION_ENABLED`·`VIDEO_LINK_RECOGNITION_ENABLED`·`AGENT_MENU_PLANNING`은 **없음**(꺼짐). `compose.ec2.yaml`과 일치(서버에 숨은 값 없음) | - |

### 3. 결정 의견 (내 담당)

#### G6. 명세 단일 출처

- 선택지: 편집 원본·경계별 타입·생성 산출물·충돌 처리 순서 지정
- 명세 정본은 Notion으로 확정(D-003, 모노레포 추천 철회). 남은 것: 타입 기준(OpenAPI·schemas·계약서)과 생성 OpenAPI. (이전 기록: 작업명세 §7은 모노레포 `docs/specs/`, 이 문서는 audit `standard/`를 추천했다.) 편집 위치·판·D1~D6 적용 대상 판을 함께 정한다. 생성 OpenAPI는 공통
- 담당: 한부용(인프라·Cooking 쪽). 이 문서에 올린 내용대로 명세에 반영한다
- 자세히: [findings](../../audit/findings.md)

> **내 의견** (한부용)
> - 고른 안: 타입 기준은 코드(`backend/app/schemas/contracts.py`)로 하고, `openapi.json`은 코드에서 생성한 결과물로 둔다. CI에서 생성본과 저장본이 다르면 실패시킨다.
> - 이유: 명세 정본은 Notion으로 정해졌고(D-003), 남은 것은 API 필드 기준이다. 김민 G1 의견(코드 기준 재생성 + CI 차이 검사)과 같게 맞춘다.
> - 우려·추가로 필요한 정보: CI 차이 검사는 내 작업 목록 3번(김민 OpenAPI 재생성 뒤).

#### G7. 버전·이벤트 층 정의(`plan_version` 의미가 문서마다 다름)

- 선택지: 버전 의미·초기값 결정. EVT-10·11은 G12, EVT-13은 G3
- audit 추천: main이 관찰 대응표 초안 작성 후 결정
- 담당: 공동: 김민(`plan_version` 저장·API)·한부용(Cooking 버전·이벤트 층), 다르면 안지성 조율
- 자세히: [findings](../../audit/findings.md)

> **내 의견** (한부용)
> - 고른 안: 지금 코드 동작을 유지하고 세 층을 D3·D4에 나눠 적는다. ① 세션 `plan_version`(앱↔Backend): 시작 0, replan 때 +1(`sessions.py:44,127`). ② Agent Cooking `plan_version`(Backend↔Cooking): Backend가 0으로 시작시키면 Cooking이 1로 시작, 상태 변경을 받아들일 때마다 +1(`agent_cooking.py:58`, `engine.py:82,321`). ③ `task_revision`: 단계별 시작 0, 그 단계가 바뀔 때마다 +1(`schemas.py:124`, `engine.py:110–237`). 옛 revision의 결과는 `STALE_CHECK_RESULT`로 거절(`engine.py:217`).
> - 이유: 앱 동작 하나가 Cooking 이벤트 여러 개로 나뉠 수 있어 두 `plan_version`을 일부러 분리했다(`agent_cooking.py:5-6`). 이미 동작·테스트 통과 중이라 제출 전 변경할 이유가 없고, 문서마다 뜻이 달랐던 것만 고치면 된다. 김민 의견(세션 `plan_version` 0 시작 유지)과 같다.
> - 우려·추가로 필요한 정보: -

#### G16. 미검수 자동 생성 계획으로 조리 시작(가라아게 시연은 DB 미등록 외부 레시피)

- 선택지: ① 시연 메뉴만 허용(플래그·표시 문구) ② 검수된 레시피만 ③ 현행 유지
- audit 추천: ①
- 담당: 공동: 안지성(시연 계획 생성·허용 범위, 반영됨 D-006)·한부용(Cooking 시작 검사), 다르면 안지성 조율. 안전 항목
- 자세히: [findings](../../audit/findings.md)

> **내 의견** (한부용)
> - 고른 안: 안지성 조건(D-006)에 동의한다. Cooking 시작 검사를 그대로 구현한다: 미검수 자동 생성 계획은 시작 거절(미리보기만), 검수된 시연 계획은 레시피 ID·버전·계획 지문이 맞고 명시적 안전 승인이 있을 때만 시작.
> - 이유: 지금은 정적 검증만 통과하면 미검수 자동 생성 계획도 조리를 시작한다(`validator.py:57`). 가라아게 시연이 이 경로다.
> - 우려·추가로 필요한 정보: 검수된 가라아게 시연 계획(ID·버전·지문)을 안지성이 먼저 넘겨줘야 한다. 그 전에 검사를 넣으면 시연이 시작되지 않으므로 구현은 그 뒤에 한다.

#### G3. D-001·D-002 적용과 안전 최소 시간(자동 생성 계획은 지금 0초 고정)

- 선택지: (a) 최소 시간을 가열 작업에 둘지 안전 확인 작업에 둘지 (b) 시간값 (c) `MEASURE` 의미를 '직접 확인'으로 (d) EVT-13 삭제, `task_completed + safety_confirmed` 정의
- audit 추천: (a) 가열 작업
- 담당: 한부용(인프라·Cooking 쪽). 안전 항목이라 관련 파트와 맞춰 올린다
- 자세히: [findings](../../audit/findings.md)

> **내 의견** (한부용)
> - 고른 안: (a) 가열(튀김) 단계에 두고 가열 시작부터 잰다(안지성 제안과 같음). (c) `MEASURE`는 "직접 확인"으로 바꾼다(D-002). (d) EVT-13은 삭제하고 "단계 완료 + 안전 확인"으로 처리한다. (b) 값은 내가 정하지 않고 팀장 확정을 요청한다. 근거 후보는 검수된 시연 레시피의 튀김 시간(원문 미확인).
> - 이유: 자동 생성 계획은 모든 단계가 0초다(`autogen.py:415`). `safety_rules.json`의 육류 75℃·60초는 온도계 측정 유지 시간이라 서버 경과 시간으로 옮길 근거가 없다. 안전 값은 근거 없이 정하지 않는다.
> - 우려·추가로 필요한 정보: 값이 확정되기 전에는 코드에 넣지 않는다(공통 지침 2절). 확정되면 Planning 생성기와 Cooking 검증(`validator.py:85` 0초 고정)을 같이 바꿔야 한다.

#### G9. v5 제외 기능(전체 일정 재계산)이 명세에 남음

- 선택지: 명세에서 삭제
- audit 추천: 삭제
- 담당: 한부용(인프라·Cooking 쪽). 이 문서에 올린 내용대로 명세에 반영한다
- 자세히: [findings](../../audit/findings.md)

> **내 의견** (한부용)
> - 고른 안: 명세에서 전체 일정 재계산을 삭제하고 현재 작업 시간 보정만 남긴다.
> - 이유: 기획서 v5가 "조리 중 전체 일정 자동 재계산"을 제외했고(v5:629) 현재 작업 시간 보정만 둔다(v5:424–426). 기획서가 기준 1순위다.
> - 우려·추가로 필요한 정보: -

#### G14. dev 플래그(`AGENT_MODULE` 등 compose.ec2.yaml에 없음)

- 선택지: 시연에 필요한 플래그 목록 확정
- audit 추천: G5·G10·G12 결정 후
- 담당: 한부용(인프라·Cooking 쪽). 이 문서에 올린 내용대로 명세에 반영한다
- 자세히: [findings](../../audit/findings.md)

> **내 의견** (한부용)
> - 고른 안: 시연 필수 플래그 `AGENT_MODULE`(실제 Agent), `TEXT_RECOGNITION_ENABLED`, `VIDEO_LINK_RECOGNITION_ENABLED`, `AGENT_MENU_PLANNING`을 `compose.ec2.yaml`에 명시한다. 추천 품질 옵션(`RECOGNITION_LLM_REVIEW_MODE`, `RECOGNITION_POPULARITY_ENABLED`, `RECOMMEND_ROLE_MODE`)은 기본값을 유지한다. 서버 실제 값을 확인한 뒤 확정한다. G5 dev 플래그도 이 목록으로 답한다.
> - 이유: 위 4개는 `compose.ec2.yaml`에 없다. 없으면 `AGENT_MODULE`은 고정 응답(`app.services.fixture_agent`, `config.py:8`)이 되고, 나머지 3개는 꺼진다(`config.py:12,19,21`). `compose.yaml:8`이 `AGENT_MODULE`을 서버 환경값에서 받으므로 서버 `.env`에 있을 수는 있지만, 재배포 때 빠지지 않게 파일에 고정하는 게 안전하다.
> - 우려·추가로 필요한 정보: 12/12 서버 확인 결과 4개 모두 미설정(`AGENT_MODULE`은 고정 응답). `AGENT_MENU_PLANNING`은 웹 레시피 대체 경로에 `TAVILY_API_KEY`가 함께 필요하다(인프라 H23, 12/10 보류). `AGENT_MODULE`에 넣을 실제 Agent 모듈 이름 확인 필요(README: "운영 연결은 통합 진행 중", 김민·안지성에게 확인). 서버 실제 값은 실행 확인 3번에서 본다.

#### G19. 폼보드를 기준으로 쓸지

- 선택지: v5 → D1 → D2 기준, 폼보드는 시연·발표 자료
- audit 추천: 좌측
- 담당: 공동: 김주원(폼보드 작성 의도·내용)·한부용(기준 문서 순서 정리), 다르면 안지성 조율
- 자세히: [findings](../../audit/findings.md)

> **내 의견** (한부용)
> - 고른 안: 기준 순서는 기획서 v5 → 결정표 → 임시 개발 명세서로 하고, 폼보드는 시연·발표 자료로만 쓴다.
> - 이유: 폼보드는 발표용 요약이라 v5와 다른 표현(APK, PostgreSQL 세션 저장 등)이 있고, 기준 문서가 섞이면 혼란이 생긴다(12/12 사례).
> - 우려·추가로 필요한 정보: 폼보드 내용 수정이 필요하면 작성자 김주원에게 알린다.

#### G10. 명세에만 있는 API 10개 + **가전 작업이 앱 세션에서 진행 불가**

- 선택지: ① 가전 흐름 제출 포함(Backend 이벤트 전달 + 화면) ② 제외하고 v5·명세 문구 정리
- audit 추천: 결정 필요(작업량 고려)
- 담당: 공동: 김민(API·이벤트 전달)·김아현(가전 화면)·한부용(Cooking 가전 처리), 다르면 안지성 조율
- 자세히: [findings](../../audit/findings.md)

> **내 의견** (한부용)
> - 고른 안: 팀장 안지성 조율에 따른다(Issue #10).
> - 이유: 다른 파트와 걸친 항목이라 12/12 팀장 조율로 넘겼다.
> - 우려·추가로 필요한 정보: G12가 연결되면 Cooking 사진 판단·안전 검토는 내가 확인한다. G10이 정해지면 Cooking 가전 처리를 작업 목록에 넣는다.

#### G12. 조리 중 사진·안전 보류(Agent 세션이 사진 거절)

- 선택지: ① 사진 확인 연결 ② 제출에서 제외, 버튼 숨김
- audit 추천: 결정 필요
- 담당: 공동: 한부용(Cooking 사진 확인·안전)·김민(사진 API)·김아현(화면), 다르면 안지성 조율. 안전 항목이라 담당자가 올리기 전에는 구현하지 않는다
- 자세히: [findings](../../audit/findings.md)

> **내 의견** (한부용)
> - 고른 안: 팀장 안지성 조율에 따른다(Issue #10).
> - 이유: 다른 파트와 걸친 항목이라 12/12 팀장 조율로 넘겼다.
> - 우려·추가로 필요한 정보: G12가 연결되면 Cooking 사진 판단·안전 검토는 내가 확인한다. G10이 정해지면 Cooking 가전 처리를 작업 목록에 넣는다.

### 3-1. 코드 실행이 아닌 확인

- PR 정리(findings E절): #129·#130은 #134 흡수 여부를 head(4d53d1c·6c84613)와 잔여 파일로 비교한 뒤 PR 작성자와 닫기 결정. #74·#90 확인.

### 4. 다른 파트 항목 의견 (선택)

다른 사람 담당 G에 의견이 있으면 G 번호와 함께 적는다.

> - G?:

### 5. 제출

1. **먼저 `git pull`** → `main`에서 바로 작업 (커밋·push는 에이전트가 명령을 안내하고 본인이 실행, AGENTS.md 1-4)
2. 위 칸을 채우고 커밋·push(커밋 메시지에 G 번호). handoff는 로컬에만 둔다(AGENTS.md 1-3)
3. push한 내용을 임시 개발 명세서에 반영하고 `audit/decisions.md`에 기록한다(D-005). 다른 파트와 걸친 항목은 관련 담당과 맞추고, 다르면 팀장 안지성이 조율한다

- 코드 작업 목록이 채워져 개발을 시작할 때: 이 세션에서 handoff를 쓰고, 코드 저장소에서 **새 개발 세션**을 연다(AGENTS.md 1-7, 에이전트가 시작 프롬프트를 준다).
- 언제든: 막히거나 다른 사람이 정해야 할 것이 생기면 Issue(결정 요청·전달 사항)와 단톡 메시지 초안을 에이전트에게 쓰게 하고, 확인 후 올린다(AGENTS.md 1-5)

## LangGraph 대조에서 나온 내 항목 (12/11, 근거: [LG-mapping](../../audit/reports/LG-mapping.md))

- **G3**: 자동 생성 계획은 `min_elapsed_sec=0` 고정(`autogen.py:415`, `validator.py:85`) → 서버 최소 시간이 걸리지 않는다. 가전 작업 기산 이벤트는 `appliance_started`로 이미 있음(`engine.py:138-145`). 정할 것: 적용 작업과 시간값.
- **G10(공동)**: 가전 작업이 앱에서 진행 불가 → 제출 범위에 넣을지(넣으면 김민·김아현 작업 발생), 빼면 v5·설명서 문구 정리. Cooking 가전 처리 쪽 안을 올린다.
- **G12(공동, 안전)**: 조리 중 사진 확인 범위. Cooking 사진·안전 쪽 안을 올린다.

## 이 파트의 명세

(결정 후 작성: API·필드·상태·오류·화면 등 이 파트가 지켜야 할 계약)

## 코드 작업 목록

12/12 기준, 코드 `one-shot-one-cook` main `c7ab52e`. 위에서부터 한다. 근거는 [결정표](../../audit/decisions.md)와 [임시 개발 명세서 v0.5](../specs/README.md)다. **지금 가능**은 바로 개발해도 된다. **기다림**은 적힌 사람이 정하기 전에는 구현하지 않는다. 브랜치는 `dev/<이름>-<주제>`로 만든다.

| # | 할 일 | 파일 | 합격 기준 | 근거 |
|---|---|---|---|---|
| 1 | **완료(12/12)**: #155 내용이 통합 PR #158(`6551703`)로 main에 반영되어 #155는 중복 종료(D-012). 이전 기록: PR #155 초안(12/12), 안지성 브랜치 `claude/project-thread-7g93z5` 위. Cooking이 `DONENESS_CONFIRMED`를 받음, 남은 Backend 테스트 1건은 김민. 원래 할 일: **안지성 2번과 함께**(검증기가 Planning 측정 요구를 검사한다): 가라아게 익힘 단계를 사용자 안전 확인 코드로 바꾸고 측정 스키마·검증·안내 문구 정리. 서버 시각 기준 최소 시간 검사는 유지 | `agent/cooking/engine.py`, `schemas.py`, `validator.py`, `playground/cooking_panel.py`, `agent/tests/test_cooking_generated_policy.py` | Cooking 테스트 통과, 측정 없이 안전 확인으로 완료 | D-001·D-002 |
| 2 | ~~G7 답변·G5 dev 플래그 확인~~ **완료(12/12, D-009)**. 플래그 켜기는 `AGENT_MODULE` 모듈 이름·추가 키 확인 뒤(`AGENT_MENU_PLANNING`은 `TAVILY_API_KEY` 필요, H23) | `backend/compose.ec2.yaml` | 시연 기능이 dev에서 동작 | D-009 G14 |
| 3 | **김민 4번 뒤**: CI에서 OpenAPI 생성본·저장본 차이 검사 | `.github/workflows/` | 차이가 있으면 CI 실패 | D-008 G1 |
| 4 | **안지성이 검수된 시연 계획(ID·버전·지문)을 넘긴 뒤**(먼저 넣으면 시연이 시작되지 않음): Cooking 시작 검사(레시피 ID·버전·계획 지문, 명시적 안전 승인) | Cooking 시작 경로 | 조건이 안 맞으면 시작 거절 | D-006 G16 |
| 5 | ~~재촬영 한도 3회 → 2회~~ **변경 불필요(12/12 확인)**: `COOKING_RETAKE_LIMIT=3`은 사진 시도 횟수(최초 1 + 재촬영 2)라 이미 "재촬영 2회"와 같다(`check_rules.py:126`). Backend도 재촬영 2회까지(`sessions.py:165`). 안지성이 경계 테스트로 고정(`d1dbc4e`, 브랜치 `claude/project-thread-7g93z5`) | - | - | D-008 G15 |
| 6 | **완료(12/13, D-012)**: dev 전환·김민 전체 흐름 시험 통과, 되돌리기는 #167 revert. 원래 할 일: G8 PostgreSQL 전환의 dev 적용. 공유 DB 권한·`0003`·`0004` 마이그레이션 확인, API·워커에 `RECORDS_BACKEND=postgresql` 주입(compose), 전환 중 작업 멈춤·SQLite 백업 | `backend/compose.ec2.yaml`, 배포 스크립트 | 전환 뒤 세션·이력 조회 정상, 되돌리기 절차 확인 | D-010 G8 |
| - | **기다림**: G12 조리 중 사진(팀장 안지성 조율, 연결로 정해지면 Cooking 사진 판단 연결이 생김), G3 최소 시간 값(팀 안전 결정 전 구현 금지), G10 Cooking 가전 처리(승인·Mock 포함 여부는 팀장 조율 중, 정해지면 Cooking 처리 생김), G9 재계산 삭제 의견 | | | |

## 다른 파트와의 경계

(결정 후 작성: 생산자·소비자, 필드 이름, 전환 순서)

## 김민 확인 요청 답변 (12/14, backend.md "DEV 앱 검증 결과 12/13")

- 12/13 오후 카탈로그 `503 CATALOG_UNAVAILABLE`·로컬 `ConnectionTimeout`의 원인은 **학원 PostgreSQL 서버 디스크 용량 부족**(학원 담당 선생님 확인)이었다. 서버 쪽 네트워크·권한·접속 설정 문제는 아니었다.
- 18:02 KST 학원 쪽 임시 복구 뒤 연결 정상. 같은 날 G8 전환 후 김민 전체 흐름 시험(23:14~23:22, 생성→조리→익힘 확인→완료→저장→재조회) 통과.
- 12/14 09:36 KST: api·워커 healthy, 학원 DB 연결 OK(records 437). 용량 근본 해결은 선생님 답변 대기라 다시 끊길 수 있다. 끊기면 dev 전체가 멈추므로 #167을 되돌린다(D-012).
- backend.md의 "현재 기본값 SQLite", "권한·전환 시각은 한부용 답변 대기"는 김민이 갱신해 주세요.
