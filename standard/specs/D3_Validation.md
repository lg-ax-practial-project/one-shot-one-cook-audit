# Validation

> ⚠️ **임시 개발 명세서 — 최종 아님** (v0.11, 2026-12-14 갱신) · 진행에 따라 계속 최신화한다. 개발은 이 문서를 따르고, 최종 확정 시 공식본인 Notion `개발 명세서`에 반영한다(D-004) · 원문: `sources/20_spec/Validation.md` · 표시 규칙·임시값 목록은 [README](README.md)
> 이 판은 원문 양식을 유지하고 결정표(`audit/decisions.md`)와 쟁점 목록(`audit/findings.md`)만 반영했다. `〔D-…〕`는 확정, `〔임시·G…〕`는 audit 추천을 임시값으로 넣은 것이다(결정되면 값만 바꾼다).
> - D-001로 바뀌는 테스트와 TC-19 대체안은 `audit/reports/R2-r2-c2-sonnet-2.md` 4·5절을 따른다.


# 원샷원쿡 계약 검증 v1.1

아래는 실행 결과가 아닌 테스트 계획이다. Mock 계약 통과와 실제 Vision/실물 조리 검증을 구분한다.

## 13. 검증 시나리오와 계약 테스트

초안 체크리스트를 통과 기준이 있는 테스트로 바꿨습니다. A·C·D는 자동 테스트로 만들어 PR마다 돌리고 **해당 단계 필수 테스트 100% 통과**가 병합 조건입니다(NFR-20 "필수 테스트는 모두 통과"). B는 1차-A 연결 후 수동으로 시작해 D6 배포 E2E로 옮깁니다.

### A. 스키마 계약 (담당 한부용·김아현, 12/3부터)

| ID | 확인 내용 | 통과 기준 |
| --- | --- | --- |
| TC-API-01 | 1차-A 스텁·실제 응답이 `response_model` 검증을 통과 | 검증 오류 0건 |
| TC-API-02 | 요청에 모르는 필드·잘못된 Enum 전송 | 422 `INVALID_INPUT` |
| TC-API-03 | CI에서 `openapi.json`을 다시 생성해 커밋본과 비교 | 차이 0 (수동 편집 방지) |
| TC-API-04 | 스텁 응답 fixture를 Flutter 모델로 파싱 | 모든 fixture 파싱 성공, 모르는 Enum은 진행 중단 처리 |

### B. 핵심 흐름 (담당 전원, 12/4 스텁 → 12/9 배포)

| ID | 시나리오 | 기대 결과 |
| --- | --- | --- |
| TC-E2E-01 | 카레+가라아게로 API-01 → 폴링 → API-23 | `ready` 후 `cooking`, 모든 task에 `planned_*`, `alerts` 수 = 계획된 알림 수 |
| TC-E2E-02 | `normal_` 사진 → \(다음\) | GO_NEXT → EVT-01 수락, 다음 task `active` |
| TC-E2E-03 | `adjust_` 사진 | 버전 +1, 해당 task `duration_s` 증가, 미시작 task 시각은 그대로 〔반영·한부용〕(G9), `alerts` 교체 |
| TC-E2E-04 | `steam_` 최초 및 재촬영 2회 | 최초+재촬영 최대 2회 후 ANSWER_QUESTION(`waiting_input`) 또는 MEASURE → 답변 근거에 따라 NORMAL·ADJUST·UNKNOWN |
| TC-E2E-05 | 가라아게 사진 → 사용자 확인 없이 완료 → 확인 후 완료 〔D-001·D-002〕 | 사진 NORMAL로는 충족 안 됨 → `SAFETY_CONFIRMATION_REQUIRED` → 확인 + 최소 시간 충족 후에만 완료(값 〔임시·G3〕, 현재 0초라 검사가 걸리지 않음) |
| TC-E2E-06 | 가전 설정 승인(mock), 범위 밖 값 승인 | `mock_sent` + `manual_instruction` / 422 `SETTING_OUT_OF_RANGE` |
| TC-E2E-07 | 마지막 task → API-06 → API-27 → API-07 | 요약에 보정 내역, 이력 목록 맨 위에 방금 세션 |
| TC-E2E-08 | 1차-B: 〔D-011〕 로그인(시연 사용자) → 미동의면 동의 → 저장된 가전 불러오기(이전: 동의 → 가전 조회·등록) → 메뉴명 → 취향 → 위 흐름 → 이력 | S01부터 S12까지 끊김 없음 |

### C. 동시성·재시도·안전 (담당 김민·안지성, 12/5까지)

| ID | 상황 | 기대 결과 |
| --- | --- | --- |
| TC-CC-01 | 같은 키·같은 내용 재전송 | 최초 응답 그대로, 버전은 한 번만 증가 |
| TC-CC-02 | 같은 키·다른 내용 | 409 `KEY_CONFLICT`, 상태 변화 없음 |
| TC-CC-03 | Celery가 같은 job 결과를 두 번 전달 | 보정·이벤트·버전 증가 1회 |
| TC-CC-04 | 사진 처리 중 다른 task 완료 | 보정이 현재 상태 기준으로 적용됨 |
| TC-CC-05 | 처리 중 같은 task에 새 사진 | 이전 job `STALE_JOB`, 새 job만 반영 |
| TC-CC-06 | task 완료 후 도착한 ADJUST | `STALE_JOB`, 계획 불변 |
| TC-CC-07 | 세션 취소 후 도착한 결과 | 적용 없음, 세션 `cancelled` 유지 |
| TC-CC-08 | 오래된 job에서 `smoke_` 결과 | 일반 보정은 버리고 `hold: safety` 적용 |
| TC-CC-09 | 필요 연장 > 잔여 허용 연장 | UNKNOWN + `EXTENSION_LIMIT` + MEASURE, `changes: []` |
| TC-CC-10 | 사진 2개 처리 중 앱 재시작 | `active_jobs` 2개 복원, 각각 결과 표시 |
| TC-CC-11 | 안전 보류 중 EVT-01 / `release_checks` 일부만 확인 | 409 `SAFETY_HOLD` / 422 + `missing_checks` |
| TC-CC-12 | 같은 설정 승인 중복 | 전송 기록 1건 |
| TC-CC-13 | `user_demo_02`로 `user_demo_01` 세션·job 조회 | 404 |
| TC-CC-14 | `demo` 환경에서 `verified: false` 레시피 | 계획 작업 `PLAN_RULE_MISSING` |
| TC-CC-15 | `safety_check` 미충족 task에 `confirm_unmet: true` | 409 `PREREQUISITE_UNMET`, 완료 안 됨 |

### D. cooking_core 단위 테스트 (담당 안지성·김민, 함수 작성과 동시)

- 같은 입력은 항상 같은 출력(두 번 실행 비교)
- 연장은 누적 한도를 넘지 않고, 완료·시작된 task의 시작 시각은 바뀌지 않음
- `depends_on`과 가전 점유가 겹치는 일정이 나오지 않음
- 알림은 미시작·진행 중 task에 대해서만, 같은 `alert_id`는 하나
- 설정값은 `min`·`max`·`step` 밖이면 거부

### E. v1.1 추가 회귀 테스트

| ID | 상황 | 기대 결과 |
| --- | --- | --- |
| TC-CC-16 | 안전 보류 중 일반 사진 ADJUST 도착 | 보정 없음, hold 유지 |
| TC-CC-17 | 이전 safety_id로 새 위험 보류 해제 | 409, 새 보류 유지 |
| TC-CC-18 | 사진 처리 중 동일 task 가열 시작/설정 변경 | STALE_JOB, 일반 보정 없음 |
| TC-CC-19 | 실제 전송 결과 불명 | unknown, 자동 재전송 없음 |
| TC-CC-20 | 동일 버전 세션 조회 역순 도착 | 최신 job 목록 유지 |
| TC-CC-21 | 접수 후 큐 발행 실패 및 복구 | 같은 job으로 발행 재시도, 중복 반영 없음 |
| TC-CC-22 | 답변 재전송/Worker 재시작 | 동일 질문 한 번 반영, 체크포인트 복원 |
| TC-CC-23 | 안전 신고가 오래된 버전으로 도착 | 조리 중이면 안전 우선 처리 |
| TC-CC-24 | 안전 최소 시간 전에 `safety_confirmed: true`로 완료 〔D-001·D-002〕 | 409 `SAFETY_MINIMUM_UNMET`, 완료 차단 (최소 시간 값 〔임시·G3〕) |
| TC-API-05 | FastAPI 기본 검증 오류 | 공통 error envelope 반환 |
| TC-API-06 | Agent 출력에 잘못된 TaskDraft | 모델 검증 실패, DB 미반영 |

실제 Vision 검증은 별도 테스트셋으로 정상·재촬영·판단 불가·유사 상태·안전 사례를 평가한다. 표본 수와 분모, 기대 분기, 실제 분기, 실패 원인, 개선 전후를 기록한다. 규칙 미검증 상태의 실제 조리 금지. 계약 테스트와 모델 정확도 평가를 혼동하지 않는다.