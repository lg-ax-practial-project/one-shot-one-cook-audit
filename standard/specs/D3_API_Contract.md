# API - Contract

> ⚠️ **임시 개발 명세서 — 최종 아님** (v0.11, 2026-12-14 갱신) · 진행에 따라 계속 최신화한다. 개발은 이 문서를 따르고, 최종 확정 시 공식본인 Notion `개발 명세서`에 반영한다(D-004) · 원문: `sources/20_spec/API_-_Contract.md` · 표시 규칙·임시값 목록은 [README](README.md)
> 이 판은 원문 양식을 유지하고 결정표(`audit/decisions.md`)와 쟁점 목록(`audit/findings.md`)만 반영했다. `〔D-…〕`는 확정, `〔임시·G…〕`는 audit 추천을 임시값으로 넣은 것이다(결정되면 값만 바꾼다).
> - **알려진 차이**: 명세에만 있는 API 10개 〔반영·김민〕(G10: 이번 제출은 가전 등록·조회와 모델별 설정 안내까지, 승인·모의 전송은 후속. 〔D-011〕 팀장: 승인·Mock 전송 유지, 12/14 연동 범위와 Backend 처리는 김민 확인 대기. 참고 영상은 현재 `GET /v1/reference-video`를 쓴다. 나머지는 제출 포함 여부를 항목별로 표시한다)(appliance-candidates, 가전 삭제·상태, preference-options, me/preferences GET·PUT·recipes, sessions/{}/videos(코드는 reference-video), final-photo, utterances)는 제출 포함 여부를 하나씩 정한다. 코드에만 있는 API 〔반영·김민〕(G11: 실제 쓰는 API의 경로·요청·응답·오류를 추가하고 이번 제출 사용 범위를 표시한다)(questions, voice-intent, cooking-speech, guest-tokens, catalog/appliances, recognitions/text, menu-plans)는 이 문서에 추가 대상이다.
> - 버전 세 층 〔반영·한부용〕(G7, 코드 현행 동작): ① 세션 `plan_version`(앱↔Backend) 시작 0, 계획 재생성 때 +1. ② Agent Cooking `plan_version`(Backend↔Cooking) Backend가 0으로 시작시키면 Cooking이 1로 시작, 상태 변경을 받아들일 때마다 +1. ③ `task_revision` 단계별 시작 0, 그 단계가 바뀔 때마다 +1, 옛 revision 결과는 `STALE_CHECK_RESULT`로 거절. 앱 동작 하나가 Cooking 이벤트 여러 개가 될 수 있어 ①과 ②는 분리한다. 이 문서의 `plan_version`은 ①이다.
> - 기준 인분 〔임시·G4〕: 세션 생성 요청에 `base_servings`(정수 1–20)와 출처를 추가한다. 화면 선택지(1·2·3·4·6)와 범위 통일은 결정 대기. 김민 제출은 "상세 계획 생성 때만 받는다, 입력 범위는 김주원·김아현과 합의"로 이 줄과 다르다. 김주원 제출 뒤 정리한다.
> - 단계 카드 〔반영·안지성〕(G2) Planning이 단계 제목·상세 설명·단계별 재료와 분량을 만든다. 작업 분류용 Planning `label`은 화면 제목으로 쓰지 않고 원문에 없는 단계별 분량은 추정하지 않는다. 〔반영·김민·김아현〕 Backend는 이 값을 같은 `task_id`로 그대로 전달하고 기존 `label`은 유지하며, 화면은 카드에 표시한다. 〔D-012〕 필드 확정(코드 #158): `title`(최대 30자, 없으면 null)·`ingredients[{name, amount_text}]`(최대 30개, 없으면 빈 배열, `amount_text`는 null 가능), 예전 세션은 `title=null`·`ingredients=[]`. 남은 것: 재료 분할·재사용 표시 규칙.
> - 메뉴 인식 〔반영·안지성〕(G5) 메뉴명·자연어·완성 음식 사진에 같은 메뉴 판정 정책을 적용한다. DB를 먼저 조회하고 같은 메뉴가 없으면 허용 조건에 따라 자동 외부 검색한다. 알레르기·제외 조건에는 웹 제안을 하지 않는다. 〔반영·김민〕 기존 TEXT 응답에 `decision`·`menu`·`decision_reason`을 추가하고, 완성 음식 사진은 기존 작업 결과에 판정과 후보를 담는다. 외부 검색은 명시적으로 허용된 경우에만 한다(`allow_external` 기본값 False, 허용 경로에서 True를 넘김 — 안지성 제안과 같음). 남은 것: 외부 검색 비동기 처리 여부(안지성·김민).
> - 공식본은 Notion 〔D-003〕, 진행 중 개발 기준은 이 문서 〔D-004〕. OpenAPI 〔반영·김민〕(G1): 위 결정을 반영한 **뒤에** 라우터에서 `openapi.json`을 재생성하고 CI에서 차이를 검사한다.
> - 오류 코드 〔반영·김민〕(G13): 현재 API 동작 기준으로 오류별 앱 대응, `Idempotency-Key`가 필요한 요청, 사진 처리·이력 저장 동의를 명시한다. 확정된 안전 변경은 결정표를 따른다. 〔임시·G13〕 11장 표 추가 후보: `SAFETY_CONFIRMATION_REQUIRED`, `GUEST_DISABLED`, `FEATURE_DISABLED`, `SAFETY_MINIMUM_UNMET`(G3 최소 시간 값이 정해진 뒤).


# 원샷원쿡 개발 계약 v1.1 — 최종 합의안

2026-12-02 | 팀 승인 전 제안본 | D3 API·Agent·검증

## 1. 목적과 문서 기준

Flutter·FastAPI·LangGraph 담당자가 독립적으로 개발하고 통합할 수 있도록 입출력과 상태 변경 책임을 고정한다. 기존 API 29개와 EVT-01~13을 유지한다. 1차-A는 개발 순서이며 최종 출시 범위가 아니다.

- 공통 개발 기준: 이 문서(API-CONTRACT.md). 내부 호출은 AGENT-CONTRACT.md.
- 실제 타입: 동봉 schemas.py, agent_contract.py 초안 → 팀 저장소 반영 → FastAPI 라우트에서 OpenAPI 생성. OpenAPI와 문서가 충돌하면 병합하지 않고 계약을 먼저 수정한다.
- D3 v2는 상세 예시·화면 참고용이며 충돌 시 승인된 최신 계약을 우선한다. D1 v4와 D2 원본 대조는 팀이 수행한다.
- 12/3 팀 승인 전에는 수치·정책을 확정된 사실로 간주하지 않는다.

## 2. 범위·개발 순서·시드 데이터

1차-A 7개로 핵심 흐름(계획 → 조리 → 사진 판단 → 보정 → 완료)을 먼저 잇고, 1차-B 13개를 붙입니다. 1차-A는 통합 순서일 뿐 최종 출시 범위가 아닙니다.

| 단계 | API | 목표 |
| --- | --- | --- |
| 1차-A (7) | 01 · 04 · 02 · 23 · 03 · 05 · 06 | 시드 ID만으로 핵심 조리 흐름 연결 |
| 1차-B (13) | 11 · 12 · 13 · 14 · 08 · 09 · 15 · 10 · 16 · 22 · 27 · 07 · 29 | 동의·가전·메뉴·취향·재계획·저장·이력·종료 연결 |
| 2차 (7) | 20 · 21 · 17 · 18 · 24 · 25 · 26 | 링크·사진 메뉴 입력, 기본 취향, 영상, 음성, 실제 가전 상태 |
| 선택 (2) | 19 · 28 | 다음 조리 취향 저장, 완성 사진 |

**진행 순서** — 스키마 없이 엔드포인트를 먼저 만들지 않습니다.

| 순서 | 작업 | 담당 (제안) | 목표일 |
| --- | --- | --- | --- |
| 1 | 6장 코드를 `schemas.py`에 반영 | 김민 (검토 안지성·김아현) | 12/2 |
| 2 | 1차-A 라우트 + 스텁(고정 응답), OpenAPI 생성 | 김민 | 12/3 오전 |
| 3 | OpenAPI로 Flutter 모델 생성, 스텁 서버로 화면 연결 | 김아현 | 12/3 |
| 4 | 10장 Agent 함수를 스텁 대신 연결 (처음에는 Mock 판단) | 안지성·김민 | 12/4 |
| 5 | 13장 계약 테스트 자동화 | 한부용 | 12/5 |
| 6 | 1차-B 연결 후 배포 환경 전체 흐름 검증 | 전원 | 12/9 |

**고정 시드 데이터** — 개발·테스트 환경에만 넣습니다(담당 강건).

| 종류 | ID | 값 |
| --- | --- | --- |
| 사용자 | `user_demo_01` | 동의 완료, 가전 2개 등록. 토큰은 환경변수 `DEMO_TOKEN_01` |
| 사용자 | `user_demo_02` | 소유권 404 테스트용. 토큰 `DEMO_TOKEN_02` |
| 레시피 | `rcp_curry_v1` | 카레, 규칙 `curry-r0-mock`(`verified: false`) |
| 레시피 | `rcp_karaage_v1` | 치킨 가라아게, 규칙 `karaage-r0-mock`(`verified: false`) |
| 가전 | `app_ind_01` | `DEMO-IND-01`, induction, `link_mode: mock` |
| 가전 | `app_oven_01` | `DEMO-OVEN-01`, oven, `link_mode: mock` |

시드의 시간·분량·설정 범위는 Mock이며 실제 조리에 쓰지 않습니다. 검증 레시피가 확정되면 규칙 버전을 올리고 `verified: true`로 교체합니다(9장).

## 3. 공통 통신 규약

모든 API에 적용합니다. 초안에서 값이 비어 있던 항목은 12장 확정값을 함께 적었습니다.

| 항목 | 계약 |
| --- | --- |
| 경로·메서드 | `/v1`. GET 조회, POST 접수·변경, PUT 전체 교체, DELETE 삭제 |
| 인증 | `Authorization: Bearer <token>`. 사용자 ID는 서버가 토큰에서 결정. `X-Demo-User`는 `APP_ENV=local`에서만 동작 |
| 소유권 | 남의 리소스는 404. 매 요청 서버에서 검증 |
| 형식 | JSON. 사진만 `multipart/form-data`. GET·DELETE는 본문 없음 |
| ID | 불투명 문자열, 서버 발급. 단 `event_id`와 `Idempotency-Key`는 앱이 UUID v4로 발급 |
| 시간·단위 | UTC ISO 8601, 기간은 정수 초 `_s`. 온도·화력은 `unit` 필드를 따름 |
| 필드 | snake_case. 배열은 비어 있어도 `[]`, 해당 없는 nullable 값은 `null`. 응답에서 필수 필드는 생략하지 않음. 요청의 선택 필드는 생략 가능 |
| 멱등성 | POST·PUT은 `Idempotency-Key` 필수. 범위는 사용자+메서드+경로+키, 같은 요청이면 최초 응답 재사용. multipart는 파일 SHA-256까지 비교. **보존 24시간** |
| 키 충돌 | 같은 키에 다른 내용이면 409 `KEY_CONFLICT`. 앱은 자동 재전송하지 않고 로그를 남긴 뒤 최신 상태를 조회 |
| 재시도 | 503·타임아웃은 같은 키로 재시도(최대 3회, 1·2·4초 간격). 내용을 고치면 새 키. 큐 등록 전 확실히 실패한 접수만 캐시하지 않음. 접수 성공 여부 불명은 기존 키로 조회·복구 |
| 버전 | `plan_version` = **세션 상태 버전**. 생성 시 0, 상태 변경 트랜잭션 1건당 +1. 조회와 단순 사진 접수는 올리지 않음 |
| 버전 충돌 | 변경 요청은 화면이 본 버전을 보냄. 다르면 409 `VERSION_CONFLICT` → API-02 재조회, 자동 재실행 금지. 멱등 키 확인이 버전 검사보다 먼저 |
| 비동기 | 계획·사진·메뉴 인식은 202 + `job_id`. 작업 조회의 HTTP 200은 조회 성공일 뿐 작업 성공이 아님 |
| 페이지 | `limit` 기본 20(1~100), `offset` 기본 0, 응답에 `total` |
| 오류 | `{"error": {"code", "message", "details"}}`. 앱은 `code`로 문구를 고르고, 서버가 만든 조리 안내는 존댓말로 그대로 표시 |
| 가전 | `link_mode`(real·mock·manual)와 `send_status`를 구분해 화면에 표시. 원격 가열 시작 금지 |
| 호환성 | 새 응답 필드 추가는 허용, 기존 필드의 의미·타입 변경은 금지. 모르는 상태·행동 Enum을 받으면 진행·전송을 멈추고 API-02 재조회. 표시용 값만 기본 문구로 대체 |
| 요청 제한 | 사용자당 분당 120회, 사진 업로드는 분당 10회. 초과 시 429 `RATE_LIMITED` |

## 4. 공통 Enum

Flutter·FastAPI·LangGraph는 아래 문자열만 씁니다. ★는 v1에서 추가한 값입니다.

| 필드 | 허용값 |
| --- | --- |
| session.state | planning, plan_failed, ready, cooking, finished, saved, cancelled |
| session.hold | none, safety, waiting_answer, waiting_setting |
| task.state / task.kind | pending, active, done / user_action, appliance, wait |
| done_condition.type | time_elapsed, user_confirm, safety_check |
| job.type / job.status | plan, photo_check, menu_recognition / queued, processing, waiting_input, completed, failed |
| plan stage | loading_recipe, applying_preferences, checking_appliances, building_timeline |
| judgement | NORMAL, ADJUST, UNKNOWN |
| unknown_reason | DARK, BLUR, STEAM, TARGET_MISSING, NOT_VISIBLE_IN_PHOTO, EXTENSION_LIMIT ★ |
| next_action | GO_NEXT, KEEP_COOKING, RETAKE, ANSWER_QUESTION, MEASURE, STOP_FOR_SAFETY. `MEASURE`는 값을 유지하고 뜻을 "사용자 직접 확인"으로 바꾼다 〔임시·G3〕 |
| safety.level | caution, stop |
| release_check ★ | HEAT_OFF, NO_SMOKE, NO_FLAME, PAN_REMOVED |
| safety_check.method ★ | ~~temperature_measure~~ 삭제 〔D-001·D-002〕, `user_confirmation` 추가 〔임시·G3〕, cut_check, appliance_completion |
| safety_check.status ★ | pending, satisfied, failed |
| answer_kind | yes_no, choice |
| link_mode / send_status | real, mock, manual / not_sent, sent, mock_sent, failed, unknown |
| setting.state / decision | proposed, approved, rejected / approve, reject |
| appliance.source / connection | thinq, virtual_customer_db, catalog / connected, not_connected |
| appliance.category | induction, oven, microwave, airfryer (지원 모델 확정 전 임시) |
| taste / preference.source | low, normal, high / recipe_saved, user_default, base_recipe, previous_session |
| alert.kind | task_start, task_end, mid_action, parallel_start |
| change.source | photo_check, user_request, setting_change |
| cancel reason | user_stop, safety |
| event type | task_completed, answer_submitted, setting_decided, task_started, heating_started, time_extension_requested, safety_acknowledged, safety_reported ★, photo_result_acknowledged ★ (EVT-13 `safety_check_submitted`는 삭제 〔D-001·D-002〕〔임시·G3〕, 아래 표 참고) |
| intent | STEP_CONTROL, STATUS_QUERY, VISION_CHECK, TIME_ADJUSTMENT, COOKING_QA, PREFERENCE_UPDATE, SAFETY_REPORT, UNSUPPORTED |
| client_action | NEXT, PREV, REPEAT, OPEN_CAMERA, CONFIRM_EXTENSION, CONFIRM_PREFERENCE_SAVE, SHOW_SAFETY, NONE |

`EXTENSION_LIMIT`은 보정이 필요하지만 허용 연장 범위를 넘어 적용하지 못한 경우입니다(8장). `cut_check`는 규칙이 허용한 메뉴에서만 쓰고, 닭고기는 사용자 안전 확인만 인정합니다(9장) 〔D-001·D-002〕.

## 5. API 목록

API ID는 D3 v2와 같습니다. `?`는 생략 가능한 입력이고, 타입 기준은 코드 `backend/app/schemas/contracts.py`이고 `openapi.json`은 코드에서 생성한 결과물입니다. CI가 둘의 차이를 검사합니다 〔반영·한부용〕(G6, 김민 G1과 같음). 1차-A는 6장도 참고합니다.

| ID | 단계 | Method / Path | 요청 핵심 | 성공 응답 |
| --- | --- | --- | --- | --- |
| 01 | A | POST /v1/sessions | recipe_ids\(1\~2\), servings, preferences, appliance_ids\(\), input? | 202 CreateSessionResponse |
| 04 | A | GET /v1/jobs/{job_id} | - | 200 Job |
| 02 | A | GET /v1/sessions/{id} | - | 200 Session |
| 23 | A | POST /v1/sessions/{id}/start | plan_version | 200 Session |
| 03 | A | POST /v1/sessions/{id}/events | event_id, type, plan_version + 유형별 필드 | 200 EventResult |
| 05 | A | POST /v1/sessions/{id}/photos | multipart photo, task_id, plan_version, retake_of_job_id? | 202 JobAccepted |
| 06 | A | POST /v1/sessions/{id}/finish | plan_version | 200 FinishResponse |
| 11 | B | GET /v1/me | - | 200 Me |
| 12 | B | POST /v1/me/consents | version, items{privacy, history_storage, test_photo_storage} | 201 version, agreed_at |
| 13 | B | GET /v1/appliance-candidates | - | 200 source, items\(Candidate\) 〔D-011〕 S02 화면 보류로 앱 호출 경로 없음. 13·14·08·09·15의 제출 포함 여부는 김민 확인 대기(API 자체는 유지) |
| 14 | B | GET /v1/appliance-models | category? | 200 items\(Model\) |
| 08 | B | POST /v1/user-appliances | model_code, source, candidate_id? | 201/200 Appliance |
| 09 | B | GET /v1/user-appliances | - | 200 items\(Appliance\) |
| 15 | B | DELETE /v1/user-appliances/{appliance_id} | - | 204 |
| 10 | B | GET /v1/recipes | q | 200 items\(Recipe\), suggestions\(Recipe\) |
| 16 | B | GET /v1/preference-options | recipe_ids(콤마), from_session_id? | 200 servings, recipes\(PreferenceOptions\) |
| 22 | B | POST /v1/sessions/{id}/replan | plan_version, servings?, preferences? | 202 CreateSessionResponse |
| 27 | B | POST /v1/sessions/{id}/save | plan_version | 201/200 session_id, state, plan_version, saved_at |
| 07 | B | GET /v1/sessions | state=saved, limit?, offset? | 200 items\(HistoryItem\), limit, offset, total |
| 29 | B | POST /v1/sessions/{id}/cancel | plan_version, reason | 200 session_id, state, plan_version, notice |
| 20 | 2차 | POST /v1/menu-recognitions | JSON kind=link,url / multipart kind=ingredients_photo·dish_photo, photo | 202 JobAccepted |
| 21 | 2차 | POST /v1/recipe-recommendations | ingredients\(\) | 200 items\({recipe\_id, label, match\_ratio, used\[\), missing\(\)}] |
| 17 | 2차 | GET /v1/me/preferences | - | 200 servings_default, taste |
| 18 | 2차 | PUT /v1/me/preferences | servings_default, taste | 200 동일 구조 |
| 24 | 2차 | GET /v1/sessions/{id}/videos | - | 200 status, items\(Video\) |
| 25 | 2차 | POST /v1/sessions/{id}/utterances | text, stt_confidence?, current_task_id?, plan_version | 200 UtteranceResult |
| 26 | 2차 | GET /v1/user-appliances/{appliance_id}/status | - | 200 appliance_id, link_mode, available, state?, remaining_s?, updated_at? |
| 19 | 선택 | PUT /v1/me/preferences/recipes/{recipe_id} | taste, confirmed=true | 200 recipe_id, taste |
| 28 | 선택 | POST /v1/sessions/{id}/final-photo | multipart photo, plan_version | 201 photo_url, plan_version |

**API별 규칙**

- **API-01**: 사용자당 진행 중 세션 1개. `preferences`는 recipe_id별 taste map. 실제 조리 시연 환경(APP_ENV=demo)에서 `verified: false` 규칙의 레시피는 `PLAN_RULE_MISSING`으로 실패
- **API-05·20·28**: JPEG·PNG·WebP, 5MB. API-05는 active task만, 재촬영은 새 job·새 키. 카메라는 사용자 요청으로만 열기
- **API-22**: plan_failed·ready에서만. preferences는 메뉴별 객체 단위 교체, 생략한 메뉴는 유지. 메뉴 자체를 바꾸려면 취소 후 새 세션
- **API-13·15**: ThinQ 우선, 실패 시 가상 고객 DB(출처 표시), 둘 다 실패하면 503. catalog 가전은 미연동. 진행 중 세션이 쓰는 가전은 제외 금지
- **API-10·16**: 미지원 메뉴는 `suggestions`. 기본값 우선순위: 재조리면 이전 세션, 아니면 메뉴별 저장 → 사용자 기본 → 기준 레시피
- **API-25**: 일반 발화는 상태 변경 없음. SAFETY_REPORT만 서버가 EVT-11 처리기를 호출하고 올라간 `plan_version`과 `SHOW_SAFETY`를 반환(유일한 예외)
- **API-27·28**: finished·saved에서만. 이미 저장한 세션은 버전 증가 없이 기존 결과를 200으로 반환
- **API-29**: planning·plan_failed·ready·cooking에서 가능. 서버는 기기를 끄지 않고 직접 끄라는 `notice`를 반환. 취소 후 도착한 작업 결과는 적용하지 않음

## 6. 스키마 및 실제 API 구현

`schemas.py`는 1차-A 모델 초안이다. 라우트에 request/response model, 202/200 등 상태 코드, 공통 오류 모델을 연결한 뒤 `/openapi.json`을 생성한다. multipart는 UploadFile + Form으로 선언하며 plan_version은 0 이상. FastAPI RequestValidationError 및 HTTPException을 공통 오류 envelope로 변환한다(422 INVALID_INPUT 등). API-20의 세션 없는 JobAccepted.plan_version은 null. B/2차의 상세 모델은 해당 작업 착수 전에 확정한다. 모든 응답의 nullable 필드는 명시한다. `extra=forbid`는 미등록 필드 거부이며 엄격 타입·업무 규칙 검증을 대체하지 않는다.

## 7. 이벤트 계약

앱 이벤트는 모두 API-03으로 보내고, 서버는 공통 Backend 서비스에서만 상태를 바꿉니다(라우트나 Agent가 DB를 직접 수정하지 않음). 같은 `event_id`는 같은 내용일 때만 최초 결과를 재사용하고, 내용을 바꾸면 `event_id`와 멱등 키를 모두 새로 만듭니다.

| ID / type | 주체 | 추가 입력 | 효과 | 허용 상태 |
| --- | --- | --- | --- | --- |
| EVT-01 task_completed | 앱 | task_id, confirm_unmet, safety_confirmed? 〔D-001·D-002〕 | 완료 조건 검증 → 단계 완료, 다음 작업 활성화 | cooking, hold=none |
| EVT-02 answer_submitted | 앱 → Agent | task_id, job_id, question_id, answer | `waiting_input` 작업 재개. 같은 질문에 두 번째 답은 409 `INVALID_STATE` | cooking |
| EVT-03 setting_decided | 앱 | task_id, setting_id, decision, values? | 범위 검증 → 승인·거절. 승인된 정확한 값만 전송. 값이 바뀌면 재승인 필요 | cooking, hold=none |
| EVT-07 task_started | 앱 | task_id | 선행 조건 확인, `actual_start_at` 기록 | cooking, hold=none |
| EVT-08 heating_started | 앱 | task_id, appliance_id | `heating_started_at` 기록, 이 작업의 가열 시간은 이 시각 기준 〔반영·한부용〕(G9) | cooking, hold=none |
| EVT-09 time_extension_requested | 앱 | task_id, extra_s(30~600), origin | 잔여 허용 연장 안이면 현재 작업 시간만 연장(후속 일정 재계산 없음) 〔반영·한부용〕(G9). 넘으면 422 | cooking, hold=none |
| EVT-10 safety_acknowledged | 앱 | safety_id, resolution, confirmed_checks\(\), task_id?, job_id? | `resolved`: `release_checks`를 모두 확인해야 보류 해제. `stop_cooking`: 서버가 같은 트랜잭션에서 세션 취소 | hold=safety |
| EVT-11 safety_reported ★ | 앱 · 서버 내부 | task_id?, report_text?, utterance_id? | 공통 안전 처리기로 즉시 `hold: safety`. 음성(API-25)·사진 판단도 같은 처리기 사용 | cooking (이미 safety면 멱등) |
| EVT-12 photo_result_acknowledged ★ | 앱 | task_id, job_id | 해당 job을 `active_jobs`에서 해제. 아직 진행 중이면 `failed`/`STALE_JOB`으로 종결하고 늦은 결과는 버림 | cooking |
| ~~EVT-13 safety_check_submitted~~ | - | - | **삭제** 〔D-001·D-002〕〔임시·G3〕. 안전 확인은 EVT-01 `safety_confirmed: true`로 보낸다 | - |

**내부 이벤트** (앱이 보낼 수 없음): EVT-04 `photo_submitted`(task_id, job_id) · EVT-05 `plan_revised`(task_id, job_id?, source, changes\(\), rule_version) · EVT-06 `session_finished`(actual_duration_s).

**규칙**

1. 상태 변경 1건에 이벤트가 여러 개 기록돼도 `plan_version`은 한 번만 올립니다.
2. `hold: safety` 동안에는 EVT-10·11과 API-29만 허용하고, 나머지는 409 `SAFETY_HOLD`입니다.
3. 일반 완료 조건(시간·사용자 확인)이 남아 있으면 409 `CONDITION_UNMET` → 사용자가 동의하면 새 `event_id`·새 키로 `confirm_unmet: true`. `safety_check`와 선행 작업은 우회할 수 없고 409 `PREREQUISITE_UNMET`입니다.
4. 가전 전송은 `setting_id` + 값 해시로 실행 기록을 남겨, 같은 승인이 두 번 전송되지 않게 합니다. 전송 결과가 불확실하면 자동으로 다시 보내지 않고 `unknown` + 확인 안내를 표시(기기 상태 확인 전 수동 재전송 금지)합니다.
5. **음성의 유일한 예외**: API-25가 SAFETY_REPORT로 분류되면 서버가 EVT-11을 직접 처리하고 `SHOW_SAFETY`와 올라간 버전을 돌려줍니다. 앱은 EVT-11을 다시 보내지 않습니다. 사용자가 화면에서 직접 신고할 때만 앱이 EVT-11을 보냅니다.

## 8. 상태·비동기·동시성 규칙

서버가 유일한 상태 기준이고, 앱은 세션 `state`·`hold`와 `active_jobs`를 기준으로 화면을 복원합니다.

**전이**

- Session: `planning` → `ready` 또는 `plan_failed` → (replan) `planning`; `ready` → `cooking` → `finished` → `saved`. `planning`·`plan_failed`·`ready`·`cooking`에서 `cancelled` 가능. 취소된 세션은 다시 활성화하지 않음
- Job: `queued` → `processing` → `waiting_input` 또는 `completed`·`failed`; `waiting_input` → `processing`. 종료된 작업을 다시 돌리려면 새 job. Celery 내부 재시도는 같은 job

**확정 수치**

| 항목 | 값 |
| --- | --- |
| 앱 폴링 | 2초, 포그라운드에서만. `waiting_input`·종료 상태에서 중단, 답변 후 재개 |
| 사진 판단 | Celery 시도당 제한 45초, 같은 job 재시도 최대 2회, 전체 90초 초과 시 `ANALYSIS_TIMEOUT`. 앱은 60초가 지나면 \(사진 없이 계속\) 제공 |
| 계획 생성 | 전체 300초 초과 시 `PLAN_TIMEOUT` (NFR-01 최대 5분) |
| 동시 작업 | 사용자당 계획 작업 1개. 세션당 진행 중 사진 작업 최대 2개, **task당 1개**. 같은 task에 새 사진이 오면 이전 작업의 일반 반영 권한을 취소하고 `STALE_JOB`으로 종결 |
| 재촬영 | 최초 촬영 이후 task당 연속 최대 2회. 초과하면 `ANSWER_QUESTION` 또는 `MEASURE`(직접 확인)로 전환하고, 근거가 없으면 UNKNOWN 유지 |
| 답변 대기 | 시간 제한 없음. 답하거나 EVT-12로 포기할 때까지 유지 |

**복원**: API-11 → API-02 → `active_jobs` 각각 API-04. `waiting_input`이면 질문을 다시 표시하고, 확인하지 않은 완료 결과는 보여준 뒤 EVT-12로 해제합니다. `active_jobs`에는 진행 중 작업과 사용자 확인 전의 완료 사진 작업이 들어갑니다.

**사진 결과 적용** (Backend, 세션 행 잠금 `SELECT … FOR UPDATE` 안에서 한 번에)

1. 세션이 `cooking`인가? 아니면 `STALE_JOB`.
2. 대상 task가 아직 `active`인가? 아니면 `STALE_JOB`.
3. 이 job이 해당 task의 최신 사진이고 EVT-12로 포기되지 않았는가? 아니면 `STALE_JOB`.
4. 제출 후 **같은 task**의 내부 `task_revision`이 바뀌었는가? (시간·설정·가열 시작·규칙·안전 확인 등 판단 기준 변경 시 증가) 바뀌었으면 `STALE_JOB`. 다른 task만 바뀌었으면 현재 상태로 다시 계산해 적용합니다.
5. Agent가 제안한 변화량(`delta_s`)을 `cooking_core`로 검증합니다. 잔여 허용 연장 안이면 적용하고 실제 전후 값을 `changes`에 기록합니다.
6. 잔여 범위를 넘으면 **부분 적용하지 않고** `judgement: UNKNOWN`, `unknown_reason: EXTENSION_LIMIT`, `next_action: MEASURE`, `changes: []`로 바꿉니다. 부분 연장으로 "다 됐다"고 오해하게 만들지 않기 위해서입니다.
7. job 결과 확정, 계획 변경, 이벤트 기록, 상태 변경 시에만 버전 +1을 같은 트랜잭션에서 커밋합니다. `job_id`에 유니크 제약을 걸어 두 번 적용되지 않게 합니다.

**예외 — 안전 신호**: `safety.level: stop`은 위 2~4번에서 `STALE_JOB`이 되더라도 세션이 `cooking`이면 보류를 걸고 안내합니다. 오래된 일반 보정은 버리되 위험 신호는 버리지 않습니다.

**알림**: 최신 Session을 받으면 `alerts` 전체를 교체하고 지난 시각은 빼고 예약합니다. 안전 보류 중에는 일반 알림을 멈추고, 완료·취소 시 전부 취소합니다. 로컬 알림은 안내일 뿐 서버 완료나 가전 동작의 증거가 아닙니다.

**앱의 버전 처리**: 자기 버전보다 낮은 Session 응답은 버립니다. job 결과의 `plan_version`이 자기 버전과 다르면 API-02를 다시 읽고, 오래된 일반 판단을 현재 안내로 쓰지 않습니다. 안전 안내는 버전과 상관없이 표시합니다.

## 9. 안전 확인 계약

안전은 두 가지를 따로 다룹니다. **필수 안전 조건**(`safety_check`)은 "이 단계를 끝내려면 무엇을 증명해야 하는가"이고, **안전 보류**(`hold: safety`)는 "위험 신호가 생겨 멈춘 상태"입니다. 둘 다 사진 판단이나 LLM 문장만으로는 충족·해제되지 않습니다(NFR-16).

### 9-1. 필수 안전 조건 (safety_check)

**규칙 DB에 둔 항목** (task별, 담당 강건)

| 필드 | 뜻 |
| --- | --- |
| `check_id` | 예: `karaage_core_temp` |
| `accepted_methods` | 인정하는 확인 방법. 닭고기는 사용자 확인(`SAFETY_CONFIRMATION`) 〔D-001·D-002〕 |
| `threshold` | 안전 최소 시간 `min_elapsed_s`(서버 시각 기준). 안지성은 실제 가열 작업에 적용하고 가열 시작 시각부터 재는 방향을 제안했다. 적용 작업·최소 시간 값·기산 이벤트는 팀 안전 결정 대기이며 최소 시간 값은 비워 둔다. 현행 코드의 0초는 검사가 걸리지 않는 상태다. |
| `threshold_text` | 화면에 보여줄 문장 |
| `source` | 기준의 근거 문서와 URL (공공기관 자료 우선) |
| `verified`, `verified_by`, `verified_at` | 팀이 근거를 확인했는지 |

**충족 절차**

1. 서버는 해당 task의 `done_conditions`에 `SafetyCheckSpec`(인정 방법·기준 문장·상태)을 내려줍니다.
2. 앱이 안전 확인 대화상자("닭고기 속까지 익었는지 확인하세요")를 보여 주고, 사용자가 확인하면 EVT-01에 `safety_confirmed: true`를 담아 보냅니다 〔D-001·D-002〕. 사용자 확인은 자기 보고이며 센서 검증으로 표현하지 않습니다.
3. 서버가 확인 여부와 안전 최소 시간을 검사합니다.
    - 확인 없음 → 409 `SAFETY_CONFIRMATION_REQUIRED`
    - 최소 시간 미달 → 409 `SAFETY_MINIMUM_UNMET`, 남은 시간 안내 (값은 〔임시·G3〕)
    - 충족 → 조건 `satisfied`, 작업 완료
4. 기록(`safety_check_records`): session_id, task_id, check_id, method, 기준값 스냅샷, rule_version, 결과, 주체(user), event_id, 제출 시각.
5. `appliance_completion`은 `link_mode: real` 가전이 API-26으로 완료를 알려왔을 때만 인정하고, `cut_check`는 규칙이 허용한 메뉴에서만 인정합니다. 가전 완료는 조리 안전 그 자체를 증명하지 않으므로 식품 안전 측정 조건 대신 인정하지 않습니다.
6. 사진 판단의 NORMAL은 `safety_check`를 충족시키지 않습니다. 가라아게 사진은 `MEASURE`(직접 확인)로 이 절차를 안내합니다 〔임시·G3〕.

**검증 안 된 규칙**

- `local`·`dev`: `verified: false` 규칙도 작동합니다. 단 `rule_verified: false`가 표시되고 완료 요약은 `safety_confirmed: false` + "검증 전 기준" 메모가 남습니다.
- `demo`: `verified: false` 규칙이 하나라도 있는 레시피는 계획 생성이 `PLAN_RULE_MISSING`으로 실패합니다.
- ~~치킨 가라아게의 닭고기 중심 온도 기준~~ 삭제 〔D-001·D-002〕. 온도 기준값은 쓰지 않는다.

### 9-2. 안전 보류 (hold: safety)

| 단계 | 규칙 |
| --- | --- |
| 발생 | 사진 판단의 `safety.level: stop`, 또는 EVT-11(앱 신고·음성 SAFETY_REPORT). `caution`은 보류 없이 안내만 |
| 보류 중 | Session.`safety`에 메시지와 `release_checks`. 일반 이벤트는 409 `SAFETY_HOLD`, 일반 알림은 중단 |
| 해제 조건 | 신호 종류별 고정 목록. 연기 → `HEAT_OFF`, `NO_SMOKE` / 불꽃 → `HEAT_OFF`, `NO_FLAME` / 기타 → `HEAT_OFF` |
| 해제 | EVT-10 `resolved` + `confirmed_checks`에 `release_checks`가 모두 있어야 함. 빠지면 422 `INVALID_INPUT`(`details.missing_checks`). 화면은 항목별 체크 버튼이며 \(확인\) 한 번으로 해제되지 않음 |
| 해제 후 | 일반 진행 재개 전 가열 작업의 실제 중단·재시작을 사용자 확인으로 기록. 자동 가열 재개·타이머 연장 금지. 아직 시작하지 않은 작업 일정은 재계산하지 않음 〔반영·한부용〕(G9) |
| 중단 | EVT-10 `stop_cooking` → 세션 `cancelled`, "기기를 직접 꺼 주세요" 안내 |
| 문구 | 안전 안내는 신호 종류별 고정 문구를 쓰고 LLM이 자유롭게 생성하지 않음 |

해제 확인은 사용자의 자기 보고입니다. 앱은 이것을 "안전이 확인되었다"고 표현하지 않고, 요약에는 보류가 있었다는 기록(`safety_notes`)을 남깁니다.

## 11. 오류 코드와 앱 복구

앱은 `code`로 복구 동작을 고릅니다. 409는 어떤 경우에도 자동 재전송하지 않습니다. 화면 문구는 D2에서 정합니다.

| HTTP | code | 앱 복구 |
| --- | --- | --- |
| 401 | AUTH_REQUIRED | 토큰 재발급 또는 시작 화면 |
| 403 | CONSENT_REQUIRED | S01 동의 |
| 404 | NOT_FOUND | 이전 화면 |
| 409 | KEY_CONFLICT | 로그 남기고 최신 상태 조회. 자동 재전송 금지 |
| 409 | VERSION_CONFLICT · INVALID_STATE | API-02 재조회 후 화면 갱신 |
| 409 | ACTIVE_SESSION_EXISTS | `details.session_id`로 복원 또는 종료 선택 |
| 409 | CONDITION_UNMET | `details.remaining_s` 안내 → 동의 시 새 event_id·키로 `confirm_unmet: true` |
| 409 | PREREQUISITE_UNMET | 선행 작업·안전 확인 안내. 우회 불가 |
| 409 | SAFETY_HOLD | 안전 안내 표시 → EVT-10 |
| 409 | SETTING_NOT_PENDING · APPLIANCE_IN_USE · INCOMPLETE_TASKS | 최신 상태·남은 task 확인 |
| 413 · 415 | FILE_TOO_LARGE · UNSUPPORTED_TYPE | 압축·JPEG 변환 후 새 키 |
| 422 | INVALID_INPUT | 입력 수정. 안전 해제 누락이면 `details.missing_checks` 표시 |
| 422 | UNSUPPORTED_RECIPE · UNSUPPORTED_MODEL · INVALID_PREFERENCE · APPLIANCE_REQUIRED · CONSENT_INCOMPLETE | 목록·취향·가전·동의 화면으로 |
| 422 | EXTENSION_LIMIT_EXCEEDED | `details.remaining_extension_s` 표시, 사진 확인 제안 |
| 422 | SETTING_OUT_OF_RANGE | `details.key`·`min`·`max`로 슬라이더 복원 |
| 429 | RATE_LIMITED | `Retry-After` 헤더만큼 대기 |
| 503 | QUEUE_UNAVAILABLE | 같은 키로 재시도(3장) |
| 503 | SOURCE_UNAVAILABLE | 지원 모델 목록(API-14)으로 전환 |

**작업 실패 코드** (HTTP 200, `status: failed`): PLAN_RULE_MISSING · PLAN_TIMEOUT · ANALYSIS_FAILED · ANALYSIS_TIMEOUT · STALE_JOB · LINK_UNAVAILABLE. 실패해도 재계획·재촬영·직접 입력·사진 없이 계속 경로가 남고, 사진 없이 계속해도 필수 안전 조건은 우회하지 않습니다.

## 12. 추가 우선 적용 규칙 (v1.1)

| 항목 | 규칙 |
| --- | --- |
| 안전 우선 | 보류 중에는 Worker 결과의 일반 보정·질문 재개도 금지. 안전 신호는 별도 평가하며 새 위험은 기존 해제 확인을 무효화한다. |
| 안전 식별 | 새 위험마다 safety_id 발급. EVT-10은 현재 safety_id와 버전 일치 필요. EVT-11의 안전 신고 자체는 오래된 버전이라도 현재 조리 세션이면 처리; 중복 event_id는 재사용. 취소·완료 후에는 기기 확인 안내만 하고 세션을 재활성화하지 않는다. |
| 안전 알림 | 사진/음성 요청이 서버에 도달하지 않으면 서버 보류를 보장하지 못한다. 앱은 연결 실패 시에도 안전 안내와 직접 기기 확인 경로 제공. |
| 전송 결과 | 실제 전송 불명은 unknown. 실패와 구분하며 기기 확인 전 자동/수동 중복 전송 금지. 외부 API 호출은 DB 트랜잭션 밖에서 실행하고 실행 기록으로 중복 억제. 외부 서비스가 멱등성을 지원하지 않으면 정확히 한 번 전송을 보장한다고 표현하지 않는다. |
| 사진 작업 | 동일 task의 판정 근거 변경은 내부 task_revision으로 감지. 시간 경과로 판정 규칙이 달라지는 경우도 재검증. 다른 작업만 변경되면 현재 상태로 다시 판단(일정 재계산 없음 〔반영·한부용〕(G9)). |
| Job 복원 | job_id·updated_at으로 작업 응답을 비교. 동일 plan_version의 세션 조회는 클라이언트 요청 순서로 오래된 응답 폐기; 변경·작업 완료 후 다시 조회. active_jobs는 미확인 완료 사진도 포함. |
| 분석 한도 | EXTENSION_LIMIT은 부분 보정 금지. MEASURE는 검증된 측정 항목이 있을 때만 사용; 없으면 UNKNOWN + ANSWER_QUESTION 또는 직접 확인 안내(질문 근거도 없으면 UNKNOWN + RETAKE 대신 수동 확인용 MEASURE, check_id=null; 안전 완료 불가). |
| 큐/재개 | DB에 job 접수와 발행 대기 기록을 함께 저장하고 발행 재시도. 추가 답변은 question_id별 중복 방지와 체크포인트 재개 기록으로 한 번 처리. 작업 제한 시간은 대기 입력 시간을 제외한 실행 시간 기준. |
| 세션 복구 | 1차-A 스텁 다음에 API-22·29를 우선 연결해 실패·중단 가능하게 한다. |
| 설정/타이머 | actual_start_at과 heating_started_at 분리. 가열 작업의 타이머는 실제 가열 시작 기준. 안전 보류 해제만으로 기존 타이머 재개 금지. |
| 인증 | 고정 토큰은 제한된 팀 데모용. 공개 서비스에는 사용하지 않으며 토큰을 앱 소스·로그에 커밋하지 않는다. |
| 알림 | 로컬 알림은 예약된 일정 안내이며 OS 권한·절전 정책에 따라 제한될 수 있음. 폴링으로만 최신 일정 복원; 앱 종료 중 새 변경을 즉시 받는다고 보장하지 않는다. |

## 13. 운영값 제안 (팀 승인 필요)

초안 체크리스트의 "확정 필요" 항목을 아래 값으로 정합니다. 기준은 "12/22 시연까지 필요한 만큼만, 가장 단순하게"이고, 12/3 회의에서 승인하면 코드에 반영합니다.

| 항목 | 제안값 | 이유 | 책임 |
| --- | --- | --- | --- |
| 인증 | 시드 사용자별 고정 Bearer 토큰(서버 환경변수), 만료·갱신 없음. HTTPS 필수. 로그인 API는 만들지 않음 **〔D-011로 변경 예정〕: 시연용 가상 사용자 선택 로그인을 김민이 추가(김아현과 인터페이스 협의, 제출 후 반영)** | 요구사항에 회원 가입·로그인이 없음. 토큰 형식만 맞춰 두면 나중에 교체 가능 | 김민·한부용 |
| 실행 환경 | `APP_ENV` = `local` · `dev` · `demo`. `X-Demo-User`는 local만, `verified: false` 규칙은 demo에서 금지 | 개발 편의와 시연 안전을 분리 | 한부용 |
| 멱등 키 보존 | Redis 24시간. 영구 중복 방지는 DB 유니크 제약(세션 저장 1건, job 적용 1건, 설정 전송 1건)으로 따로 건다 | 키는 네트워크 재시도용, 데이터 무결성은 DB가 책임 | 김민 |
| 사진 형식 | 앱에서 긴 변 1600px, JPEG 품질 85로 변환 후 업로드. 서버 허용은 JPEG·PNG·WebP 5MB | 업로드·판단 시간을 줄이고 NFR-02(10초) 확보 | 김아현 |
| 사진 저장 | 비공개 객체 저장소, 앱에는 15분 만료 URL만 제공. 상태 사진 원본 보존 기간은 결정 대기(7일 ↔ D4 처리 후 삭제, audit 추천은 짧은 보존) 〔임시·G15〕(판단 기록·관찰값은 이력과 함께 유지). `test_photo_storage` 동의 사진만 테스트셋 저장소에 복사하고 프로젝트 종료 후 삭제. 완성 사진은 이력과 같이 삭제 | NFR-11, 디버깅에 필요한 최소 기간 | 한부용 |
| 동시 작업 | 사용자당 계획 작업 1개, 세션당 사진 작업 2개, task당 1개 | 병행 메뉴 2개를 넘지 않음 | 김민 |
| 재촬영 | task당 연속 2회 후 추가 질문·직접 확인으로 전환. 코드 기본 3회를 2회로 맞춘다 〔반영·김아현〕(G15) | D1 제안값 | 안지성 |
| 시간 제한 | 사진 판단 90초, 계획 생성 300초, 앱 사진 대기 안내 60초 (8장) | NFR-01·02 | 안지성·김민 |
| STT | 기기 STT(ko-KR) 후 텍스트만 전송. 음성 파일은 서버에 보내거나 저장하지 않음 | 구현이 가장 단순하고 음성 원본 저장 부담 감소(발화 텍스트는 개인정보 포함 가능) | 김아현 |
| 호출어 | 호출어 포함(웹·PWA에만 구현, HTTPS Android Chrome 실기기 검증 대기). 마이크 버튼도 유지 〔반영·김아현〕(G18) | FR-COOK-03 "기술 검증 후 적용" | 김아현 |
| 푸시 | FCM 쓰지 않음. 서버가 계산한 `alerts`로 로컬 알림만 예약 | OS 권한·정책에 따라 예약 알림 제공; 실제 기기 검증 필요 | 김아현 |
| 실시간 갱신 | 폴링만. SSE·WebSocket 쓰지 않음 | 배포·테스트가 단순하고 2초 지연은 조리에 충분 | 김민 |
| 요청 제한 | 사용자당 120회/분, 사진 10회/분 | 폴링 2초 = 30회/분의 네 배 여유 | 김민 |
| 조리 수치·가전 사양 | 검증 자료 확정 전에는 Mock(`verified: false`)만 사용. 카레·가라아게 규칙과 시연 가전 사양은 12/9까지 대표 규칙 확보, 12/11까지 검증 완료 제안 | D1 v4 "미확정 조건은 실제 조리에 적용하지 않음" | 강건 |
| 안전 확인 기록 | 9장 EVT-01 `safety_confirmed` + `safety_check_records` 〔D-001·D-002〕 | 초안의 마지막 미정 항목 | 안지성·김민 |

## 14. 계약 변경과 완료 기준

[contract] PR → 관련 담당자 검토 → 스키마·문서·fixture 동시 수정 → OpenAPI 재생성 → 계약 테스트 → 병합. API는 Backend·Flutter, Agent는 Backend·LangGraph, 상태 변경은 세 담당자가 합의한다. 새 요청 필드 추가도 구버전 서버의 extra=forbid와 충돌할 수 있으므로 서버 우선 배포 또는 버전 협의가 필요하다.

1차-A 완료: 7개 스텁 라우트로 S05→S06→S07→S10→S11 연결. 이후 API-22·29 및 1차-B 통합. 최종 완료: 동의부터 이력까지 실제 배포 E2E, 안전·동시성·스키마 테스트 통과. 테스트 명세는 VALIDATION.md를 따른다.

권장 배치: docs/contracts/{API-CONTRACT.md,AGENT-CONTRACT.md,VALIDATION.md,openapi.json}, backend/app/schemas.py, packages/agent_contract.py, packages/cooking_core/, tests/contract/, tests/fixtures/. 실제 import 경로는 저장소 구조에 맞춰 조정한다. 기존 D3 v2는 참고용 보관.

## 15. 이번 제출 실제 계약 〔반영·김민〕(12/13, D-012)

김민 [backend.md](../parts/backend.md) "백엔드 제출 범위와 실제 계약 (12/13)"을 옮겼다. 근거 코드는 `backend/app/api/main.py`, `backend/app/schemas/contracts.py`, `backend/app/services/recommendations.py`(main `ea98a354` 기준). 위 장과 다르면 이 표가 현재 코드 동작이다.

| 흐름 | 앱 호출과 처리 |
|---|---|
| 동의·세션 | `GET /v1/me`로 동의 상태 조회, `POST /v1/me/consents`로 동의 저장. `POST /v1/sessions`로 계획 접수, `GET /v1/sessions/{session_id}`로 최신 상태 조회. |
| 조리 진행·완료 | `POST /v1/sessions/{id}/start` → `POST /v1/sessions/{id}/events`로 작업 완료 → `POST /v1/sessions/{id}/finish`. 최신 `plan_version`을 보내고, 충돌하면 최신 세션을 다시 읽는다. 익힘 확인 단계 완료에는 `safety_confirmed: true`가 필요하다 〔D-001·D-002〕. |
| 작업 조회 | 202 응답의 `job_id`로 `GET /v1/jobs/{job_id}` 조회. 조회 HTTP 200은 작업 성공과 별개다. `queued`·`processing`은 대기, `waiting_input`은 추가 입력 대기, `completed`는 `result`, `failed`는 `error.code`·`error.message`를 쓴다. |
| 메뉴 입력·인식 | `POST /v1/recognitions/text`는 즉시 응답. 링크·사진은 `POST /v1/menu-recognitions`로 접수하고 작업 결과를 조회한다. 완성 음식 사진 결과는 판정·후보와 다음 행동을 준다(후보마다 `recipe_version` 포함). 외부 검색을 쓰는 메뉴 계획 요청 `POST /v1/menu-plans`는 dev에서 꺼져 있다(G14). |
| 조리 카드 | 세션 `tasks[]`의 같은 `task_id`에 `title`, `ingredients[{name, amount_text}]`. 예전 세션은 제목 null, 재료 빈 배열. 기존 `label`은 설명으로 유지(G2 v1.1). |
| 이력·추천 | `GET /v1/sessions`로 이력 조회. `POST /v1/recommendations`의 `recommendation_set_id`와 `next_cursor`가 있으면 `GET /v1/recommendations/{set_id}?cursor=…`로 다음 페이지. 새 입력을 확정하면 새 추천 결과로 바꾼다. |
| 오류·중복 제출 | 스키마에 헤더가 있는 변경 요청은 UUID v4 `Idempotency-Key`가 필요하다. 같은 작업의 재전송에는 같은 키, 새 작업에는 새 키. 실패는 `error.code`·`error.message`로 처리한다. |

- 저장소: 위 기록은 dev에서 PostgreSQL에 저장된다(G8, 12/13 전환).
- 검증(김민, 12/13): 로컬 SQLite 전체 1,134 passed·4 skipped·3 xfailed, 시험용 PostgreSQL 16 Backend 101 passed(외부 AI는 모의 응답). dev 전체 흐름(생성→조리→익힘 확인→완료→저장→재조회)은 12/13 23:22 김민 시험 통과.
