# D4 DB 모델링 설계서

> ⚠️ **임시 개발 명세서 — 최종 아님** (v0.11, 2026-12-14 갱신) · 진행에 따라 계속 최신화한다. 개발은 이 문서를 따르고, 최종 확정 시 공식본인 Notion `개발 명세서`에 반영한다(D-004) · 원문: `sources/20_spec/D4_DB_모델링_설계서.md` · 표시 규칙·임시값 목록은 [README](README.md)
> 이 판은 원문 양식을 유지하고 결정표(`audit/decisions.md`)와 쟁점 목록(`audit/findings.md`)만 반영했다. `〔D-…〕`는 확정, `〔임시·G…〕`는 audit 추천을 임시값으로 넣은 것이다(결정되면 값만 바꾼다).
> - **저장소 단일화 〔반영·김민〕(G8, 12/12 변경)**: 세션·이력·작업·동의·추천·게스트 인증·요청 중복 방지 기록도 레시피 카탈로그와 같은 PostgreSQL에 저장한다(PR #154 병합, 마이그레이션 `0004_runtime_records`). 기록은 사용자 ID로 연결하고 진행 중 세션은 사용자당 1개다. 전환은 API·워커에 `RECORDS_BACKEND=postgresql`과 같은 `DATABASE_URL`을 넣어 켠다. **dev는 12/13 PostgreSQL로 전환했다**(#167, 〔D-012〕). 기존 SQLite `records`(kind별 JSON, 볼륨 `records:/data`)는 이전·대조 후 백업으로 보존하고, 학원 DB 장애 시 #167을 되돌려 SQLite로 복귀한다. 〔D-013〕 학원 DB 용량 한계로 **12/15 AWS RDS PostgreSQL 16 + pgvector로 이전**한다(학원 DB 전체 덤프 복원, 스키마·테이블 구조는 그대로, 앱은 `DATABASE_URL`만 바뀜). 회원가입·로그인은 후속. 이 문서의 세션·작업 테이블과 `0004` 스키마의 대조는 김민 작성 대기.
> - 세션당 레시피: 이 문서는 1개, D3·코드는 1~2개 → **1~2개**를 따른다 〔임시·G8〕.
> - `safety_check_records`에서 측정값 컬럼(value·unit)은 쓰지 않는다 〔D-001·D-002〕.


# 원샷원쿡 DB 모델링 설계서 v1.2

2026.12.02 · D4 · 초기 구현 기준안 (팀 검토용)

## 1. 설계 기준

- PostgreSQL / SQLAlchemy / Alembic / Pydantic
- 업무 테이블 17개: P0 16개, P1 1개. Checkpointer 내부 테이블 제외.
- 세션당 기준 레시피 1개, 복수 가전·복수 active 단계 허용. 사용자당 진행 중 세션 1개.
- 레시피 원본 버전 고정, 적용 재료는 sessions, 적용 단계는 tasks.
- 메뉴(dishes)와 레시피(recipes) 분리. 가전별 레시피 테이블은 만들지 않고 원본의 가전 조건을 보존하며 적용 가능 여부는 별도 검증.
- P0: 수집 레시피 후보 2,826건 및 팀 검증 레시피 기반 키워드 + 벡터 하이브리드 검색. 실제 적재 건수는 품질·이용 조건 확인 후 확정. P2: 웹 검색 결과 축적.
- LangGraph는 읽기 Tool 및 판단 반환, 업무 DB 변경은 Backend.
- ID는 TEXT, 시각 TIMESTAMPTZ, 시간 길이는 초 단위 INT, 구조화 데이터 JSONB. 허용값은 TEXT + CHECK.

## 2. 테이블 목록

| ID | 테이블 | 역할 | 우선순위 |
| --- | --- | --- | --- |
| TBL-01 | `users` | 사용자 및 기본 취향 | P0 |
| TBL-02 | `appliance_specs` | 가전 모델 사양 | P0 |
| TBL-03 | `user_appliances` | 사용자 등록 가전 | P0 |
| TBL-04 | `recipes` | 버전별 기준 레시피 | P0 |
| TBL-05 | `menu_requests` | 메뉴 입력 및 식별 | P0 |
| TBL-06 | `sessions` | 조리 세션 | P0 |
| TBL-07 | `session_appliances` | 세션 사용 가전 | P0 |
| TBL-08 | `tasks` | 조리 단계 및 최신 일정 | P0 |
| TBL-09 | `jobs` | 비동기 AI 작업 | P0 |
| TBL-10 | `checkpoint_results` | 사진 품질·관찰·판단·반영 | P0 |
| TBL-11 | `setting_proposals` | 가전 설정 제안 및 승인 | P0 |
| TBL-12 | `appliance_commands` | 가전 설정 전송 기록 | P0 |
| TBL-13 | `plan_revisions` | 계획 버전 스냅샷 | P0 |
| TBL-14 | `events` | 행동·시스템 이벤트 및 outbox | P0 |
| TBL-15 | `request_keys` | API 멱등성 | P0 |
| TBL-16 | `cooking_records` | 개인화 시간 기록 (P1) | P1 |
| TBL-17 | `dishes` | 메뉴 식별·별칭·임베딩 | P0 |

## 3. ERD

주요 FK 관계를 표시한 이미지. 모든 관계는 아래 표를 기준으로 한다. 부모 0..1은 자식의 선택적 FK를 뜻한다. 가독성을 위해 이미지에서는 users → jobs·events·request_keys·cooking_records 관계선만 생략했다. 해당 FK는 유지하며 아래 관계 표에 명시한다.

![erd3.png](erd3.png)

| 부모 | 자식 | 관계 |
| --- | --- | --- |
| users | user_appliances | 1:N |
| users | menu_requests | 1:N |
| users | sessions | 1:N |
| users | jobs | 1:N |
| users | events | 1:N |
| users | request_keys | 1:N |
| appliance_specs | user_appliances | 1:N |
| dishes | recipes | 1:N |
| dishes | menu_requests | 0..1:N |
| recipes | menu_requests | 0..1:N |
| recipes | sessions | 1:N |
| menu_requests | sessions | 0..1:N |
| menu_requests | jobs | 0..1:N |
| sessions | session_appliances | 1:N |
| user_appliances | session_appliances | 1:N |
| sessions | tasks | 1:N |
| session_appliances | tasks | 0..1:N |
| sessions | jobs | 0..1:N |
| tasks | jobs | 0..1:N |
| jobs | checkpoint_results | 1:0..1 |
| sessions | setting_proposals | 1:N |
| tasks | setting_proposals | 1:N |
| session_appliances | setting_proposals | 1:N |
| setting_proposals | appliance_commands | 1:0..1 |
| sessions | plan_revisions | 1:N |
| sessions | events | 0..1:N |
| tasks | events | 0..1:N |
| jobs | events | 0..1:N |
| jobs | plan_revisions | 0..1:N |
| events | plan_revisions | 0..1:N |
| users | cooking_records | 1:N |
| sessions | cooking_records | 1:N |
| tasks | cooking_records | 1:0..1 |
| recipes | cooking_records | 1:N |
| appliance_specs | cooking_records | 0..1:N |

## 4. 테이블 상세 정의

PK: 기본키, FK: 외래키, UQ: UNIQUE, NN: NOT NULL. NULL 명시 외에는 NOT NULL. DEFAULT는 기본값이다. updated_at은 서비스 계층에서 갱신한다.

### TBL-01. users

사용자 및 기본 취향

| 컬럼 | 타입 | 제약·기본값 | 설명 |
| --- | --- | --- | --- |
| user_id | TEXT | PK | 인증 사용자 ID |
| display_name | TEXT | NULL | 표시 이름 |
| default_preferences | JSONB | DEFAULT {} | 기본 취향 |
| consent_version | TEXT | NULL | 최근 동의 버전 |
| consented_at | TIMESTAMPTZ | NULL | 동의 시각 |
| created_at | TIMESTAMPTZ | DEFAULT now() | 생성 시각 |
| updated_at | TIMESTAMPTZ | DEFAULT now() | 수정 시각 |
| **제약조건 및 인덱스:** 촬영 전 동의 여부 확인. 동의 및 취향을 세션에 복사. |  |  |  |

### TBL-02. appliance_specs

가전 모델 사양

| 컬럼 | 타입 | 제약·기본값 | 설명 |
| --- | --- | --- | --- |
| model_code | TEXT | PK | 모델명 |
| brand | TEXT | NN | 제조사 |
| display_name | TEXT | NN | 제품명 |
| appliance_type | TEXT | NN | 가전 종류 |
| capabilities | JSONB | NN | 모드별 지원 범위 |
| source | JSONB | NN | 공식 사양 근거 |
| verified_on | DATE | NULL | 검증일 |
| thinq_api_status | TEXT | DEFAULT unverified | API 지원 상태 |
| created_at | TIMESTAMPTZ | DEFAULT now() | 생성 시각 |
| updated_at | TIMESTAMPTZ | DEFAULT now() | 수정 시각 |
| **제약조건 및 인덱스:** 검증된 사양만 자동 설정에 사용. 공식 사양과 자체 시험 근거 구분. |  |  |  |

### TBL-03. user_appliances

사용자 등록 가전

| 컬럼 | 타입 | 제약·기본값 | 설명 |
| --- | --- | --- | --- |
| appliance_id | TEXT | PK | 등록 ID |
| user_id | TEXT | FK users | 소유자 |
| model_code | TEXT | FK appliance_specs | 모델 |
| nickname | TEXT | NULL | 별칭 |
| registered_via | TEXT | NN | 등록 방식 |
| thinq_device_id | TEXT | NULL | ThinQ 식별자 |
| connection | TEXT | DEFAULT not_connected | 연결 상태 |
| registered_at | TIMESTAMPTZ | DEFAULT now() | 등록 시각 |
| removed_at | TIMESTAMPTZ | NULL | 소프트 삭제 시각 |
| **제약조건 및 인덱스:** UQ(user_id, thinq_device_id), INDEX(user_id, removed_at). 동일 모델 여러 대 허용. 소프트 삭제. |  |  |  |

### TBL-04. recipes

메뉴별 기준 레시피 및 버전. 일반·LG 요리책·웹 수집 레시피를 동일 테이블에 저장한다.

| 컬럼 | 타입 | 제약·기본값 | 설명 |
| --- | --- | --- | --- |
| recipe_id | TEXT | PK | 레시피 버전 ID |
| dish_id | TEXT | FK dishes | 해당 메뉴 |
| family_key | TEXT | NN | 동일 레시피의 버전 그룹 (메뉴 그룹과 구분) |
| version | INT | DEFAULT 1 | 버전 |
| title | TEXT | NN | 원본 레시피명 |
| base_servings | INT | NULL | 기준 인분, 미확인 시 NULL |
| ingredients | JSONB | NN | 기준 재료 |
| steps | JSONB | NN | 기준 단계 |
| adjust_rules | JSONB | DEFAULT {} | 검증된 보정 규칙 |
| verification | TEXT | NN (DEFAULT 없음) | 검증 상태, 적재 시 명시 |
| source | JSONB | NN | 출처 및 검증 근거 |
| language | TEXT | NULL | 원본 언어 |
| extra_metadata | JSONB | DEFAULT {} | 영양·팁·원본 부가 정보 |
| content_hash | TEXT | NULL | 정규화된 내용의 변경·정확 중복 확인 |
| checked_on | DATE | NULL | 검증일 |
| created_at | TIMESTAMPTZ | DEFAULT now() | 생성 시각 |

**제약조건 및 인덱스:** UQ(family_key, version), CHECK(base_servings IS NULL OR base_servings >= 1), CHECK(version >= 1), INDEX(title), INDEX(dish_id, verification). verified는 기준 인분 및 검증 근거 필수. 동일 family_key의 dish_id는 유지한다. 내용 변경 시 새 버전, 검증 완료에 필요한 내용 보강도 새 버전으로 등록. 기존 내용 수정 금지, retired 상태 변경 허용.

| verification | 사용 범위 |
| --- | --- |
| imported | 메뉴 식별, 재료 및 단계 안내만 허용. 개인화·일정 생성·Vision 체크·시간 연장·가전 설정 금지 |
| verified | 검증된 범위 내 계획 생성, 취향 조정, Vision 체크, 시간 연장, 가전 설정 제안 |
| fixture | 개발·테스트 환경 전용 |
| retired | 과거 이력 조회 전용 |
- imported는 누락된 인분·시간·판단 규칙을 임의로 채우지 않는다. 단, 기준 인분이 없으면 사용자 확인 값을 `USER_CONFIRMED` 출처로 기록해 환산에 쓸 수 있다 〔임시·G4〕(이 줄 수정 여부는 김주원·김민 제출 후 반영). verified라도 단계별 근거 및 적용 가전 호환성을 확인한다.
- 이용 조건 미확인 또는 저장 불허 자료는 서비스 레시피로 적재하지 않는다. 허용 범위 내 링크·메타데이터만 보관할 경우 ingredients/steps는 빈 배열로 두고 상세 안내 및 계획 생성을 금지한다.

### TBL-05. menu_requests

메뉴 입력 및 식별

| 컬럼 | 타입 | 제약·기본값 | 설명 |
| --- | --- | --- | --- |
| request_id | TEXT | PK | 요청 ID |
| user_id | TEXT | FK users | 요청자 |
| input_type | TEXT | NN | 입력 유형 |
| input_text | TEXT | NULL | 메뉴명 |
| link_url | TEXT | NULL | 공유 링크 |
| candidates | JSONB | DEFAULT [] | 메뉴 후보 |
| matched_dish_id | TEXT | FK dishes, NULL | 식별 메뉴 |
| matched_recipe_id | TEXT | FK recipes, NULL | 선택 레시피 |
| status | TEXT | DEFAULT pending | 식별 상태 |
| created_at | TIMESTAMPTZ | DEFAULT now() | 생성 시각 |
| updated_at | TIMESTAMPTZ | DEFAULT now() | 수정 시각 |
| **제약조건 및 인덱스:** INDEX(user_id, created_at). 입력 유형별 필수값 검증. identified에는 matched_dish_id 필수. matched_recipe_id가 있으면 동일 dish_id인지 검증. 메뉴 식별과 레시피 선택을 구분. 한 요청에 여러 jobs 연결. |  |  |  |

### TBL-06. sessions

조리 세션

| 컬럼 | 타입 | 제약·기본값 | 설명 |
| --- | --- | --- | --- |
| session_id | TEXT | PK | 세션 ID |
| user_id | TEXT | FK users | 사용자 |
| recipe_id | TEXT | FK recipes | 기준 레시피 |
| menu_request_id | TEXT | FK menu_requests, NULL | 입력 요청 |
| servings | INT | NN | 인분 |
| preferences | JSONB | DEFAULT {} | 세션 취향 |
| applied_ingredients | JSONB | NN | 적용 재료량 |
| consent_version | TEXT | NN | 당시 동의 버전 |
| consented_at | TIMESTAMPTZ | NN | 동의 시각 |
| state | TEXT | DEFAULT planning | 세션 상태 |
| plan_version | INT | DEFAULT 1 | 현재 코드는 세션 `plan_version`을 0에서 시작해 계획 재생성 때 +1 한다. 이 테이블의 DEFAULT 1은 코드와 다르며, 저장 구조를 바꿀 때 코드 동작(0 시작)에 맞춘다 〔반영·한부용〕(G7, D3 머리말) |
| state_version | INT | DEFAULT 0 | 상태 버전 |
| estimated_duration_s | INT | NULL | 최신 예상 시간 |
| started_at | TIMESTAMPTZ | NULL | 시작 |
| finished_at | TIMESTAMPTZ | NULL | 완료 |
| created_at | TIMESTAMPTZ | DEFAULT now() | 생성 시각 |
| updated_at | TIMESTAMPTZ | DEFAULT now() | 수정 시각 |
| **제약조건 및 인덱스:** CHECK(servings >= 1), CHECK(plan_version >= 1), CHECK(state_version >= 0), INDEX(user_id, created_at DESC). 부분 UNIQUE(user_id) WHERE state IN ('planning', 'ready', 'cooking'). |  |  |  |

### TBL-07. session_appliances

세션 사용 가전

| 컬럼 | 타입 | 제약·기본값 | 설명 |
| --- | --- | --- | --- |
| session_id | TEXT | PK, FK sessions | 세션 |
| appliance_id | TEXT | PK, FK user_appliances | 가전 |
| role | TEXT | NN | main / side |
| spec_snapshot | JSONB | NN | 당시 사양 |
| created_at | TIMESTAMPTZ | DEFAULT now() | 생성 시각 |
| **제약조건 및 인덱스:** 복합 PK(session_id, appliance_id). 세션과 가전 소유자 일치 및 삭제 여부 검증. |  |  |  |

### TBL-08. tasks

조리 단계 및 최신 일정

| 컬럼 | 타입 | 제약·기본값 | 설명 |
| --- | --- | --- | --- |
| session_id | TEXT | PK, FK sessions | 세션 |
| task_id | TEXT | PK | 단계 ID |
| step_key | TEXT | NN | 원본 단계 |
| seq | INT | NN | 표시 순서 |
| label | TEXT | NN | 단계명 |
| instruction | TEXT | NN | 적용 안내 |
| appliance_id | TEXT | 복합 FK, NULL | 사용 가전 |
| heat_level | INT | NULL | 화력 |
| settings_snapshot | JSONB | NULL | 적용 계획 설정 |
| hands_on | BOOL | NN | 직접 작업 여부 |
| state | TEXT | DEFAULT pending | 단계 상태 |
| task_version | INT | DEFAULT 0 | 단계 버전 |
| base_duration_s | INT | NN | 기준 시간 |
| planned_start_offset_s | INT | NN | 예정 시작 오프셋 |
| planned_duration_s | INT | NN | 계획 시간 |
| extended_s | INT | DEFAULT 0 | 누적 연장 |
| min_safe_s | INT | NULL | 검증된 최소 시간 |
| max_extension_s | INT | NULL | 최대 연장 |
| checkpoint_code | TEXT | NULL | Vision 확인 지점 |
| depends_on | JSONB | DEFAULT [] | 선행 단계 ID |
| started_at | TIMESTAMPTZ | NULL | 시작 |
| completed_at | TIMESTAMPTZ | NULL | 종료 |
| completion_reason | TEXT | NULL | 완료·생략 사유 |
| created_at | TIMESTAMPTZ | DEFAULT now() | 생성 시각 |
| updated_at | TIMESTAMPTZ | DEFAULT now() | 수정 시각 |
| **제약조건 및 인덱스:** 복합 PK(session_id, task_id). 복합 FK(session_id, appliance_id) → session_appliances. INDEX(session_id, state). 시간·오프셋·task_version은 0 이상. CHECK(planned_duration_s >= COALESCE(min_safe_s, 0)), CHECK(max_extension_s IS NULL OR extended_s <= max_extension_s). 선행 단계 존재·순환 및 자원 충돌은 cooking_core에서 검사. 안전상 생략 가능한 단계만 skipped 허용. |  |  |  |

### TBL-09. jobs

비동기 AI 작업

| 컬럼 | 타입 | 제약·기본값 | 설명 |
| --- | --- | --- | --- |
| job_id | TEXT | PK | 작업 ID |
| user_id | TEXT | FK users | 요청자 |
| purpose | TEXT | NN | 분석 목적 |
| menu_request_id | TEXT | FK menu_requests, NULL | 메뉴 요청 |
| session_id | TEXT | FK sessions, NULL | 세션 |
| task_id | TEXT | 복합 FK, NULL | 단계 |
| task_version | INT | NULL | 접수 당시 단계 버전 |
| attempt_no | INT | NULL | 촬영 시도 |
| retry_count | INT | DEFAULT 0 | 시스템 재시도 |
| status | TEXT | DEFAULT queued | 처리 상태 |
| photo_ref | TEXT | NULL | 임시 이미지 참조 |
| input_digest | TEXT | NN | 입력 해시 |
| result | JSONB | NULL | 메뉴·명판 결과 |
| error_code | TEXT | NULL | 오류 코드 |
| created_at | TIMESTAMPTZ | DEFAULT now() | 생성 시각 |
| updated_at | TIMESTAMPTZ | DEFAULT now() | 수정 시각 |
| **제약조건 및 인덱스:** 복합 FK(session_id, task_id) → tasks. UQ(session_id, task_id, attempt_no). INDEX(user_id, created_at), INDEX(menu_request_id, created_at), INDEX(status, updated_at). cooking_check의 세션·단계·버전·시도 필수, menu_identify의 menu_request_id 필수. retry_count >= 0. 사용자 재촬영은 새 job, 시스템 재시도는 같은 job. task_id가 있으면 session_id 필수. |  |  |  |

### TBL-10. checkpoint_results

사진 품질·관찰·판단·반영

| 컬럼 | 타입 | 제약·기본값 | 설명 |
| --- | --- | --- | --- |
| job_id | TEXT | PK, FK jobs | 작업 ID |
| image_quality | TEXT | NN | 품질 |
| retake_reason | TEXT | NULL | 재촬영 사유 |
| retake_target | TEXT | NULL | 재촬영 대상 |
| observation | JSONB | NULL | 관찰값 |
| decision | TEXT | NULL | 규칙 판단 |
| extension_s | INT | NULL | 제안 연장 |
| instruction | TEXT | NN | 안내 |
| rule_version | TEXT | NULL | 규칙 버전 |
| model_version | TEXT | NULL | 모델 버전 |
| apply_status | TEXT | NN | 반영 상태 |
| applied_at | TIMESTAMPTZ | NULL | 반영 시각 |
| created_at | TIMESTAMPTZ | DEFAULT now() | 생성 시각 |
| **제약조건 및 인덱스:** cooking_check 작업만 연결. retake면 사유·대상 필수, decision NULL. ok면 decision 필수. extend면 extension_s > 0. applied면 applied_at 필수. 모델·규칙 실행 시 해당 버전 기록. |  |  |  |

### TBL-11. setting_proposals

가전 설정 제안 및 승인

| 컬럼 | 타입 | 제약·기본값 | 설명 |
| --- | --- | --- | --- |
| setting_id | TEXT | PK | 설정안 ID |
| session_id | TEXT | FK sessions | 세션 |
| task_id | TEXT | 복합 FK | 단계 |
| appliance_id | TEXT | 복합 FK | 대상 가전 |
| plan_version | INT | NN | 기준 계획 버전 |
| settings | JSONB | NN | 설정안 |
| scheduled_offset_s | INT | NN | 권장 시작 |
| decision | TEXT | DEFAULT pending | 승인 상태 |
| decided_at | TIMESTAMPTZ | NULL | 결정 시각 |
| created_at | TIMESTAMPTZ | DEFAULT now() | 생성 시각 |
| **제약조건 및 인덱스:** 복합 FK(session_id, task_id) → tasks, (session_id, appliance_id) → session_appliances. INDEX(session_id, decision). 계획 변경 시 기존 pending 설정안 만료. 승인 및 전송 직전 유효성 재검사. |  |  |  |

### TBL-12. appliance_commands

가전 설정 전송 기록

| 컬럼 | 타입 | 제약·기본값 | 설명 |
| --- | --- | --- | --- |
| command_id | TEXT | PK | 전송 ID |
| setting_id | TEXT | FK setting_proposals, UQ | 설정안 |
| mode | TEXT | NN | mock / thinq |
| status | TEXT | DEFAULT queued | 전송 상태 |
| response | JSONB | NULL | 응답 |
| error_code | TEXT | NULL | 오류 |
| created_at | TIMESTAMPTZ | DEFAULT now() | 생성 시각 |
| updated_at | TIMESTAMPTZ | DEFAULT now() | 수정 시각 |
| **제약조건 및 인덱스:** UQ(setting_id). approved 설정안만 연결. P0는 mock 전송만 허용. unknown은 무조건 재전송하지 않음. |  |  |  |

### TBL-13. plan_revisions

계획 버전 스냅샷

| 컬럼 | 타입 | 제약·기본값 | 설명 |
| --- | --- | --- | --- |
| session_id | TEXT | PK, FK sessions | 세션 |
| plan_version | INT | PK | 계획 버전 |
| reason | TEXT | NN | 변경 사유 |
| trigger_job_id | TEXT | FK jobs, NULL | 원인 작업 |
| trigger_event_id | TEXT | FK events, NULL | 원인 이벤트 |
| timeline | JSONB | NN | 전체 일정 |
| summary | TEXT | NN | 변경 요약 |
| created_at | TIMESTAMPTZ | DEFAULT now() | 생성 시각 |
| **제약조건 및 인덱스:** 복합 PK(session_id, plan_version). 최초 v1부터 불변 스냅샷 보관. 원인 job/event와 대상 세션 일치 검사. |  |  |  |

### TBL-14. events

행동·시스템 이벤트 및 outbox

| 컬럼 | 타입 | 제약·기본값 | 설명 |
| --- | --- | --- | --- |
| event_id | TEXT | PK | 이벤트 ID |
| user_id | TEXT | FK users | 관련 사용자 |
| session_id | TEXT | FK sessions, NULL | 세션 |
| task_id | TEXT | 복합 FK, NULL | 단계 |
| job_id | TEXT | FK jobs, NULL | 작업 |
| type | TEXT | NN | 이벤트 유형 |
| source | TEXT | NN | 발생 주체 |
| task_version | INT | NULL | 단계 버전 |
| payload | JSONB | DEFAULT {} | 상세 데이터 |
| occurred_at | TIMESTAMPTZ | DEFAULT now() | 발생 시각 |
| delivery | TEXT | DEFAULT local | 큐 발행 상태 |
| **제약조건 및 인덱스:** 복합 FK(session_id, task_id) → tasks. task_id 존재 시 session_id 필수. INDEX(session_id, occurred_at), INDEX(user_id, occurred_at), 부분 INDEX(delivery) WHERE delivery = pending. 재전송 시 동일 event_id. 세션 전 메뉴·명판 작업도 기록. |  |  |  |

### TBL-15. request_keys

API 멱등성

| 컬럼 | 타입 | 제약·기본값 | 설명 |
| --- | --- | --- | --- |
| user_id | TEXT | PK, FK users | 사용자 |
| route | TEXT | PK | HTTP 메서드와 실제 경로 |
| key | TEXT | PK | 멱등성 키 |
| input_digest | TEXT | NN | 입력 해시 |
| http_status | INT | NN | 응답 코드 |
| response | JSONB | NN | 기존 응답 |
| expires_at | TIMESTAMPTZ | NN | 만료 시각 |
| created_at | TIMESTAMPTZ | DEFAULT now() | 생성 시각 |
| **제약조건 및 인덱스:** 복합 PK(user_id, route, key), INDEX(expires_at). 동일 키·동일 digest는 기존 응답, 다른 digest는 409. 만료 기록 정리. |  |  |  |

### TBL-16. cooking_records

개인화 시간 기록 (P1)

| 컬럼 | 타입 | 제약·기본값 | 설명 |
| --- | --- | --- | --- |
| record_id | TEXT | PK | 기록 ID |
| user_id | TEXT | FK users | 사용자 |
| session_id | TEXT | FK sessions | 세션 |
| task_id | TEXT | 복합 FK | 단계 |
| recipe_id | TEXT | FK recipes | 레시피 버전 |
| recipe_family_key | TEXT | NN | 레시피 계열 (동일 레시피의 버전 묶음) |
| step_key | TEXT | NN | 기준 단계 |
| servings | INT | NN | 인분 |
| model_code | TEXT | FK appliance_specs, NULL | 가전 모델 |
| heat_level | INT | NULL | 화력 |
| base_duration_s | INT | NN | 기준 시간 |
| actual_duration_s | INT | NN | 실제 경과 시간 |
| extension_s | INT | DEFAULT 0 | 연장 시간 |
| result | TEXT | NN | 결과 |
| recorded_at | TIMESTAMPTZ | DEFAULT now() | 기록 시각 |
| **제약조건 및 인덱스:** 복합 FK(session_id, task_id) → tasks, UQ(session_id, task_id), INDEX(user_id, recipe_family_key, step_key, servings, model_code, heat_level). 경과 시간과 실제 가열 시간을 구분하고 부적합한 기록은 보정에서 제외. |  |  |  |

### TBL-17. dishes

메뉴 식별 및 하이브리드 검색의 정본. 하나의 메뉴에 여러 레시피 및 버전을 연결한다. 기존 TBL 번호는 유지한다.

| 컬럼 | 타입 | 제약·기본값 | 설명 |
| --- | --- | --- | --- |
| dish_id | TEXT | PK | 메뉴 ID |
| name | TEXT | NN | 대표 메뉴명 |
| normalized_name | TEXT | NN | 정규화된 메뉴명 |
| aliases | JSONB | DEFAULT [] | 별칭 및 다국어 메뉴명 |
| category | TEXT | NULL | 메뉴 분류 |
| embedding_text | TEXT | NN | 검색용 메뉴명·별칭·분류·대표 재료·조리 방식 |
| embedding | VECTOR(N) | NULL | 메뉴 임베딩, 모델 선정 후 차원 확정 |
| embedding_model | TEXT | NULL | 임베딩 모델 식별자 |
| embedded_at | TIMESTAMPTZ | NULL | 임베딩 생성 시각 |
| created_at | TIMESTAMPTZ | DEFAULT now() | 생성 시각 |
| updated_at | TIMESTAMPTZ | DEFAULT now() | 수정 시각 |

**제약조건 및 인덱스:** INDEX(normalized_name). pg_trgm 사용 가능 시 normalized_name에 GIN trigram 인덱스 적용. 별칭은 정규화 후 키워드 검색 대상에 포함한다. embedding과 embedding_model은 함께 설정하며 동일 검색에는 동일 모델·차원만 사용. 메뉴명만으로 UNIQUE를 강제하지 않고 주요 재료·조리 방식까지 비교하여 동일 메뉴를 판별한다. 별칭 및 임베딩 변경은 dishes에서만 수행한다.

**하이브리드 검색 (P0)**

- 사용자 입력 정규화 → 대표명·별칭 키워드 검색 및 벡터 검색 → dish_id 기준 후보 통합 → 메뉴 동일성 검증 → 해당 메뉴의 레시피 조회.
- 키워드는 정확 일치 및 pg_trgm 유사 문자열 검색, 벡터는 코사인 거리 기반 검색. `<=>`는 거리이며 유사도는 `1 - 거리`이다. 두 검색 순위를 결합하고 기준값은 평가 데이터로 결정한다.
- 동일 메뉴의 레시피 버전은 검색 후보를 중복 생성하지 않는다. 신규 조리에는 retired를 제외하고 적합한 최신 버전을 선택하며 verified를 우선한다.
- 메뉴 식별이 모호하면 사용자 확인. 유사도만으로 다른 메뉴를 동일 메뉴로 확정하지 않는다.
- 임베딩 모델 후보: BGE-M3(1024차원), text-embedding-3-small(기본 1536차원). 한국어·영어·일본어 질의 30~50개로 비교 후 차원 및 기준값 확정. 메뉴 식별 정확도 목표 90%는 실제 정답 메뉴 기준으로 측정한다.
- pgvector 사용 불가 시 REAL[] (float4[]) + NumPy 코사인 검색, pg_trgm 사용 불가 시 Python 정규화·문자열 유사도 검색으로 대체. 초기 데이터 규모에서는 정확 검색을 우선하고 벡터 인덱스는 필요 시 추가한다.

확장 확인 SQL (읽기 전용):

```
SELECT name, default_version, installed_version
FROM pg_available_extensions
WHERE name IN ('vector', 'pg_trgm');
```

- 서버 설치·활성화 권한 확인 후 적용. 모델 및 저장 타입 확정 전 벡터 컬럼 마이그레이션을 고정하지 않는다. 초기 Alembic 리비전은 P0 업무 테이블 16개(dishes 포함, cooking_records 제외)를 생성하되 dishes.embedding 컬럼은 제외한다. 모델·저장 타입 확정 후 별도 리비전에서 embedding 컬럼과 필요한 검색 인덱스를 추가한다.

**레시피 적재 및 축적 범위**

- P0: 일반 및 LG 요리책 CSV를 recipe_key로 통합하여 ingredients·steps JSONB로 변환. 원본 ID와 출처 보존. 메뉴 식별 후 dishes에 연결하고 recipes에 imported로 적재. 검증된 대표 레시피만 verified로 등록한다.
- 2,826건은 수집 총량이며 고유 메뉴 수나 실행 가능한 레시피 수가 아니다. 이름 누락·이용 제한·데이터 오류는 적재 보류. 메뉴 정보만 사용 가능한 경우 dishes만 등록한다.
- P2: DB 검색 실패 → 웹 검색 → 사실 정보 구조화 → 이용 조건 검증 → 메뉴 동일성·출처 URL·정규화 내용 중복 검사 → Backend가 메뉴 연결·임베딩·레시피 저장. 저장된 웹 레시피는 imported로 시작한다.
- 외부 레시피는 허용 범위 내 재료·양·순서 등 사실 정보 중심으로 저장하고 안내 문장은 자체 작성한다. reuse_status가 not_allowed이면 허용된 링크·메타데이터만 보관한다. 사실 정보라도 이용 조건 및 데이터베이스권을 확인한다.
- content_hash는 정확 중복 및 변경 감지용이며 의미상 중복은 출처 URL·dish_id·재료·조리 방식 비교로 판단한다. 같은 메뉴의 서로 다른 레시피는 유지한다.
- Agent는 검색·후보 객체 반환, Backend는 검증·중복 검사·임베딩·저장 담당. 웹 축적 구현은 P2이며 P0 마이그레이션의 선행 조건이 아니다.

## 5. 상태값 및 전이

| 컬럼 | 허용값 |
| --- | --- |
| appliance_specs.appliance_type | induction, gas_range, microwave, lightwave_oven |
| appliance_specs.thinq_api_status | unverified, unsupported, status_only, control |
| user_appliances.registered_via | thinq, nameplate, manual |
| user_appliances.connection | not_connected, status_only |
| recipes.verification | fixture, imported, verified, retired |
| menu_requests.input_type | name, photo, link |
| menu_requests.status | pending, processing, identified, ask_user, unsupported, failed |
| sessions.state | planning, ready, cooking, finished, abandoned |
| session_appliances.role | main, side |
| tasks.state | pending, active, done, skipped |
| tasks.completion_reason | completed, skipped_confirmed |
| jobs.purpose | nameplate, menu_identify, cooking_check |
| jobs.status | queued, running, done, needs_retake, failed |
| checkpoint_results.image_quality | ok, retake |
| checkpoint_results.decision | normal, extend, overcook, ask, undetermined, safety_hold |
| checkpoint_results.apply_status | pending, applied, not_required, stale, rejected |
| setting_proposals.decision | pending, approved, rejected, expired |
| appliance_commands.mode | mock, thinq |
| appliance_commands.status | queued, sending, sent, acknowledged, failed, unknown |
| events.source | button, voice, timer, appliance, system |
| events.delivery | local, pending, sent |
| cooking_records.result | confirmed, overcooked, skipped |
- sessions: planning → ready → cooking → finished. 진행 중 abandoned 가능. 방치된 planning 세션은 서비스 계층에서 만료 여부를 확인하여 abandoned로 자동 전환한다. 만료 기준은 팀에서 확정한다.
- tasks: pending → active → done 또는 허용된 skipped.
- jobs: queued → running → done / needs_retake / failed. 재시도 가능한 failed는 queued로 전환.
- 상태 변경은 서비스 계층에서 이전 상태 및 버전을 검증한다.

## 6. JSONB 내부 계약 (초안)

| 컬럼 | 형태 및 최소 필드 |
| --- | --- |
| users.default_preferences | Object: servings, spiciness, saltiness, texture, doneness |
| sessions.preferences | Object: spiciness, saltiness, texture, doneness (인분 정본은 sessions.servings) |
| dishes.aliases | Array: 별칭 및 다국어 메뉴명 문자열 |
| recipes.ingredients | Array: key, name, amount?, amount_min?, amount_max?, unit?, amount_text?, raw_name?, group?, scalable?, taste_axis? |
| recipes.steps | Array: step_key, seq, label, instruction, appliance_type?, heat_hint?, base_duration_s?, duration_type?, duration_min_s?, duration_max_s?, time_hint_text?, appliance_settings?, depends_on, hands_on?, checkpoint_code?, min_safe_s?, max_extension_s? |
| recipes.adjust_rules | Object: servings{min,max,time_scale}, salty/spicy{ingredient_keys,ratio_min,ratio_max} |
| appliance_specs.capabilities | Object: heat_levels?, modes[{code,temp_c{min,max,step}?,output_w[]?,time_s{min,max,step}}] |
| appliance_specs.source / recipes.source | Object: 출처 URL, 문서 버전, 검증 근거. recipes는 source_type, original_id, retrieved_at, license_note, reuse_status 추가 |
| recipes.extra_metadata | Object: 출처별 영양·팁·원본 부가 정보 |
| menu_requests.candidates | Array: dish_id, 메뉴명, 키워드·벡터 검색 점수 및 순위, 선택적 recipe_id |
| sessions.applied_ingredients | Array: 적용 재료 키, 이름, 양, 단위 |
| session_appliances.spec_snapshot | Object: 당시 사양 및 출처 |
| tasks.settings_snapshot / setting_proposals.settings | Object: mode, temperature_c?, duration_s, output_w?, heat_level? |
| tasks.depends_on | Array: 선행 task_id |
| jobs.result | Object: 목적별 메뉴·명판 분석 결과 |
| checkpoint_results.observation | Object: checkpoint_code, visibility, observations, uncertain |
| appliance_commands.response | Object: 전송 응답 |
| plan_revisions.timeline | Array: task_id, state, task_version, planned_start_offset_s, planned_duration_s |
| events.payload / request_keys.response | Object: 이벤트별 상세 / 기존 응답 |
- imported의 결측값은 NULL로 유지하며 verified는 실행에 필요한 단계·시간·조정 규칙을 별도 검증한다. 자동요리 시간 미확인 시 임의 시간을 생성하지 않는다.
- Pydantic 검증 및 기존 JSONB 호환성 관리. 실제 수치·관찰 어휘는 검증 레시피 및 D5 기준 확정 후 반영.

## 7. 정합성 및 트랜잭션

| 버전 | 증가 조건 |
| --- | --- |
| recipes.version | 기준 레시피 개정 |
| sessions.plan_version | 계획 변경 |
| sessions.state_version | 세션 업무 상태 변경 |
| tasks.task_version | 해당 단계의 상태·일정·판단 조건 변경 |
| rule_version / model_version | 사용한 규칙·모델 식별 |
- 레시피 기능 제한: 신규 조리 세션 및 실행 계획은 verified 레시피만 허용(테스트 환경 fixture 예외). Backend에서 계획 생성·사진 체크·시간 연장·설정 제안 및 승인 시 재검증한다. 안전 하한·연장 상한이 필요한 단계에서 값이 없으면 연장을 거부한다. imported는 메뉴 및 기본 안내까지만 제공한다.
- 사진 반영 조건: 소유권 일치, cooking 세션, active 단계, task_version 일치, 최신 attempt_no, 미반영, 조리 규칙·가전 사양 검증 통과.
- 오래된 결과는 stale. 업무 규칙 위반(안전 하한·연장 상한 등)은 rejected로 기록한다. jobs.status 및 checkpoint_results 결과 행과 거부 사유(events.payload)를 함께 저장하고 일정은 변경하지 않는다. 트랜잭션 자체의 실패는 롤백·재시도로 처리하며 rejected와 구분한다.
- 동시 변경은 세션 → 단계 순서로 잠금. 다른 단계가 변경되어도 해당 단계의 판단 조건이 유지되면 반영 가능.


    | 처리 | 단일 트랜잭션 대상 |
    | --- | --- |
    | 계획 생성 | sessions, session_appliances, tasks, plan_revisions |
    | 메뉴 접수 | menu_requests, jobs(필요 시), events, request_keys |
    | 레시피 적재 | dishes, recipes (임베딩 외부 호출은 트랜잭션 밖) |
    | 사진 접수 | jobs, events, request_keys |
    | 사진 결과 및 반영 | jobs, checkpoint_results, 필요 시 tasks, sessions, plan_revisions, events |
    | 단계 변경 | tasks, sessions, events |
    | 설정 승인 | setting_proposals, appliance_commands, events |
    | 조리 완료 | sessions, tasks, events (+ cooking_records P1) |
- AI 및 외부 API는 트랜잭션 밖에서 실행. 전송은 승인 커밋 이후, 응답은 별도 저장.
- 행 잠금으로 attempt_no 배정. pending 이벤트 재발행 및 중단된 running 작업 복구.
- PK/UQ와 조건부 상태 변경으로 재시도 및 중복 반영 방지. 외부 API 정확히 한 번 호출은 별도 보장 필요.
- 서비스 계층 검증 테스트: checkpoint_results의 cooking_check 작업 연결 제한, 동일 family_key 내 dish_id 유지, 방치된 planning 세션의 abandoned 자동 전환, rejected 결과 보존 및 일정 미변경, verification 미지정 적재 거부를 확인한다.

## 8. 저장 및 접근 정책

| 저장소 | 데이터 |
| --- | --- |
| PostgreSQL oneshot 스키마 | 업무 테이블 |
| PostgreSQL langgraph 스키마 | Checkpointer (업무 테이블 수 제외) |
| Redis | 작업 큐·캐시 |
| 임시 이미지 저장소 | 원본 사진, 처리·재시도 종료 후 삭제 및 photo_ref NULL |
- 업무 DB 정본은 Backend가 관리. LangGraph 조회 Tool만 제공. Checkpointer 자체 저장 허용.
- thread_id: cooking:{session_id}, menu:{job_id}, nameplate:{job_id}. 단발 분석은 필요 시 생략.
- 사용자별 접근 제한, 사진 TTL 30분은 제안값. 보관기간과 삭제 정책은 팀 협의.