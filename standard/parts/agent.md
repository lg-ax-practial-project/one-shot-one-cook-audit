# 파트 명세: Agent (Planning·Cooking·Recognition·Recommendation)

- 담당: 안지성 (`Ahnjiseong`)
- 상태: **제출 반영됨(D-006)**. G2·G5 일치분은 D-007로 반영(남은 것: G2 필드 이름·예시 응답, G5 비동기 여부), G3 최소 시간 값은 팀 안전 결정 대기. 올린 내용이 임시 개발 명세서에 반영되면 `audit/decisions.md`에 기록된다(D-005).
- 12/11 기록: 1~4절의 `내 의견`은 **안지성이 정한 의견**이다(12/11 17:14). **12/11 임시 개발 명세서 v0.3에 반영했다**(`audit/decisions.md` D-006). 의견 안의 "한부용 개별 안전 승인 필요"는 역할 기준(D-005) 이전 표현이다. G12는 다른 파트(Cooking·화면) 항목이라 의견으로만 둔다.
- 코드 범위(`one-shot-one-cook`): `backend/agent/**` (Cooking 엔진은 한부용 담당)

## 확정된 기준 (결정표)

- D-003·D-004: 진행 중 개발 기준은 [임시 개발 명세서](../specs/README.md)(최종 아님)와 [결정표](../../audit/decisions.md), 공식본은 팀 Notion `개발 명세서`. 이 문서는 내 할 일·의견 기록용이다.
- D-001·D-002: Planning 생성(`autogen.py`)의 측정 요구 제거 대상

## 내 쟁점 상태 (12/11 제출 반영 후)

- **반영됨(D-006, `〔반영·안지성〕`)**: ★G2 단계 제목·상세·단계별 분량 생산(필드 이름·자료형·재료 분할 표시는 김민·김아현과 합의 대기), ★G5 메뉴 인식 3건 연결(HTTP·사진 계약과 외부 검색 비동기 여부는 김민과 합의 대기, dev 플래그는 한부용 확인 대기), ★G16 시연 계획 실행 조건(Cooking 시작 검사는 한부용).
- **제안 반영·값 대기**: G3 가열 작업 적용·가열 시작 기산 제안. 적용 작업·최소 시간 값·기산 이벤트는 팀 안전 결정 대기이며, 값이 올라오기 전에는 구현하지 않는다.
- **남은 임시값**: G7(`plan_version`, 김민·한부용 공동) → [임시 개발 명세서](../specs/README.md)

자세한 사실·선택지는 [findings](../../audit/findings.md), 배분은 [assignments](../../audit/assignments.md).

## 12/11 내가 할 일 (모든 팀원 같은 형식)

순서대로 하고, (12/11 당시 절차. 12/12부터는 PR 없이 `git pull` 후 main에 바로 push한다.) 결과와 의견을 이 문서에 적어 PR로 올린다(브랜치 `spec/agent-1211`, 한부용이 검토·머지). git이 어려우면 단톡으로 한부용에게 보내면 한부용이 기록한다. **마감: 12/12 11:00** — WIP push, 실행 결과, 결정 의견 모두(12/12 15:00 1차 리허설 전) · 안지성은 12/11 제출 완료(#3) (전체 일정은 [assignments](../../audit/assignments.md)).

### 1. 작업 중인 코드 올리기 (WIP 브랜치)

- 로컬에만 있는 작업을 `one-shot-one-cook` 저장소에 브랜치 `wip/jiseong-<주제>`로 push한다. **main에 merge하지 않는다.** PR을 열 필요도 없다.
- 브랜치가 없으면 "없음"이라고 적는다.

> **내 WIP 브랜치** (안지성 확인, 12/11)
> - 브랜치 이름: 새 `wip/jiseong-*` 브랜치는 만들지 않는다. Planning 1차 보완 작업이 이미 원격에 PR 스택으로 있다: `claude/planning-p1-task1-context`(#146, base main) → `task2-assessment`(#147) → `task3-servings`(#148) → `task4-thermometer`(#149) → `task5-appliance`(#150) → `task6-video`(#151) → `claude/planning-p1-task7-eval`(#152, head **77cf1ec**). 모두 OPEN·미병합이며 각 PR의 base가 앞 TASK 브랜치다. TASK-0(#145)만 main에 병합(**c7ab52e**).
> - 담긴 작업 한 줄: Planning 1차 보완(입력 Context·실행 판정 분리와 작업 단위 부분 복구·기준 인분 3방식·온도계 보유별 안전 확인·가전 설정안 구분·참고 영상 연결·재생/실제 호출 평가). `backend/agent/planning/**`·Planning 테스트·`docs/planning/**`만 변경.
> - WIP 이름 규칙: 같은 내용을 `wip/jiseong-*`로 중복 생성하지 않았다. 원격 `claude/planning-p1-*` 스택을 WIP로 인정할지 **팀 확인 요청**.
> - **병합 주의**: #149는 온도계 보유 시 중심온도 **측정** 절차를 만들고(`autogen.py:334-335` `measurement_required: True`, `CORE_MEASUREMENT_REQUIRED`), #152는 그 위에서 측정 게이트 대상을 넓힌다(어패류 이름·단계 전용 재료). 둘 다 D-001과 충돌한다. **내 의견: 스택의 개발 성과는 보존하고, #149·#152의 중심온도·온도계 관련 정책을 D-001에 맞게 고친 뒤 병합한다. 수정 전에는 병합하지 않는다. 실제 병합 순서는 PR base와 팀 리뷰 결과에 따라 정한다.**
> - 로컬에만 있는 작업(조사 기록 유지, 이번 제출에 포함하지 않음): 코드 저장소의 추적 안 된 문서 2개(`docs/agent/D5-IMPL-DETAIL-v1.3.md`, `docs/oneshot-onecook-plan.md` — LG:10이 가리키는 파일), worktree `.worktrees/agent-service-integration`의 커밋 안 된 Flutter·Android 변경 5파일(`navigation.js` 포함), 원격에 없는 로컬 브랜치 2개(`rebased/recognition-service-v4` 97b7805, `backup/recognition-service-v4-pre-rebase` c1fe6c0 — #119 squash 병합과 같은 내용인지 미검증), stash 1개.

### 2. 코드 실행 확인

audit은 코드를 실행하지 않고 읽기만 했다. 아래를 **main(00583c3)과 내 WIP 브랜치**에서 실행해 결과를 적는다. 접속 정보·키·IP는 적지 않는다.

**출처와 범위**
- 커밋: **00583c3** = audit 기준 / **c7ab52e** = 조사 당시 origin/main(00583c3 + #145. 바뀐 것은 Planning 평가 도구·데이터·테스트·`docs/planning`뿐) / **77cf1ec** = Planning WIP 스택 끝(#152).
- 결과는 **12/11 STEP 1~4 조사에서 안지성 PC로 직접 실행한 결과**다(보고서 `agent-audit-report-2026-12-11.md` 부록 A 실행 결과 표. 실행 환경 상세는 보고서를 따른다). **12/11 17시 제출 준비 세션에서는 재실행하지 않았다.** 아래 수치는 안지성이 보고서에서 옮겨 준 값이다. 제출 준비 세션의 에이전트는 보고서 원문 파일에 접근하지 못해 원문과 대조하지 않았다.
- 검증하지 않은 것: 실제 LLM·Vision·외부 웹 검색 호출, 대표 시연 레시피의 실호출 계획 생성, dev 배포 환경, 실기기. 아래 표는 오프라인 테스트·같은 응답 재생·코드 읽기 결과다.

| # | 실행 | 확인할 것 | main 결과 | WIP 결과 |
|---|---|---|---|---|
| 1 | `cd backend; python -m pytest -q agent/tests` | Agent 테스트 전체 통과 여부(실패 목록 기록) | **00583c3: 877 passed, 1 skipped, 3 xfailed, 실패 0. c7ab52e: 883 passed, 1 skipped, 3 xfailed, 실패 0.** Backend 테스트 82 passed. 집중 테스트 58 passed | **77cf1ec: 927 passed, 1 skipped, 3 xfailed, 실패 0.** Backend 테스트 82 passed. 집중 테스트 62 passed |
| 2 | 가라아게 대표 시연 계획 생성(playground 또는 평가 스크립트) | 생성 정책의 `min_elapsed_sec`가 0인지, `db_registered=false`인지(G3·G16) | 가라아게 기록 응답 재생 **5건**(실제 LLM 호출 없음). 생성 정책 `min_elapsed_sec`=0 고정 확인(`autogen.py:415`) | 가라아게 기록 응답 재생 **7건**, 온도계 미보유 케이스는 **LIMITED**. 생성 정책 여전히 0 고정(`autogen.py:537`). 같은 기록 응답 37건 재생: Cooking 시작 가능 **16/37 → 32/37**, BLOCKED **3 → 0**(Baseline 응답 고정, 코드 동작 비교. 새 모델 응답 품질이 아님) |
| 2-1 | (추가) 가라아게 레시피 출처 | 어느 레시피가 대표 시연인지 | 기록이 둘이다. ① 공유 DB `maff-chicken-karaage-v1`(평가 스냅샷 `verification=imported`, `base_servings=1`) ② audit 기재 `ext-b474ad2f3d840b82`(`db_registered=false`). 둘 다 검수 레시피가 아니다. **대표 시연 레시피는 팀과 확정 필요** | 같음 |
| 3 | `auto_generate=True`로 검수 레시피 하나 계획 생성 | 검수 데이터를 건너뛰는지(`nodes.py:43`) | 건너뛴다: 검수 데이터 조회 횟수 `auto_generate=False` **1회** / `True` **0회**(`nodes.py:43`) | 같은 동작. WIP는 이 동작을 바꾸지 않았다 |
| 4 | `run_menu_request`를 TEXT 3종(메뉴명·자연어·추천)과 `DISH_PHOTO`로 호출 | Agent 반환에는 `decision`·`decision_reason`이 있다(`menu_flow.py:69`). **HTTP TEXT 응답에는 없다**는 점과 `allow_external` 기본값 True 동작을 구분해 기록(G5) | Agent 반환 계약 검증: `decision`·`decision_reason` 있음, HTTP TEXT 응답에는 없음, Backend 호출부 0건, `allow_external` 기본 True(`menu_flow.py:60`). **테스트용 provider 기반 메뉴 인식 검증**(실제 LLM·Vision·외부 검색 호출 없음, 상세는 보고서 부록 A) | 해당 없음(WIP는 Recognition을 바꾸지 않음) |

> **2-1 참고 (12/11 한부용 추가)**: 김민 PR #137(12/10 병합)이 ① `maff-chicken-karaage-v1` 2인분을 실제 OpenAI `gpt-4.1-mini`로 단독 2회 READY, FastAPI → Redis → Celery 1회 READY, 같은 세션 `/start` 200까지 확인했다(dev 화면·조리 완료는 미검증). ② `ext-b474ad2f3d840b82`의 실호출 기록은 audit에 없다. 대표 시연 레시피는 팀과 확정이 필요하며(3절 G16 안지성 의견), 같은 근거가 [backend.md 참고 자료](backend.md)에도 있다.

### 3. 결정 의견 (내 담당)

#### G2. 조리 카드의 단계 제목·상세·단계별 분량(생산자 없음)

- 선택지: ① Planning에 `title`·단계별 `ingredients[{name,amount_text}]` 추가, Backend가 같은 task ID로 투영 ② Backend가 기존 데이터로 조합
- audit 추천: ①
- 담당: 공동: 안지성(Planning 생산)·김민(Session 투영)·김아현(화면 표시), 다르면 안지성 조율. 안지성 생산 쪽은 이 문서에 올린 내용대로 반영했다(D-006)
- 자세히: [findings](../../audit/findings.md)

> **내 의견** (안지성)
> - 고른 안: ① Planning 생산
> - 이유: 단계 문장과 원문 근거를 가진 곳이 Planning이다. Planning이 단계 제목·상세 설명·단계별 재료와 분량을 만들고, Backend는 같은 task ID 기준으로 검증·저장·전달하고, Frontend는 화면과 음성으로 표현한다. 분량은 WIP에 이미 있는 작업별 `ingredient_amounts`(`autogen.py:263`)를 활용한다.
> - 우려·추가로 필요한 정보: 작업 분류용 Planning `label`은 화면 제목으로 다시 쓰지 않는다. 원문에 없는 단계별 분량은 추정하지 않는다. 같은 재료를 여러 단계에 나눠 쓰거나 재사용할 때의 표시 규칙, 최종 필드 이름과 자료형은 김민·김아현과 합의가 필요하다.

#### G5. 메뉴 인식 3건(메뉴명·자연어·완성 사진) 연결과 웹 검색 허용

- 선택지: TEXT 응답에 `decision`·`menu`·`decision_reason` 추가, 사진은 기존 Celery Job 확장, 호출부에서 `allow_external=False` 명시, 알레르기 조건엔 웹 제안 금지. 3건 제출 포함 여부·dev 플래그
- audit 추천: 안1
- 담당: 안지성. 이 문서에 올린 내용대로 명세에 반영한다
- 자세히: [findings](../../audit/findings.md)

> **내 의견** (안지성)
> - 고른 안: 안1 + 조건
> - 이유: 기존 Recognition 검색·추천 개선을 보존하면서 메뉴명·자연어·완성 음식 사진 입력에 같은 메뉴 판정 정책을 적용한다. 설계 의도는 "DB 우선 조회, 같은 메뉴가 없으면 허용 조건에 따라 자동 외부 검색"이며, 사용자에게 매번 수동 웹 검색을 요구하는 방식은 최종 목표가 아니다. TEXT 응답에 `decision`·`menu`·`decision_reason`을 전달하는 계약과, 사진 입력은 기존 Celery Job 확장 방식으로 협의한다.
> - 우려·추가로 필요한 정보: `allow_external` 기본값은 False를 제안하고, 외부 검색을 허용하는 정상 경로는 명시적으로 True를 넘긴다. 알레르기·제외 조건에 웹 제안을 하지 않는 기존 제한은 유지한다. 외부 검색은 한 번에 평균 약 23초가 걸리므로 비동기 처리 가능 여부를 김민과 확인한다. 이번 제출에서 기존 미리보기(`menu-plans`) 경로를 쓴다면 임시 구현으로 기록한다. dev 플래그(`TEXT_RECOGNITION_ENABLED`·`AGENT_MENU_PLANNING`)는 인프라 담당 확인이 필요하다.

#### G16. 미검수 자동 생성 계획으로 조리 시작(가라아게 시연은 DB 미등록 외부 레시피)

- 선택지: ① 시연 메뉴만 허용(플래그·표시 문구) ② 검수된 레시피만 ③ 현행 유지
- audit 추천: ①
- 담당: 공동: 안지성(시연 계획 생성·허용 범위)·한부용(Cooking 시작 검사), 다르면 안지성 조율. 안전 항목. 안지성 쪽은 이 문서에 올린 내용대로 반영했다(D-006)
- 자세히: [findings](../../audit/findings.md)

> **내 의견** (안지성) — 이번 제출 범위에 한정한 의견. **한부용 개별 안전 승인 필요**
> - 고른 안: ①
> - 이유: 사전 생성·사람 검수를 거친 시연 계획은 명시적 안전 승인 후 실행한다. 검수된 일반 레시피는 승인된 실행 조건에 따라 처리하고, 미검수 자동 생성 계획은 미리보기로 제공한다. 시연 계획은 레시피 ID·버전·계획 지문을 확인한다. 시연이라는 이유로 D-002와 G3 안전 조건을 면제하지 않는다. 장기적으로는 자동 생성 계획을 검증해 실행 가능한 범위에서 서비스하는 방향을 유지하며, 작업 단위 실행 허용은 제출 이후 개선 후보로 분리한다.
> - 우려·추가로 필요한 정보: 대표 시연 가라아게 레시피는 팀과 확정이 필요하다(2절 2-1, 기록 2개). 검수 데이터가 있으면 우선 활용하도록 제안하며, `auto_generate`가 검수 데이터를 건너뛰는 동작(`nodes.py:43`)을 협의 대상으로 올린다.

#### G3 (생성기 연동). 자동 생성 정책이 `min_elapsed_sec=0` 고정(`autogen.py:415`). 최소 시간 결정 시 Planning 생성기 쪽 변경 가능 여부

> **내 의견** (안지성) — **한부용 개별 안전 승인 필요**
> - 고른 안: 생성기 변경 가능
> - 이유: 승인된 안전 최소 시간 정책값을 Planning 생성기에 반영할 수 있다(정책 생성 위치 main `autogen.py:415`, WIP `autogen.py:537`). 적용 대상은 실제 가열 작업, 기산점은 가열 시작 시각으로 하는 방향을 제안한다.
> - 우려·추가로 필요한 정보: Cooking `validator.py:85`가 자동 생성 정책의 0이 아닌 `min_elapsed_sec`를 `GENERATED_POLICY_MISMATCH`로 거부하므로 Cooking 검증(한부용)의 동시 변경이 필요하다. 실제 적용 작업·시간값·기산 이벤트는 팀 안전 결정에 따르며 Planning이 임의로 시간값을 만들지 않는다. 시간 경과만으로 식품 안전을 확정하지 않는다.

#### D-001 담당 확인. `autogen.py`·`recommendation/engine.py`·`policy.json`의 측정 요구 제거 담당이 안지성이 맞는지(decisions.md 담당표 '확인 필요')

> **내 의견** (안지성)
> - 고른 안: Planning 쪽은 안지성 담당. Recommendation 파일은 수정 대상 제외 요청
> - 이유: Planning의 중심온도 측정 요구 제거(`autogen.py` 안전 게이트, `test_autogen.py`)와 Planning WIP의 온도계 분기(#149·#152)는 안지성이 맡는다. `recommendation/engine.py`·`policy.json`은 키워드 `minimum_c`가 `minimum_core_use`(핵심 재료 최소 사용 수, `policy.json:11-12`, `engine.py:271-284`)에 걸린 것으로 중심온도와 관계없다. 이 판단은 STEP 1~4 보고서 이후의 후속 조사(c7ab52e 코드 읽기) 결과다.
> - 우려·추가로 필요한 정보: Cooking 측정 관련 변경(`schemas.py`·`validator.py`·`engine.py`)은 한부용 담당으로 유지한다. 최종 수정 대상은 승인된 코드 작업 목록에서 확정한다.
> - D-002 반영 방향(확정된 정책의 Planning 쪽 반영 방법): 위험 식재료의 익힘 단계는 기존 `SAFETY_CONFIRMATION` 경로를 쓰고 필수 중심온도 입력 요구를 없앤다. 온도계 보유 여부만으로 조리 계획 전체를 차단하지 않는다. 공식 조리 지침을 근거로 사용자 확인 사항을 안내한다. 사진·외관·색상·경과 시간만으로 내부 익힘과 식품 안전을 확정하지 않는다. 안전 최소 시간은 G3 결정을 따르고, 안전 안내 문구는 관련 담당자 검토를 받는다.

### 4. 다른 파트 항목 의견 (선택)

다른 사람 담당 G에 의견이 있으면 G 번호와 함께 적는다.

> - G10 (안지성): 가전 연동 기능을 유지하는 방향을 제안한다. 가전 설정안 제시 → 사용자 승인 → Mock 설정 전송의 최소 서비스 연동이 가능한지 협의를 요청한다. ThinQ 실제 조회와 Mock 전송은 구분해 표시한다. 현재 앱 세션은 `task_completed`만 받아(`sessions.py:196-197`) 가전 작업이 진행되지 않는다. 최종 연동·제출 범위는 담당자 협의와 팀 승인으로 정한다.
> - G12 (안지성): 조리 중 사진 확인 기능을 유지하는 방향을 제안한다. 사용자 요청 기반 사진 제출 → 이미지 품질 판단 → 재촬영 안내 → 조리 상태 관찰 → 계속 조리·보정 안내 → 판단 불가 시 추가 확인. 현재 Agent 조리 세션은 사진을 `PHOTO_CHECK_UNAVAILABLE`로 거절한다(`sessions.py:140-141`). 사진으로 식품 안전을 확정하지 않는다. 안전 항목이므로 한부용 개별 승인 대상이다.
> - 가전 미승인 처리 (안지성): 안전하게 가능한 경우 수동 조리 안내를 우선하고, 조리 방법 자체가 바뀌어야 하는 경우 재계획한다. 현재 Cooking 엔진은 미승인 시 재계획을 요구하므로(`engine.py:124-128`) Cooking 담당(한부용)과 협의가 필요하다.

### 5. 제출

1. 위 칸을 채운다.
2. `git pull` 후 main에 바로 커밋·push한다(12/12부터 PR 필요 없음). AI로 작업했다면 handoff도 함께 올린다.
3. 한부용이 올린 내용을 임시 개발 명세서에 반영해 `audit/decisions.md`에 기록한다(D-005). 다른 파트와 다르면 팀장 안지성이 조율한다.

- 코드 작업 목록이 채워져 개발을 시작할 때: 이 세션에서 handoff를 쓰고, 코드 저장소에서 **새 개발 세션**을 연다(AGENTS.md 1-7, 에이전트가 시작 프롬프트를 준다).
- 언제든: 막히거나 다른 사람이 정해야 할 것이 생기면 Issue(결정 요청·전달 사항)와 단톡 메시지 초안을 에이전트에게 쓰게 하고, 확인 후 올린다(AGENTS.md 1-5)

## LangGraph 대조에서 나온 내 항목 (12/11, 근거: [LG-mapping](../../audit/reports/LG-mapping.md))

- **설명서 수정**: D-001 반영 9곳(LG:33·195·208·212·236·257·271·283·293). "서버 안전 최소 시간"은 G3 최소 시간 값이 정해지기 전까지 동작하는 기능처럼 쓰지 않는다(자동 생성 계획은 지금 0초).
- **설명서 수정**: 노드 표에 "실제 등록 노드" 열 추가(독립 StateGraph 3개, 13/12/20, interrupt 없음, 대기는 API 재호출).
- **설명서·도면 수정**: Cooking 도면에 없는 분기 2개(완료 의도 → 완료 검증, 진행 중 → 계속 조리), 취향 기반 추천은 "구조화 RECOMMEND에서만 동작"으로, 참고 영상은 별도 `GET /v1/reference-video`로.
- **G16 관련**: `auto_generate`가 켜지면 검수 데이터를 읽지 않는다(`nodes.py:43`). 검수 데이터 우선 여부 제안.
- **확인 요청**: 가전 미승인 시 Agent 엔진은 재계획 요구(`engine.py:124-128`) — LG:180 "수동 조리 안내"와 어느 쪽이 의도인지.

> **내 의견** (안지성)
> - 설명서는 세 상태로 나눠 고친다: **AS-IS**(현재 main 실제 구현), **WIP**(미병합 개선 기능, #146~#152), **TO-BE**(목표 설계·승인 이후 구현). D-001 확정 정책과 실제 코드 반영 상태(main·WIP 모두 아직 측정 게이트 있음)를 구분해 적는다.
> - 등록 노드 수(13/12/20)와 사용자 대기 방식(interrupt 없음, 응답 필드 + API 재호출)은 기준 커밋 00583c3을 명시한다(WIP 77cf1ec에서 `graph.py` 변경 없음).
> - 미연동 기능(가전 승인·Mock 전송, 조리 중 사진 확인, 취향 기반 추천, 참고 영상 연결)은 핵심 기획에서 지우지 않고 TO-BE로 남긴다.
> - 가전 미승인: 4절 의견과 같음(수동 조리 안내 우선, 조리 방법 변경이 필요하면 재계획).
> - 수정본은 안지성 산출물로 따로 낸다. 이번 PR에서는 `sources/` 원본과 다른 담당자 문서를 고치지 않는다.

## 이 파트의 명세

(결정 후 작성: API·필드·상태·오류·화면 등 이 파트가 지켜야 할 계약)

참고: LangGraph 설계 설명서 v1.1과 실제 코드의 대응표·D-001 수정 대상 줄은 [LG-mapping](../../audit/reports/LG-mapping.md).

## 코드 작업 목록

12/12 기준, 코드 `one-shot-one-cook` main `c7ab52e`. 위에서부터 한다. 근거는 [결정표](../../audit/decisions.md)와 [임시 개발 명세서 v0.5](../specs/README.md)다. **지금 가능**은 바로 개발해도 된다. **기다림**은 적힌 사람이 정하기 전에는 구현하지 않는다. 브랜치는 `dev/<이름>-<주제>`로 만든다.

| # | 할 일 | 파일 | 합격 기준 | 근거 |
|---|---|---|---|---|
| 1 | **지금 가능, 먼저**: 단계 카드 필드 이름·자료형·누락 표시와 예시 응답 한 쌍을 이 문서에 올린다(김민·김아현이 기다림. 후보 `title`·`ingredients[{name, amount_text}]`) | 이 문서 | 예시 응답이 있다 | D-007 G2 |
| 2 | **지금 가능, 한부용 1번과 함께**(Cooking 검증기 `validator.py`가 Planning 출력의 `measurement_required`를 검사한다): Planning 측정 요구 제거, 온도계 분기 정리 | `agent/planning/autogen.py`, `agent/tests/test_autogen.py`, WIP 온도계 분기(#149·#152) | 테스트 통과, 측정 단계가 생성되지 않음 | D-001 |
| 3 | **지금 가능**: Planning이 단계 제목·설명·단계별 재료와 분량 생산(원문에 없는 분량은 추정 안 함) | Planning 생성기 | 1번 필드로 출력 | D-006·D-007 G2 |
| 4 | **지금 가능**: `run_menu_request`의 `allow_external` 기본값 False, 허용 경로만 True | `agent/recognition/menu_flow.py` | 기본 호출에서 외부 검색 없음 | D-007 G5 |
| 5 | **지금 가능, 팀장 조율**: G12 조리 중 사진(안지성·김아현 연결 ↔ 김민 Agent 세션 숨김)과 G10 가전 승인(안지성 Mock 연동 유지 ↔ 김아현·김민 숨김)을 정해 이 문서에 올린다. 12/14까지 구현 가능한지(김민 API·Cooking 사진 판단·화면)를 함께 본다. G12를 연결로 정하면 Cooking 사진 판단 구현과 안전 검토는 한부용(원문: "한부용 개별 승인 대상"). G10 가전 미승인 처리(수동 안내 vs 재계획)는 한부용과 협의 | 이 문서 | 조율 결과가 적힘 | G12·G10 |
| - | **기다림**: G3 최소 시간 값(팀 안전 결정), G5 외부 검색 비동기 여부(김민과 정함), G16 대표 레시피(팀 확정) | | | |

## 다른 파트와의 경계

(결정 후 작성: 생산자·소비자, 필드 이름, 전환 순서)
