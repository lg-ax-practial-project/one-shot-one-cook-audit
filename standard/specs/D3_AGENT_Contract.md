# AGENT - Contract

> ⚠️ **임시 개발 명세서 — 최종 아님** (v0.10, 2026-12-14 갱신) · 진행에 따라 계속 최신화한다. 개발은 이 문서를 따르고, 최종 확정 시 공식본인 Notion `개발 명세서`에 반영한다(D-004) · 원문: `sources/20_spec/AGENT_-_Contract.md` · 표시 규칙·임시값 목록은 [README](README.md)
> 이 판은 원문 양식을 유지하고 결정표(`audit/decisions.md`)와 쟁점 목록(`audit/findings.md`)만 반영했다. `〔D-…〕`는 확정, `〔임시·G…〕`는 audit 추천을 임시값으로 넣은 것이다(결정되면 값만 바꾼다).
> - 측정 요청은 "사용자 직접 확인 요청"으로 읽는다 〔D-001·D-002〕. 구현(#158, D-012): Planning은 익힘 단계에 `safety_requirements[{kind: DONENESS_CONFIRMATION, user_confirmation_required: true, measurement_required: false, reference_standard{minimum_c, hold_sec}}]`와 `confirmation_code: DONENESS_CONFIRMED`(확인 종류 `SAFETY_REQUIRED`)를 내고, Cooking은 사용자 확인 없이 완료하지 않는다. `reference_standard`는 Cooking 안전 규칙 하한보다 약하면 거절한다(`GENERATED_SAFETY_RULE_INVALID`). 예전 계획의 `CORE_TEMPERATURE`도 계속 받는다. 두 형식을 섞으면 거절한다. 미검수 자동 생성 계획의 시작 조건은 〔반영·안지성〕(G16).


# 원샷원쿡 Agent 내부 계약 v1.1 (팀 승인 전)

Backend ↔ LangGraph 전용. HTTP 계약은 API-CONTRACT.md, 구체적인 타입은 agent_contract.py 및 schemas.py 참고.

## 1. 책임 및 호출 규약

**LangGraph는 판단하고 제안하며, Backend가 검증하고 확정합니다.** Agent는 DB에 쓰지 않고, 읽기 전용 Tool로 규칙·레시피만 조회합니다. 일정 계산은 양쪽이 같이 쓰는 공용 모듈 `cooking_core`가 맡습니다(NFR-14).

| 역할 | 담당 | 책임 |
| --- | --- | --- |
| 관찰값 추출 | LangGraph (Vision 모델) | 사진 품질 판정, 관찰 키별 값·신뢰도 |
| 판단 | LangGraph 안의 **규칙 Tool** | 관찰값을 규칙에 대입해 judgement·next_action·delta 결정. LLM이 숫자를 정하지 않음 |
| 안내 문장 | LangGraph (LLM) | `message`·`reason` 생성. 안전 문구는 고정 템플릿 |
| 일정 계산·범위 검증 | `cooking_core` (순수 함수) | 타임라인, 연장 적용, 설정 범위, 알림 시각 |
| 확정·저장 | Backend | 8장 적용 절차, 트랜잭션, 이벤트 로그, 버전 증가 |
| 표시 | Flutter | 응답에 따른 화면·알림 갱신 |

**호출 방식**: Celery worker가 `agent.run_*(입력)`을 호출하고, 반환값을 `backend.apply_*(job_id, 출력)`에 넘깁니다. LangGraph thread_id는 `job_id`이고, 체크포인트를 저장해 추가 질문 대기(interrupt) 중 서버가 재시작돼도 재개합니다. 이미지는 바이트가 아니라 저장소 키(`image_ref`)로 전달합니다.

**규칙**

1. **판단은 규칙 Tool이 정합니다.** Vision 모델은 규칙에 정의된 관찰 키(예: `onion_color`)의 값만 내고, 규칙 Tool이 그 값으로 judgement와 `delta_s`를 고릅니다. `delta_s`는 규칙에 적힌 허용값 중 하나여야 합니다.
2. **근거가 없으면 UNKNOWN.** 관찰 신뢰도가 규칙의 기준보다 낮으면 NORMAL이나 ADJUST를 내지 않습니다(NFR-16).
3. **추가 질문은 LangGraph interrupt로 처리합니다.** `status: waiting_input`과 `question`을 반환하면 Backend가 job을 `waiting_input`으로 저장하고, EVT-02가 오면 `resume_photo_check`를 호출합니다.
4. **안전은 판단과 별개로 보고합니다.** 연기·불꽃이 보이면 judgement와 상관없이 `safety`를 채웁니다.
5. **같은 검증된 구조화 입력이면 같은 규칙·계산 출력**이 나오도록 규칙 Tool과 `cooking_core`는 무작위성이 없는 순수 함수로 둡니다. Celery 재시도로 출력이 두 번 와도 Backend는 `job_id` 기준으로 한 번만 적용합니다.
6. **1차 개발용 Mock**: `run_photo_check`는 이미지 파일명 접두어(`normal_`, `adjust_`, `steam_`, `ask_`, `smoke_`)로 고정 출력을 돌려주는 구현으로 먼저 연결합니다.

**cooking_core 함수** (안지성·김민 공동 소유, `packages/cooking_core`)

- `build_timeline(task_drafts, appliances) -> list[TaskSchedule]`
- `apply_extension(state, task_id, delta_s) -> list[Change] | ExtensionLimit`
- ~~`reschedule_from(state, now)`~~ 쓰지 않음(전체 일정 재계산 제외, v5:629) 〔반영·한부용〕(G9)
- `validate_setting(values, params) -> None | OutOfRange`
- `build_alerts(state) -> list[Alert]`

## 2. 입출력 및 완료 조건

| 호출 | 입력 | 출력 | 담당 |
| --- | --- | --- | --- |
| run_plan | AgentPlanInput (고정 규칙 버전 포함) | AgentPlanOutput (TaskDraft/SettingDraft) | Agent |
| run_photo_check | AgentPhotoInput (task_revision 포함) | AgentPhotoOutput | Agent |
| resume_photo_check | AgentResumeInput | AgentPhotoOutput | Agent |
| run_utterance | AgentUtteranceInput | AgentUtteranceOutput | Agent, 2차 |

Worker는 결과를 계약 모델로 검증하고 Backend의 apply 서비스에 전달한다. completed 사진은 judgement/next_action 필수, waiting_input은 question 필수, failed는 error_code 필수이며 나머지 필드 조합을 Backend가 검사한다. ADJUST는 규칙에 따른 양의 delta_s만 허용한다. stop 신호는 보정안보다 우선하며 일반 변경을 함께 적용하지 않는다. 안전 문구·release_checks는 Backend 고정 정책으로 최종 결정한다. 계획 결과의 ID는 초안용이며 Backend가 참조 무결성 검증 후 확정한다. task_drafts의 완료 조건은 초기 미충족으로 검증한다.

Agent의 내부 Graph State는 자유롭게 변경 가능하지만 계약 모델은 공동 승인 필요. 규칙·가전·레시피는 버전 고정된 읽기 전용 데이터로 전달 또는 조회한다. 체크포인트는 영속 저장소에 저장하고 동일 thread_id 동시 재개를 막는다. Mock 파일명 분기는 local/dev 테스트 전용이며 demo에서는 금지한다. 이미지 참조는 서버가 발급한 저장소 키만 허용한다.

공용 cooking_core는 Backend/Agent를 import하지 않고 타입과 순수 함수만 사용한다. 현재 시각은 인자로 주입하며, 시간 계산·가전 점유·연장 한도는 한 구현을 공유한다. 함수 시그니처의 TaskSchedule/ExtensionLimit 등은 구현 전에 공동 타입을 확정한다.