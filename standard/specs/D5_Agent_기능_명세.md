# D5 Agent 기능 명세

> ⚠️ **임시 개발 명세서 — 최종 아님** (v0.11, 2026-12-14 갱신) · 진행에 따라 계속 최신화한다. 개발은 이 문서를 따르고, 최종 확정 시 공식본인 Notion `개발 명세서`에 반영한다(D-004) · 원문: `sources/20_spec/D5_Agent_기능_명세.md` · 표시 규칙·임시값 목록은 [README](README.md)
> 이 판은 원문 양식을 유지하고 결정표(`audit/decisions.md`)와 쟁점 목록(`audit/findings.md`)만 반영했다. `〔D-…〕`는 확정, `〔임시·G…〕`는 audit 추천을 임시값으로 넣은 것이다(결정되면 값만 바꾼다).
> - 최신 Agent 설계 진술은 안지성 LangGraph 설계 설명서 v1.1(12/10, `sources/50_team_delivery/agent_graph_안지성/`)이다. 이 문서와 다르면 설명서를 참고하고 차이는 `audit/reports/LG-mapping.md`에 있다.
> - 안전 최소 시간(G3). 안지성은 실제 가열 작업에 적용하고 가열 시작 시각부터 재는 방향을 제안했다. 적용 작업·최소 시간 값·기산 이벤트는 팀 안전 결정 대기이며 최소 시간 값은 비워 둔다. 승인된 정책값은 Planning 생성기에 반영할 수 있다. Cooking 검증기(`validator.py:85`)는 자동 생성 정책의 0이 아닌 `min_elapsed_sec`를 거부하므로 적용 시 함께 변경한다. 시간 경과만으로 식품 안전을 확정하지 않는다.


# 원샷원쿡 Agent 기능·구현 명세서 v2.3

- 작성일: 2026-12-03
- 담당: 안지성 (LangGraph Agent)
- 상태: 팀 검토용 개정안
- 최종 산출물 제출: 2026-12-14
- 대체 문서: D5 v1.0~v2.0 및 D5-AGENT-DESIGN-REVIEW.md
- 참고 문서: D1~D4, Validation, BACKEND-ANALYSIS.md, backend-integration.md
- 최신 반영 사항: PostgreSQL 카탈로그·벡터 검색, 입력 유형별 Agent 처리, 실제 경과 시간 기반 조리 진행

---

## 0. 변경 요약 및 핵심 결정 사항

- 메뉴를 찾는 입력은 모두 Backend Catalog 조회 흐름을 거친다. 식재료·자연어 조건에는 벡터 검색을 기본으로 적용하고, 요리 사진·링크·직접 입력에는 메뉴 ID 또는 정확명·별칭으로 확정할 수 없는 경우에 적용한다.
- 링크는 원본의 특정 요리를 분석하고 Catalog에서 검증 레시피를 연결한다. 동일 메뉴 여부와 동일 레시피 여부는 각각 확인한다.
- 검색 순위와 실제 조리 가능 여부를 검증한다. 조리 시작 이후에는 실제 경과 시간과 현재 단계만 관리하며 전체 일정 재계산은 구현 범위에서 제외한다.

| 항목 | 개발 기준 |
| --- | --- |
| 서비스 단계 | 준비 → 조리 → 완료 |
| Agent 구조 | 입력 처리 기능 + Planning Graph + Cooking Graph |
| 식재료 사진 | 재료 인식 및 여러 요리 추천 |
| 요리 사진 | 해당 요리 식별 및 분석 |
| 영상·링크 공유 | 해당 요리 및 레시피 분석 |
| 메뉴 검색 | Backend Catalog API |
| 임베딩 | Backend 담당 |
| Backend 위치 | backend/app/ |
| Agent 위치 | backend/agent/ |
| 실행 방식 | Celery Worker에서 Python 함수 직접 호출 |
| 계약 정본 | app.schemas.contracts 〔반영·한부용〕(G6, `openapi.json`은 생성본, CI 차이 검사) |
| 계약 단계 | C0 연결 검증 / C1 실제 기능 |
| Vision 모델 | OpenAI 우선, Gemini 비교 |
| 조리 사진 호출 | 기본 1회 |
| 판단 방식 | 검증된 규칙 + Python |
| Planning | 확정된 레시피 기반 결정론적 처리 |
| 시간 관리 | 조리 시작부터 실제 경과 시간 측정 |
| 실시간 일정 재계산 | 사용하지 않음 |
| 체크포인터 | 업무 DB와 분리된 SqliteSaver |
| Thread ID | job_id |
| 업무 DB 쓰기 | Backend 담당 |
| 멀티 에이전트 | 사용하지 않음 |

---

## 1. 서비스 목적

원샷원쿡은 사용자가 전달한 식재료 사진, 요리 사진, 요리 영상, 레시피 링크 및 자연어 요청을 기반으로 요리를 추천하거나 분석하고, 사용자의 보유 가전과 취향에 맞춘 조리 계획을 생성하는 AI 조리 서비스다.

조리 중에는 Vision AI와 사용자 답변을 활용하여 현재 조리 상태를 확인하고 다음 행동을 안내한다.

사용자를 정해진 시간표에 맞추는 것이 아니라 Agent가 사용자의 실제 조리 진행 상황을 따라가는 것을 목표로 한다.

---

## 2. 전체 서비스 흐름

![mermaid-diagram.png](mermaid-diagram%201.png)

### 2.1 준비 단계

1. 개인정보 및 이미지 처리 동의
2. 사용자 입력 수신
3. 입력 유형별 분석
4. Catalog 후보 검색 또는 확정 메뉴 조회 후 요리 추천·식별
5. 레시피 확보 및 검증
6. 조리 인원·취향 확인
7. 사용자 보유 가전 확인
8. 맞춤 조리 계획 생성
9. 준비물 및 가전 설정 안내
10. 사용자 확인

### 2.2 조리 단계

1. 조리 시작 및 전체 경과 시간 측정
2. 실행 가능한 조리 작업 안내
3. 필요한 가전 설정 제안 및 사용자 승인
4. 사용자 조리 진행
5. 사진·답변·가전 상태 입력
6. Cooking Agent 판단
7. 다음 작업 안내 또는 재촬영·보정·질문·안전 안내
8. 완료 조건 확인
9. 모든 작업이 완료될 때까지 반복

### 2.3 완료 단계

1. 전체 조리 완료 확인
2. 경과 시간 측정 종료
3. 완성 결과 및 조리 과정 요약
4. 사용자 동의에 따른 조리 이력 저장
5. 이전 이력 조회

---

## 3. 전체 시스템 구조

Flutter

→ FastAPI

→ Redis

→ Celery Worker

→ agent.entrypoints

→ 입력 처리 / Planning Graph / Cooking Graph

→ 계약 모델 검증

→ Backend apply

→ 업무 DB 저장

→ Flutter 결과 조회

Agent 전용 HTTP 서버를 구성하지 않는다.

Planning과 Cooking은 독립적인 LangGraph로 구성한다.

메뉴 추천, 링크 분석, 검색 및 데이터 조회는 필요한 진입점과 Graph에서 호출하는 모듈로 구현한다.

Supervisor, ReAct 기반 자유 Agent, 멀티 에이전트는 도입하지 않는다.

---

## 4. Backend 구현 현황 및 연동 원칙

### 4.1 현재 확보된 기능

기존 코드 분석 및 Backend 담당자 보고 기준:

- FastAPI
- Celery + Redis
- AGENT_MODULE 동적 모듈 로딩
- dict 기반 Agent 함수 호출
- Pydantic 계약 검증
- 이미지 공유 볼륨
- Job 상태 관리
- 동일 Job 추가 답변 처리
- PostgreSQL 카탈로그 조회
- 메뉴 1,675건 임베딩 저장
- LG 가전 76개 임베딩 저장
- 메뉴명·모델명·자연어 검색
- GET /v1/catalog/vector-search

최신 검색 API의 실제 파라미터, 응답 구조, 인증 방식 및 업무 DB 전환 상태는 개발 착수 시 PR #13의 최신 코드로 확인한다.

### 4.2 책임 분리

| Agent | Backend |
| --- | --- |
| 입력 분석 | HTTP 요청 처리 |
| 메뉴 추천 및 식별 | 사용자·세션 관리 |
| 레시피 및 가전 조회 | DB 조회 및 저장 |
| 조리 계획 생성 | Job 관리 |
| Vision 관찰값 추출 | 결과 검증 |
| 규칙 기반 판단 | 조리 상태 변경 |
| 보정 및 안전 안내 제안 | 가전 전송 및 안전 보류 |
| 추가 질문 생성 | 전체 경과 시간 기록 |
| Graph 상태 저장 | 조리 이력 관리 |

Agent는 업무 DB를 직접 수정하지 않는다.

---

## 5. 입력 유형별 기능 명세

### 5.1 식재료 사진 — 추천형

기능 ID: AG-IN-01

입력:

- 식재료 이미지
- 선택적 사용자 조건
- 보유 가전 정보

처리:

1. 이미지 품질 확인
2. Vision 모델로 식재료 목록 추출
3. 불명확한 식재료는 판단 불가로 표시
4. 필요한 경우 사용자에게 식재료 목록 확인
5. 확인한 식재료와 사용자 조건을 검색 질의로 구성해 Backend 벡터 검색으로 후보 확보
6. 후보 레시피와 실제 재료 구성 비교
7. 보유 재료, 부족한 재료, 가전 호환성을 고려하여 정렬
8. 여러 요리 추천

출력:

- 인식된 식재료
- 추천 메뉴 목록
- 보유 재료와 부족한 재료
- 실제 조리 지원 여부
- 추천 이유

기본 추천 개수는 3~5개로 한다. 유효한 후보가 적으면 확보된 후보만 반환한다.

사진만으로 정확한 재료 중량을 추정하지 않는다.

사용자가 요리 하나를 선택하면 Planning으로 이동한다.

### 5.2 완성 요리 사진 — 분석형

기능 ID: AG-IN-02

입력:

- 완성 요리 이미지

처리:

1. 이미지 품질 확인
2. Vision 모델로 요리 종류 및 특징 추출
3. Backend Catalog에서 정확명·별칭 확인 후 미확정 시 요리명과 특징으로 벡터 후보 조회
4. 명확한 경우 해당 요리 식별
5. 검증 레시피 조회
6. 조리 정보 분석

출력:

- 요리명
- 식별된 메뉴 ID
- 검증 레시피 ID
- 확인된 조리 정보
- 부족한 정보

요리가 모호하거나 여러 음식이 포함된 경우에만 후보 선택을 요청한다.

### 5.3 유튜브 및 외부 링크 — 분석형

기능 ID: AG-IN-03

입력:

- Flutter 공유 내보내기로 전달받은 URL
- 접근 가능한 콘텐츠 정보

처리:

1. URL 유효성 및 허용 출처 확인
2. 접근 가능한 제목·설명·자막·레시피 본문 확보
3. LLM으로 대상 요리와 조리 정보 구조화
4. 요리 하나를 식별
5. 원본에 대응하는 메뉴 ID 또는 정확명·별칭을 확인하고, 미확정 시 요리명·핵심 재료·조리법으로 벡터 후보 조회
6. 메뉴 일치 근거를 확인한 뒤 검증 레시피를 조회하고 원본과 재료·공정·가전 설정 차이 확인
7. 부족한 정보 및 출처 표시
8. Planning에 필요한 컨텍스트 생성

출력:

- 요리명
- 원본 콘텐츠 출처
- 확인된 재료
- 확인된 조리 단계
- 확인된 시간·설정 정보
- 검증 여부
- 추가 확인이 필요한 정보

원본에서 확정한 요리 하나를 분석 결과로 제시한다. DB 후보는 근거 보강과 검증 레시피 연결에 사용한다. 동일 메뉴라도 조리법이 다르면 원본과 DB 레시피를 각각 표시하고, 검증된 DB 버전으로 조리하려면 사용자가 선택한다. 일치하는 검증 레시피가 없으면 추출 근거와 확인이 필요한 항목까지 표시하고 해당 원본의 조리 세션 시작은 보류한다.

접근하지 못한 영상 내용이나 자막을 분석한 것으로 처리하지 않는다.

영상이 여러 요리를 포함하면 대상 요리를 확인한다.

외부 콘텐츠에서 추출한 정보는 곧바로 검증 조리 규칙으로 등록하지 않는다.

검증되지 않은 시간·온도·출력은 실제 가전 설정에 적용하지 않는다.

### 5.4 메뉴명 및 자연어 — 검색형

기능 ID: AG-IN-04

입력:

- 특정 메뉴명
- 자연어 요리 조건

처리:

1. 검색어 정규화
2. 특정 메뉴명은 정확명·별칭을 조회하고 미확정 시 벡터 검색
3. 조건 요청은 벡터 검색으로 후보를 확보하고 필수 가전·재료 등 명시 조건 검증
4. 후보 정렬
5. 사용자 선택 또는 명확한 메뉴 식별
6. 검증 레시피 조회

특정 메뉴명 입력과 자연어 추천 요청을 구분한다.

---

## 6. Catalog 검색 및 데이터 조회

### 6.1 검색 API

GET /v1/catalog/vector-search

Backend 담당자가 제공하는 실제 API 계약을 사용한다.

Agent 내부에 별도의 임베딩 모델 호출 및 벡터 저장 기능을 구현하지 않는다.

### 6.2 Agent 내부 Repository

CatalogRepository의 기능:

- search_dishes(query, limit)
- search_appliances(query, limit)
- get_recipe(recipe_id)
- get_appliance(appliance_id)

실제 HTTP 요청 형식은 Repository에서 변환한다.

Graph에서 직접 HTTP 요청을 반복 구현하지 않는다.

### 6.3 공통 검색 정책

| 입력 | Catalog 조회 방식 | 사용자 결과 |
| --- | --- | --- |
| 식재료 사진 | 재료·조건 기반 벡터 후보 검색 → 레시피 재료 일치·부족 재료·가전 조건 검증 | 추천 후보 3~5개를 기본으로 제시 |
| 자연어 조건 | 조건 기반 벡터 후보 검색 → 명시 조건 검증 | 조건에 맞는 메뉴 추천 |
| 완성 요리 사진 | Vision 식별 → 정확명·별칭 우선 → 미확정 시 벡터 후보 비교 | 식별된 요리 분석 또는 대상 확인 |
| 영상·레시피 링크 | 콘텐츠 추출 → 매핑된 ID·정확명·별칭 우선 → 미확정 시 벡터 후보 비교 | 공유한 요리 하나를 분석하고 일치하는 DB 근거 연결 |
| 직접 입력한 메뉴명 | 정확명·별칭 우선 → 미확정 시 벡터 후보 비교 | 메뉴 상세 또는 사용자 선택 |
| 선택한 메뉴·레시피 또는 등록 가전 | 확정 ID로 상세 조회. 가전 모델명으로 식별할 때는 정확 일치 우선 | 확정한 대상의 상세 정보 |

벡터 유사도는 후보의 검색 순위를 정하는 데 사용한다. 후보를 확정하기 전에 메뉴명·핵심 재료·조리 방식과 출처를 확인한다. 동명이거나 후보 간 구별 근거가 부족하면 사용자 확인으로 넘긴다. 링크 접근에 실패하면 제목이나 레시피 본문을 요청하고, 확인된 정보 범위만 안내한다.

추천에서는 재료와 가전 정보를 실제 레시피 데이터와 비교하고, 부족한 재료나 지원되지 않는 가전을 표시한다. 벡터 검색용 데이터에 재료·조리 방식이 얼마나 포함돼 있는지는 Backend 및 데이터 담당과 확인한다. 메뉴명 위주 임베딩이라면 재료 사진 검색에 레시피 재료 기반 조회나 재정렬을 함께 적용한다. 정확명·별칭 조회와 메뉴–레시피 연결의 제공 여부는 현재 API 계약에서 확인한다.

검증된 레시피 ID와 버전을 확보하고 완료 조건과 가전 설정 범위를 통과하면 조리 세션을 시작할 수 있다. 카탈로그 검색 성공, 메뉴 식별 성공, 검증된 조리 지원 여부를 개별 결과로 기록한다.

### 6.4 필요 데이터

검색 후보:

- entity_type
- entity_id
- name
- similarity 또는 검색 순위

레시피:

- recipe_id
- recipe_version
- verification
- ingredients
- base_servings
- steps
- adjust_rules

가전:

- appliance_id
- model_name
- appliance_type
- capabilities
- supported_modes
- setting_ranges

실제 API 필드명 및 상세 조회 경로는 Backend 계약을 기준으로 매핑한다.

---

## 7. Planning Graph

### 7.1 목적

검증된 레시피를 사용자 환경에 맞는 조리 실행 계획으로 변환한다.

예상 시작·종료 시각을 배치하는 시간표 생성이 아니라 작업 순서, 선행 관계, 재료, 필요한 가전 및 설정을 결정한다.

### 7.2 입력

- recipe_ids: 최대 2개
- servings
- preferences
- appliance_ids
- session_id
- job_id
- 검증 레시피 및 가전 상세 정보

### 7.3 State

- input
- recipes
- appliances
- recipe_versions
- rule_versions
- scaled_ingredients
- task_drafts
- setting_drafts
- errors
- output

### 7.4 노드

| Node | 기능 |
| --- | --- |
| load_recipes | 레시피 및 규칙 조회 |
| validate_recipes | 검증 상태 및 필수 데이터 확인 |
| apply_preferences | 인원·취향 반영 |
| match_appliances | 보유 가전 및 지원 기능 확인 |
| build_drafts | 조리 작업 및 가전 설정 초안 생성 |
| validate_task_flow | 작업 순서·선행 관계·자원 충돌 가능성 검증 |
| build_output | 최종 계획 검증 및 반환 |

처리 순서:

START → load_recipes → validate_recipes → apply_preferences → match_appliances → build_drafts → validate_task_flow → build_output → END

확정된 구조화 레시피를 사용하는 Planning에서는 LLM을 호출하지 않는다.

### 7.5 조리 작업 구성

각 조리 작업에 다음 정보를 부여한다.

- draft_key
- recipe_id
- step_key
- label
- instruction
- depends_on
- resources
- appliance_setting
- done_conditions
- vision_check
- rule_version

검증된 개별 조리 시간은 작업 정보에 포함할 수 있다.

전체 시간표를 위한 start_offset_s, end_offset_s 및 실시간 일정 재계산은 사용하지 않는다.

### 7.6 병행 조리

선행 작업이 완료되고 필요한 자원을 사용할 수 있는 작업은 실행 가능 상태가 된다.

예를 들어 인덕션 작업과 광파오븐의 자동 조리 작업은 독립된 자원을 사용할 경우 병행할 수 있다.

사용자가 직접 수행해야 하는 작업은 중복 진행을 요구하지 않는다.

사용자와 가전을 동시에 사용하는 작업은 resources에 필요한 자원을 모두 기록한다.

Backend가 실제 진행 상태에 따라 실행 가능한 작업을 활성화한다.

### 7.7 출력

- 적용 재료량
- 준비물
- 조리 단계
- 선행 작업 관계
- 병행 가능한 작업
- 가전 배정 및 설정 제안
- 완료 확인 조건
- 사진 확인 지점
- 규칙 버전

---

## 8. Cooking Graph

### 8.1 목적

사용자가 조리 중 제출한 사진과 답변을 활용하여 현재 작업 상태를 판단하고 다음 행동을 안내한다.

### 8.2 State

- input
- ctx
- vision
- safety
- route
- retake_reason
- observations
- observation_sources
- judgement
- next_action
- delta_s
- reason
- question
- asked_count
- message
- output

이미지 바이트와 비밀정보는 State에 저장하지 않는다.

### 8.3 노드 구성

| Node | 기능 |
| --- | --- |
| load_context | 현재 작업 및 검증 규칙 확인 |
| analyze_image | 사진 로드 및 Vision 통합 분석 |
| check_safety | 위험 신호 평가 |
| check_quality | 품질 및 촬영 대상 검증 |
| evaluate_rules | 조리 상태 규칙 평가 |
| validate_adjustment | 현재 작업 보정 가능 범위 검증 |
| ask_question | 추가 질문 및 답변 처리 |
| compose_message | 사용자 안내 생성 |
| build_output | 계약 검증 및 반환 |

### 8.4 처리 흐름

START

→ load_context

→ analyze_image

→ check_safety

안전 STOP이면 일반 조리 판단을 중단하고 안전 안내를 반환한다.

위험 신호 평가 후 사진 품질과 대상을 확인한다.

사진이 부적합하면 재촬영을 요청한다.

사진이 적합하면 규칙 평가를 수행한다.

규칙 평가 결과:

- NORMAL: 관찰 기준 충족
- ADJUST: 현재 작업의 보정 필요
- UNKNOWN: 근거 부족

필요한 경우 추가 질문을 생성한다.

모든 결과는 계약 모델로 변환하여 Backend에 반환한다.

### 8.5 결과 분기

| 상태 | 다음 행동 |
| --- | --- |
| NORMAL | 완료조건 확인 또는 다음 작업 안내 |
| ADJUST | 현재 조리 단계 보정 안내 |
| UNKNOWN + 사진 불량 | 재촬영 |
| UNKNOWN + 질문 가능 | 추가 질문 |
| UNKNOWN + 판단 불가 | 사용자 직접 확인 〔D-001·D-002〕 |
| STOP | 안전 보류 |

NORMAL은 사진의 관찰 기준을 충족했다는 의미다. 실제 식품 안전 및 조리 완료를 자동 확정하지 않는다.

### 8.6 보정 처리

검증된 규칙에서 허용하는 경우에만 현재 조리 작업의 보정안을 제공한다.

예:

- 추가 조리 필요 안내
- 조리 상태 재확인 요청
- 검증된 범위 내 개별 가전 설정 변경 제안

delta_s는 필요한 경우 현재 작업에 대한 추가 조리 시간 제안으로만 사용한다.

이후 작업의 예상 시작·완료 시각을 다시 계산하지 않는다.

가전 설정을 변경해야 할 경우 Backend 검증과 사용자 승인을 거친다.

---

## 9. 조리 시간 및 진행 상태 관리

### 9.1 전체 경과 시간

조리 시작 시점을 기준으로 0초부터 경과 시간을 측정한다.

elapsed_s = 현재 시각 - 조리 시작 시각

Backend가 cook_started_at과 cook_finished_at을 관리한다.

Frontend는 화면에서 경과 시간을 갱신하고 앱 재접속 시 Backend 기준 시각을 이용하여 복원한다.

Agent가 매초 실행되거나 DB에 매초 시간을 기록할 필요는 없다.

### 9.2 전체 완료

모든 필수 조리 작업이 완료되고 안전 보류가 해제된 경우 전체 조리를 완료한다.

총 조리 시간은 cook_finished_at - cook_started_at으로 계산한다.

### 9.3 개별 작업 시간

필요한 경우 다음 정보를 기록할 수 있다.

- 실제 작업 시작 시각
- 실제 작업 완료 시각
- 가전에 설정된 조리 시간
- 검증된 추가 조리 시간
- 조리 상태 확인 시점

개별 가전 타이머와 전체 조리 경과 시간은 구분한다.

### 9.4 사용하지 않는 기능

- 전체 예상 시간표 실시간 갱신
- 미래 작업 시작 시각 재계산
- 예상 완료 시각 자동 재계산
- 조리 지연에 따른 전체 일정 재배치

전체 경과 시간에는 질문 대기 및 사용자의 실제 조리 과정 중 발생한 대기 시간을 포함하는 것을 기본 정책으로 한다.

---

## 10. 모델·Tool 및 조리 상호작용

| 기능 | MVP 실행 방식 | 출력과 후속 처리 |
| --- | --- | --- |
| 식재료·완성 요리 사진 | GPT-4.1 mini 이미지 입력 | 품질, 재료·요리 후보, 관찰 특징 → 카탈로그 검색 |
| 포장 이미지 글자 추출 | GPT-4.1 mini 이미지 입력 | 읽힌 원문, 제품명, 조리 모드, 숫자, 단위, 근거 문구 → 검증 |
| 링크 요리 분석 | 콘텐츠 조회 Tool + GPT-4.1 mini 텍스트 입력 | 대상 메뉴, 추출 가능한 재료·단계, 출처 → 카탈로그 연결 |
| 자유 질문 및 음성 의도 | GPT-4.1 mini 텍스트 입력 | 의도, 대상 카드, 답변 또는 확인 질문 |
| 조리 상태 이미지 | GPT-4.1 mini 이미지 입력, 사진당 기본 1회 | 품질·대상·관찰값·안전 신호 → Cooking Graph 판정 |
| STT·TTS | 기존 Flutter STT와 Gemini TTS | 전사문 전달, 짧은 안내 재생 |
| 선택 기능인 이미지 생성 | 필요 시 GPT Image를 비동기 호출 | 플레이팅 참고 이미지, 화면에 AI 생성 표시 |

GPT-4.1 mini는 1차 통합 후보이며 실제 계정과 평가셋에서 확인한 모델 ID를 환경변수로 고정한다. 〔D-014〕 dev 배포 모델은 12/14부터 **`gpt-6.1-terra`**(사진 인식·조리 중 사진·대화는 `RECOGNITION_VISION_MODEL`, Planning은 `PLANNING_LLM_MODEL`, 배포 설정 `backend/compose.ec2.yaml`). 코드 기본값은 `gpt-4.1-mini` 그대로다. 운영 호출은 서버 측 OpenAI 클라이언트를 공유하고, 이미지 추출·조리 관찰·자유 질문의 프롬프트와 출력 스키마는 작업별로 둔다. Pydantic으로 출력 스키마를 검증한다. 기존 Catalog 임베딩과 검색 API를 재사용한다.

### 10.1 포장 텍스트 추출과 검증

한 번의 이미지 호출에서 읽힌 원문과 구조화된 값을 함께 받는다. 모드·시간·온도·출력은 값과 단위를 각각 저장하고, 구조화한 값이 원문 근거와 일치하는지 코드로 확인한다. 같은 모델이 반환한 원문과 값의 일치는 형식 확인에 사용한다. 독립 확인에는 승인된 제조사 자료, 검증된 제품 데이터 또는 별도 OCR 결과를 사용한다.

글자가 흐리거나 반사되거나 숫자·단위·대응 모드가 모호하면 대상 구역 재촬영 또는 사용자 확인을 요청한다. 검증을 통과한 조리 설정만 제안할 수 있다. MVP 평가셋에서 핵심 필드 오독으로 기준을 충족하지 못하면 Google Cloud Vision OCR을 포장 경로에 추가하고 같은 표본으로 다시 측정한다.

### 10.2 원카드와 음성 대화

Planning은 검증 레시피의 실행 단계를 원카드로 변환한다. 카드에 task_id, 수행 지시, 선행 작업, 가전, 완료 조건, 사진 확인 기준, 규칙 버전을 연결한다. 카레·가라아게는 하나의 검증된 대표 레시피에서 오븐과 인덕션 작업을 각각 카드로 표현한다. 준비 작업이 끝나면 자원 충돌이 없는 작업을 함께 활성화할 수 있다.

Flutter의 기존 STT 전사문을 사용한다. 다시 읽기와 화면 이동은 기존 앱 동작을 사용한다. 자유 질문은 서버가 현재 카드, 활성·완료 작업, 확인된 가전 상태, 관련 레시피 지시를 조회하고 GPT에 답변을 요청한다. 대상이 모호하면 확인 질문을 한다. 사진 요청 의도는 해당 카드의 촬영 화면으로 연결한다. 완료·승인·가전 전송은 명시적인 앱 이벤트와 Backend 검증을 거쳐 반영한다. 버튼을 누르고 한 번씩 발화하는 방식을 MVP 기본값으로 둔다.

### 10.3 조리 상태 사진

Worker는 session_id, task_id, task_version과 해당 카드의 점검 규칙을 기준으로 Vision을 호출한다. 출력은 quality, target_match, safety_signals, observations, evidence로 구성한다. 관찰값은 규칙에 정의된 값 또는 cannot_determine으로 제한한다. 모델 자체 confidence는 판정 기준에서 제외한다. Cooking Graph는 안전 신호를 우선 평가하고, 재촬영·추가 질문 또는 정상·보정·판단 불가 분기로 이어진다. Backend가 적용 직전 task_version을 비교하고 보정 범위와 필수 완료 조건을 검증한다.

### 10.4 이미지 생성과 호출 정책

플레이팅 예시가 필요한 경우에만 이미지 생성 기능을 별도 작업으로 제공한다. 조리 완료 및 이력 저장은 생성 작업과 독립적으로 처리한다. 생성 결과는 참고 이미지로 표시한다.

Vision 기본 타임아웃은 25초로 두고 SDK 자동 재시도는 비활성화한다. Worker 정책으로 일시적 제공자 오류를 재시도하고, 한도 초과나 실패는 UI에 전달한다. 모델 장애와 이미지 정보 부족을 각각 기록한다. 링크 분석과 이미지 생성은 사진 판정과 별도 실행 시간 예산을 적용한다.

---

## 11. 규칙 및 레시피 데이터

초기 규칙 파일 위치:

backend/agent/recipes/

데이터 구조:

- recipe_id
- recipe_version
- rule_version
- verified
- source
- ingredients
- base_servings
- steps
- resources
- depends_on
- done_conditions
- vision_check
- observations
- judgement_rules
- adjustment_limits
- safety_rules
- questions
- message_templates

시연 메뉴 2개의 검증 규칙부터 구축한다.

검색된 메뉴가 1,675건이라고 해서 모든 메뉴에 검증된 조리 규칙이 존재하는 것은 아니다.

### 평가 규칙

1. 관찰값 허용 목록 검증
2. 우선순위 기반 규칙 평가
3. 근거 부족 시 UNKNOWN
4. 기본값 NORMAL 금지
5. 질문은 실제 부족한 정보를 보완할 때만 생성
6. 사용자 답변과 Vision 관찰값의 출처 구분
7. 미검증 규칙의 실제 조리 적용 금지
8. 규칙 버전 변경 시 기존 세션의 기준 유지

PostgreSQL 규칙 저장소는 실제 검증 데이터 관리 체계가 준비된 이후 연결한다.

---

## 12. Backend–Agent 계약

### 12.1 진입점

```
def run_plan(data: dict) -> dict: ...
def run_photo_check(data: dict) -> dict: ...
def resume_photo_check(data: dict) -> dict: ...
def run_menu_recognition(data: dict) -> dict: ...
```

기존 Worker의 진입점을 유지한다.

run_menu_recognition 내부에서 입력 종류에 따라 처리 모듈을 선택한다.

- ingredients_photo
- dish_photo
- package_photo (신규 입력 유형 제안, 계약 확장 후 활성화)
- link

새로운 진입점이 필요하면 Worker 계약 변경과 함께 추가한다.

### 12.2 C0

기존 계약 모델을 활용한 연결 검증 단계다.

지원 범위:

- 기본 메뉴 인식 결과
- 기본 조리 계획
- NORMAL
- UNKNOWN
- RETAKE
- ANSWER_QUESTION
- 동일 Job 재개

C0는 실제 조리 보정 및 안전 보류를 완료한 상태로 간주하지 않는다.

### 12.3 C1

실제 기능 적용을 위해 필요한 계약 확장이다.

AgentPhotoInput:

- 기존 필드 유지
- recipe_id
- step_key
- rule_version
- extra_s_left 또는 현재 작업 보정 한도
- scenario 선택값

TaskDraft:

- draft_key
- recipe_id
- step_key
- label
- instruction
- depends_on
- resources
- done_conditions
- appliance_setting
- rule_version

검증된 개별 조리 시간은 필요에 따라 포함한다.

PlanOutput:

- task_drafts
- applied_ingredients
- setting_drafts
- rule_versions

PhotoOutput:

- NORMAL / ADJUST / UNKNOWN
- next_action
- delta_s
- safety
- evidence
- unknown_reason
- question
- rule_version

MenuResult 확장:

- 입력 유형
- 인식된 재료
- 추천 메뉴 후보
- 선택 또는 식별된 메뉴
- 분석된 레시피 정보
- 출처
- 검증 상태
- 추가 확인 필요 정보

기존 계약의 extra=forbid를 준수한다. Backend가 해당 필드를 지원하기 전에는 임의로 반환하지 않는다.

### 12.4 제거할 계약 항목

v2.0에서 제안한 다음 항목은 Agent와 Backend 공통 개발 범위에서 제외한다.

- start_offset_s
- end_offset_s
- 실시간 timeline 변경 목록
- 일정 재계산 요청
- 예상 완료 시각 갱신

단, 이미 구현된 공통 모듈이나 DB 컬럼이 있다면 담당자 확인 없이 삭제하지 않는다.

---

## 13. Checkpoint 및 추가 질문

- SqliteSaver 사용
- /data/agent_checkpoints.sqlite
- 업무 DB와 분리
- thread_id = job_id
- 사진 재촬영은 새 Job
- 추가 답변은 동일 Job
- 질문은 기본적으로 Job당 1회
- 질문 ID와 선택지 검증
- 이미지 바이트 저장 금지

질문 처리:

1. 부족한 관찰값 확인
2. 적절한 질문 선택
3. LangGraph interrupt
4. waiting_input 반환
5. Celery 실행 종료
6. 사용자 답변 수신
7. 동일 Job 재등록
8. 기존 Checkpoint 복원
9. 답변 검증
10. Command(resume) 실행
11. 규칙 재평가
12. 최종 결과 반환

장애 복구:

- 완료된 결과는 검증 후 재사용
- 질문 대기 상태는 기존 질문 복원
- 동일 답변 재전달의 중복 처리 방지
- 동일 thread 동시 실행 차단
- Checkpoint가 없는 재개는 오류 처리
- Worker 재시작 후 복원 검증

Backend 실행 임대와 Graph 저장소의 동시 실행 방지를 함께 고려한다.

---

## 14. 공용 cooking_core

위치:

backend/app/core/cooking_core.py

Backend 담당자가 소유하고 Agent 담당자가 리뷰한다.

주요 책임:

- validate_task_dependencies: 작업 선행 관계 및 순환 검증
- get_ready_tasks: 현재 실행 가능한 작업 확인
- validate_resource_usage: 사용자 및 가전 자원 중복 검증
- scale_ingredients: 검증된 분량 계산
- validate_adjustment: 현재 작업의 보정 범위 검증
- validate_setting: 가전 설정 범위 검증
- validate_completion: 필수 완료 조건 검사

위 함수명은 v2.1의 공용 모듈 개발 기준 제안이다.

기존 D3 시그니처 및 실제 코드와 대조하여 하나의 정본으로 통일한다.

기존 build_timeline, reschedule_from 등 시간표 기반 함수는 이번 Agent의 필수 구현 범위에서 제외한다.

개별 가전 타이머 및 작업 완료 알림은 필요에 따라 Backend에서 별도로 관리한다.

---

## 15. 안전 정책

위험 신호는 사진 품질 및 일반 조리 판단보다 먼저 평가한다.

STOP 결과:

- judgement=UNKNOWN
- next_action=STOP_FOR_SAFETY
- safety.level=STOP
- delta_s 없음
- 고정 안전 안내

Backend는 안전 보류 상태를 관리하고 일반 작업 완료 및 보정 적용을 차단한다.

사용자 확인 없이 안전 보류를 해제하거나 자동 가열을 시작하지 않는다.

사진만으로 내부 익힘과 내부 온도를 확정하지 않는다.

실제 조리 적용 전 다음 조건을 확인한다.

- C1 계약 지원
- 검증된 조리 규칙
- 안전 보류 및 해제
- 가전 설정 범위 검증
- 필수 사용자 안전 확인·안전 최소 시간 및 완료 조건 〔D-001·D-002〕
- Backend 통합 테스트

원격 가열 시작은 구현하지 않는다.

실제 ThinQ 상태 조회와 Mock 설정 전송은 구분하여 표시한다.

---

## 16. 폴더 구조

```
backend/
├── app/
│   ├── api/
│   ├── core/
│   │   └── cooking_core.py
│   ├── schemas/
│   │   └── contracts.py
│   ├── repositories/
│   ├── services/
│   └── workers/
│
├── agent/
│   ├── entrypoints.py
│   ├── settings.py
│   ├── contract_adapter.py
│   ├── checkpoint.py
│   │
│   ├── intake/
│   │   ├── ingredients.py
│   │   ├── dish.py
│   │   ├── content.py
│   │   └── recommendation.py
│   │
│   ├── planning/
│   │   ├── state.py
│   │   ├── nodes.py
│   │   └── graph.py
│   │
│   ├── cooking/
│   │   ├── state.py
│   │   ├── nodes.py
│   │   └── graph.py
│   │
│   ├── providers/
│   │   ├── base.py
│   │   ├── mock.py
│   │   ├── openai_vision.py
│   │   ├── openai_text.py
│   │   └── gemini_vision.py
│   │
│   ├── repositories/
│   │   ├── base.py
│   │   ├── catalog.py
│   │   └── files.py
│   │
│   ├── rules/
│   ├── vision/
│   ├── recipes/
│   └── tests/
│
├── migrations/
├── tests/
├── .env
├── .env.example
├── Dockerfile
├── requirements.txt
└── compose.yaml
```

intake는 입력 유형별 기능을 처리하는 일반 Python 모듈이다.

독립적인 Supervisor나 추가 멀티 에이전트로 구성하지 않는다.

기존 Backend 폴더는 재배치하지 않는다.

---

## 17. 환경변수 및 API 키

실제 API 키 위치:

backend/.env

기존 Backend 환경변수는 유지하고 다음 설정을 추가한다.

```
AGENT_MODULE=agent.entrypoints
CONTRACT_LEVEL=C0

VISION_PROVIDER=openai
VISION_MODEL=gpt-4.1-mini   # 〔D-014〕 dev 실제 값: RECOGNITION_VISION_MODEL=gpt-6.1-terra
TEXT_MODEL=gpt-4.1-mini     # 〔D-014〕 dev 실제 값: PLANNING_LLM_MODEL=gpt-6.1-terra
VISION_TIMEOUT_S=25

OPENAI_API_KEY=
GEMINI_API_KEY=

CATALOG_BASE_URL=http://api:8080
CATALOG_TIMEOUT_S=5

CHECKPOINT_PATH=/data/agent_checkpoints.sqlite
```

Docker Compose에서 필요한 환경변수를 Worker에 전달한다.

CATALOG_BASE_URL은 실제 Docker 서비스명을 확인한다.

모델명은 실제 API 지원 여부 확인 후 지정한다.

API 키를 소스코드, Flutter, GitHub, Docker 이미지, 로그에 기록하지 않는다.

AWS 배포 환경에서는 SSM Parameter Store 또는 팀의 승인된 비밀관리 방식을 사용한다.

---

## 18. 테스트 및 검증

| 기능 | 완료 기준 |
| --- | --- |
| 식재료 사진 | 실제 재료 목록 인식 및 여러 요리 후보 반환 |
| 요리 사진 | 대상 요리 식별 및 레시피 조회 |
| 링크 분석 | 접근 가능한 콘텐츠에서 특정 요리 정보 추출 |
| 링크 실패 | 접근 불가·정보 부족 시 명시적 안내 |
| Catalog 검색 | 실제 PostgreSQL 검색 API 연동과 입력별 검색 경로 검증 |
| 추천 검색 | 보유 재료·누락 재료·가전 조건을 반영한 상위 후보 평가 |
| 단일 메뉴 매칭 | 별칭·유사 메뉴·동명이 메뉴·DB 미등록 사례에서 오매칭과 확인 분기 검증 |
| 링크 원본 보존 | 원본과 DB의 조리법이 다를 때 차이 표시 및 사용자 선택 확인 |
| 확정 ID 조회 | 사용자 선택 뒤 동일 ID와 버전으로 상세 조회 및 검증된 레시피 적용 |
| 가전 검색 | 모델명 및 가전 상세 정보 확인 |
| 검증 데이터 | 미검증 레시피 실제 적용 차단 |
| Planning | 순서·선행 관계·가전 설정 검증 |
| 병행 조리 | 사용자·가전 자원 충돌 방지 |
| Vision 분석 | 정상·흐림·어두움·오대상 분기 |
| 추가 질문 | interrupt/resume 정상 처리 |
| 보정 | 현재 조리 작업에만 적용 |
| 체크포인트 | Worker 재시작 및 재배달 복구 |
| 경과 시간 | 0초 시작·앱 재접속·완료 시 실제 시간 저장 |
| 안전 | STOP 우선 및 일반 진행 차단 |
| Backend 통합 | Agent 결과 저장 및 화면 조회 |
| 배포 E2E | 클라우드 환경에서 전체 고객 흐름 검증 |

모델 비교용 사진과 최종 평가용 사진을 분리한다. 포장별 모드·시간·온도·출력의 값·단위 정확 일치율과 미확인 값을 잘못 적용한 건수를 기록한다. 자유 음성 질문은 주방 소음 조건에서 전사 실패율, 의도 일치율, 현재 단계 기준 답변 정확도를 기록한다. 대표 시연 메뉴에서 링크와 사진 입력이 같은 검증 레시피를 선택했을 때 같은 카드 흐름으로 이어지는지 확인한다.

시연 메뉴 2개, 메뉴당 Vision 체크 지점 2~3곳부터 검증한다.

사진은 정상·보정 필요·흐림·어두움·가림·다른 대상·판단 불가 유형으로 구성한다.

실제 위험 상황을 의도적으로 재현하지 않는다.

평가 지표:

- 식재료 인식 정확도
- 추천 메뉴 적합도 및 상위 K개 내 정답 후보 포함률
- 특정 메뉴 오매칭률 및 근거 부족 시 확인 전환율
- 요리 식별 정확도
- 콘텐츠 정보 추출 정확도
- 조리 관찰값 정확도
- 재촬영 판단 정확도
- 위험 신호 미탐 및 오탐
- 질문 후 재개 성공률
- 고객 작업 완료율
- p50/p95 응답시간
- API 호출 수 및 비용

검증 결과에는 표본 수, 분모, 측정 조건 및 실패 사례를 명시한다.

---

## 19. 개발 일정

Agent 개발과 Backend 계약 변경은 병렬로 진행한다.

| 단계 | 작업 | 목표일 |
| --- | --- | --- |
| P0-1 | Agent 골격 및 C0 연결 | 12/4 |
| P0-S | Catalog 검색 연동 | 12/4~6 |
| P0-2 | Cooking Graph 및 Checkpoint | 12/5 |
| P0-3 | 규칙 모델 및 평가 | 12/5 |
| P0-4 | 실제 Vision Provider | 12/6 |
| P0-IN | 식재료·요리 사진 및 링크 처리 | 12/6~8 |
| P0-5 | C1 계약 전환 | 12/7 |
| P0-6 | Planning Graph | 12/8~9 |
| P0-7 | 공용 작업 검증 및 전체 통합 | 12/9~11 |
| 최종 검증 | 배포 E2E 및 산출물 | 12/12~13 |
| 제출 | 최종 산출물 제출 | 12/14 |

입력 처리의 핵심 기능부터 구현한다. 지원하지 않는 링크에 대한 추가 플랫폼 확장 및 고급 개인화 기능은 후속 범위로 분리한다.

---

## 20. 팀원별 개발 가이드

### Agent 담당

- 입력 유형별 분석 모듈
- CatalogRepository
- AI Provider
- Planning Graph
- Cooking Graph
- Checkpoint
- 규칙 평가
- 테스트 및 개선

### Backend 담당

- Catalog API 계약 제공
- 레시피 및 가전 상세 조회
- C1 계약 반영
- 실제 조리 상태 관리
- 작업 선행 관계 및 실행 가능 상태 처리
- 전체 조리 시작·완료 시각 관리
- 안전 보류 및 보정 결과 검증
- 조리 이력 저장

실시간 일정 재계산은 이번 구현 범위에서 제외한다.

### DB·데이터 담당

- 메뉴–레시피 연결 정보
- 검증 레시피
- 재료 구성 및 조리 단계
- 가전 사양
- Vision 판단 규칙
- 버전 및 검증 상태

### Frontend 담당

- 식재료 사진 및 요리 사진 입력
- 링크 공유 내보내기
- 메뉴 추천 및 선택 UI
- 조리 계획 화면
- 경과 시간 표시
- 조리 단계 및 병행 작업 표시
- 사진·답변·재촬영 UI
- 안전 보류 화면
- 조리 완료 및 이력 조회

### CI/CD 담당

- Agent Docker 패키징
- AI API 환경변수 주입
- SSM 설정
- PostgreSQL 연결
- Checkpoint 영속 볼륨
- 실제 배포 환경 검증

---

## 21. 협업 규칙

Agent 담당 영역:

- backend/agent/**
- docs/agent/**

공통 관리 영역:

- backend/app/schemas/contracts.py
- backend/app/core/cooking_core.py
- backend/app/workers/jobs.py
- backend/app/services/
- Dockerfile
- requirements.txt
- compose*.yaml

공통 계약은 Backend 담당자에게 변경 기준을 전달하고 상호 검토한다.

CODEOWNERS는 공통 계약 및 핵심 배포 설정을 중심으로 보호한다.

기존 팀원 코드를 임의로 변경하거나 삭제하지 않는다.

개발 단계별 테스트 결과와 계약 변경 사항은 D5에 반영한다.

---

## 22. 변경 기록

### v2.3

- OpenAI 중심 모델 정책, 포장 텍스트 검증, 원카드와 음성·사진 상호작용, 선택형 이미지 생성, 서비스 흐름도를 추가했다.

### v2.2

- 입력 종류별 카탈로그 조회 경로와 벡터 검색 조건을 명시했다.
- 링크의 원본 분석, DB 동일 메뉴 연결, 검증 레시피 선택을 구체화했다.
- 검색 품질과 실제 조리 지원을 각각 검증할 수용 기준을 추가했다.

## 23. 개발 착수

Agent 골격, 기존 Worker 연결, Catalog 조회, 입력 처리 모듈, Cooking Graph 및 규칙 평가부터 개발을 시작한다.

최신 PR과 실제 계약을 먼저 확인하고 공통 계약 변경 사항을 Backend 담당자에게 전달한다.

실제 조리 적용은 검증된 데이터와 안전·보정 계약이 완성된 이후 수행한다.

이 문서를 Agent 개발 기준으로 사용하고 이후 변경은 본 문서의 변경 이력에 기록한다.