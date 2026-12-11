# 결정표

- 결정권자: 한부용(작업 명세 2장). 형식은 작업 명세 6장을 따른다.
- 결정은 여기 기록된 뒤에만 기준이 된다. 명세에 반영하고, 각 담당자가 명세를 보고 코드를 고친다.

## D-001 중심온도 측정 제거 (B2) — 결정됨

| 항목 | 내용 |
|---|---|
| 결정 | **중심온도 측정 단계를 명세와 코드에서 제거한다.** 온도계 측정값 없이도 조리를 진행할 수 있어야 한다 |
| 결정일·결정자 | 2026-12-10, 한부용 |
| 근거 | 12/10 팀 채팅에서 "가정에 온도계가 없다"는 문제 제기와 팀 의견(팀 채팅 요약 "중심온도 단계"(비공개, `private/60_chat/`)), 김아현·김민 진술(원 요청). 기획서 v5에는 중심온도 측정 요구가 없다(397행(로컬 사본 399행)은 "사진만으로 내부 온도나 식품 안전을 확정하지 않는다"만 있음) |
| 경위 | 메뉴를 가라아게로 바꾼 뒤 D2·D3에 들어갔고, PR #81에서 식약처 기준 75℃·1분 규칙이 됐다. #134(12/10)는 422 오류를 해결하려고 Flutter에 측정 입력을 추가했고, 같은 날 김아현은 로컬에서 입력창을 제거했다 |
| 유지하는 원칙 | 앱은 사진만으로 속까지 익었는지 확정하지 않는다(v5 397행(Notion 최종본 기준, 로컬 사본은 399행)). 익힘 확인은 사용자가 하고, 단계 진행도 사용자가 결정한다(김민 정리) |
| 후속 결정 | D-002에서 결정됨 |

### 명세 반영 대상

| 문서 | 위치 | 할 일 |
|---|---|---|
| D2 화면 설계서 | 101행(Notion 원본 103행) "가라아게 안전 확인" | 측정 입력 제거, 사용자 확인으로 변경 |
| D3 API Contract | 259행(Notion 원본 261행) "중심 온도 기준 … `verified: true`" | 삭제 |
| D3 계약의 `EVT-13` 관련 정의 | (조사에서 위치 확인) | 측정 검증 이벤트 제거 또는 사용자 확인으로 변경 |
| D6 테스트·검증 | `TC-19` 가라아게 필수 안전 확인(v0.3 추가) | 측정 없는 확인으로 수정 |
| 모노레포 `docs/contracts/cooking-session-contract.md` | 219·221·231·239행 | 측정 확인 계약 제거 |

### 담당자별 코드 작업 (`origin/main` 00583c3 기준, 코드는 담당자가 수정)

| 영역 | 파일 | 담당 |
|---|---|---|
| Agent Cooking | `backend/agent/cooking/engine.py`, `schemas.py`(`CORE_TEMPERATURE`, `FOOD_THERMOMETER`), `validator.py`, `backend/playground/cooking_panel.py`, `backend/agent/tests/test_cooking_generated_policy.py` | 한부용(Cooking 예외) |
| Agent Planning | `backend/agent/planning/autogen.py`, `backend/agent/tests/test_autogen.py`, Planning WIP의 온도계 분기(#149·#152) | 안지성(12/11 확인). Recommendation `engine.py`·`policy.json`은 키워드 오탐이라 제외(안지성 Q07) |
| Backend | `backend/app/schemas/contracts.py`, `backend/app/services/agent_cooking.py`, `backend/tests/test_agent_cooking.py` | 김민 |
| Flutter | `frontend/lib/plan/cooking_plan_api.dart`, `frontend/lib/prototype/prototype_flow.dart`, `frontend/assets/prototype_v7/navigation.js`(226행 측정 전송, T-C5), `frontend/test/agent_cooking_flow_test.dart`, `frontend/test/cooking_plan_api_test.dart` | 김아현(로컬 제거분 push) |

- 파일 목록은 `CORE_TEMPERATURE|FOOD_THERMOMETER|SAFETY_MEASUREMENT|measurement_required|minimum_c` 키워드 검색 결과다. 정확한 수정 범위는 조사(T-C1·C2·C4)에서 확정한다.
- 순서: 생산자(Agent·Backend)가 측정 없이 완료를 허용 → 소비자(Flutter) 입력 제거 → 측정 필드 정리(작업 명세 8장 2번).

## D-002 중심온도 대신 사용자 안전 확인 (B2 후속) — 결정됨

| 항목 | 내용 |
|---|---|
| 결정 | 가라아게 익힘 단계를 측정 확인(`CORE_MEASUREMENT_REQUIRED` → `MEASUREMENT`)에서 **기존 사용자 안전 확인**(`SAFETY_CONFIRMATION` 확인 대화상자)으로 바꾼다. 문구 예: "닭고기 속까지 익었는지 확인하세요". **서버 시각 기준 안전 최소 시간 검사(`SAFETY_MINIMUM_UNMET`)는 유지**한다. 사진은 보조 안내로만 쓰고 익음을 확정하지 않는다(v5 397행(Notion 최종본 기준, 로컬 사본은 399행)) |
| 결정일·결정자 | 2026-12-10, 한부용 |
| 근거 | 새 기능 없이 이미 있는 경로를 쓴다. 위생 확인 단계가 같은 방식으로 동작 중이다: Agent `validator.py:41`(`HYGIENE_CONFIRMED`→`SAFETY_REQUIRED`), Backend `agent_cooking.py:115-116·180`(`SAFETY_CONFIRMATION`, 미확인 시 `SAFETY_CONFIRMATION_REQUIRED`), Flutter `cooking_plan_api.dart:447`, `prototype_flow.dart:1208-1217`. 최소 시간 검사는 `engine.py:206`(메시지 문구는 22행) |
| 확인 결과(T-C1, main 검증) | **걸려 있지 않다.** 자동 생성 정책은 모든 단계의 `min_elapsed_sec`를 0으로 둔다(`backend/agent/planning/autogen.py:415`). 육류 75℃·60초(`safety_rules.json:7`)는 측정 유지 시간이라 서버 경과 시간으로 옮길 근거가 없다. → **최소 시간 값과 기산 이벤트를 새로 결정해야 한다(안전·개별 결정, findings G3)** |

### 명세 반영
- D-001의 반영 대상 문서에서 측정 확인 대신 "사용자 안전 확인 + 안전 최소 시간"으로 쓴다(D2 101행, D3 `EVT-13`·259행 및 T-S1 보완절의 추가 위치, D6 `TC-19`, `cooking-session-contract.md`).

### 담당자별 코드 작업 (D-001 표에 더해)
| 영역 | 할 일 | 담당 |
|---|---|---|
| Agent Cooking | 가라아게 익힘 단계가 사용자 확인 코드를 쓰도록 변경, 측정 스키마·검증 정리, 안내 문구 | 한부용(Cooking 예외) |
| Backend | `MEASUREMENT` 분기 정리, `SAFETY_CONFIRMATION` 그대로 사용 | 김민 |
| Flutter | 측정 입력 제거, 기존 안전 확인 대화상자 사용 | 김아현 |

## D-003 개발 명세 정본은 Notion (G6, 원래 기준 확인) — 결정됨

| 항목 | 내용 |
|---|---|
| 결정 | **개발 명세(D1~D6)의 정본은 Notion 개발 명세서**다. 이 저장소의 `standard/`는 Notion에 반영할 수정안이다. 한부용 로컬(`D:\final_project`)의 명세는 개인 정리본이라 Notion과 다를 수밖에 없고 기준이 아니다 |
| 경위 | 팀 공식 명세는 처음부터 Notion이었다. 새로 정한 것이 아니라, audit 문서가 정본을 "결정 대기"로 적고 모노레포 `docs/specs/`를 추천했던 것을 바로잡는 확인이다 |
| 결정일·결정자 | 2026-12-11, 한부용 |
| 기준 순서 | 기획서 v5 → 결정표 → Notion 개발 명세서 → `standard/` 수정안 → `sources/` 사본 |
| 남은 것 | 승인된 수정안을 Notion에 옮기는 담당·방식. 타입의 기준(OpenAPI·`app.schemas.contracts`·모노레포 계약서 중 무엇을 따를지)은 G6에 남겨 G1과 함께 정한다 |
