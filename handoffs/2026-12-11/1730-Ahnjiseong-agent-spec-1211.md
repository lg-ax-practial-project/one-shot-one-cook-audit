# Agent 파트 12/11 명세 제출 — 실행 결과와 안지성 의견

- 작성: Ahnjiseong / Claude Code (Claude Opus) / 2026-12-11 17:30
- 파트 문서: standard/parts/agent.md
- 작업한 저장소·브랜치·커밋: one-shot-one-cook 읽기만(audit 기준 00583c3, 조사 당시 main c7ab52e, Planning WIP `claude/planning-p1-task7-eval` 77cf1ec). audit 저장소 main e1026e6 위에서 파일 수정(커밋은 사용자가 함)

## 한 일
- `standard/parts/agent.md` 1~4절과 LangGraph 대조 절에 안지성 의견을 반영했다(12/11 17:14 안지성 답변 Q01~Q10 기준).
- 2절 실행 확인 표를 STEP 1~4 조사(12/11)의 직접 실행 결과로 채웠다. 출처는 보고서 `agent-audit-report-2026-12-11.md` 부록 A이고, 수치는 안지성이 옮겨 준 값이다. 제출 준비 세션의 에이전트는 보고서 원문 파일에 접근하지 못해(첨부가 전달되지 않음) 원문과 대조하지 않았다.
- "이 파트의 명세", "코드 작업 목록", "다른 파트와의 경계"는 결정 후 작성 영역이라 비워 두었다.

## 실행한 것과 결과
| 명령 | 결과(통과/실패·요약) |
|---|---|
| (이번 세션) 테스트·계획 생성·API 호출 | **실행 안 함.** 테스트 재실행, 실제 LLM·Vision·외부 검색 호출 없음 |
| (이번 세션) `git fetch`, `git status`, `gh issue list`, `gh pr list` | audit 원격 새 커밋 없음, Issue 0건, `spec/agent-1211` 원격 없음 |
| (STEP 1~4, 인용) `pytest agent/tests` 00583c3 / c7ab52e / 77cf1ec | 877 / 883 / 927 passed, 각 1 skipped, 3 xfailed, 실패 0 |
| (STEP 1~4, 인용) Backend 테스트 main·WIP | 각 82 passed |
| (STEP 1~4, 인용) 집중 테스트 main·WIP | 58 / 62 passed |
| (STEP 1~4, 인용) 같은 기록 응답 37건 재생 | 시작 가능 16/37 → 32/37, BLOCKED 3 → 0 (코드 동작 비교, 새 모델 응답 아님) |
| (STEP 1~4, 인용) 가라아게 기록 응답 재생 main / WIP | 5건 / 7건, WIP 온도계 미보유 케이스 LIMITED. 생성 정책 `min_elapsed_sec`=0(`autogen.py:415`/WIP `:537`) |
| (STEP 1~4, 인용) 검수 데이터 조회 횟수 | `auto_generate=False` 1회 / `True` 0회(`nodes.py:43`, main·WIP 같음) |
| (STEP 1~4, 인용) 테스트용 provider 기반 메뉴 인식 검증 | Agent는 `decision`·`decision_reason` 반환, HTTP TEXT에는 없음, `allow_external` 기본 True. 실제 LLM·외부 검색 호출 없음 |

미검증: 실제 LLM·외부 검색 품질, 대표 시연 레시피 실호출, dev 배포 환경, 실기기.

## 사용자가 정한 것 (의견·선택)
- Q01 Planning 스택: 성과 보존, #149·#152의 중심온도·온도계 정책을 D-001에 맞게 고친 뒤 병합(B). `wip/jiseong-*` 중복 생성 안 함, 이름 규칙 차이는 팀 확인 요청(W1).
- Q02 실행 결과: STEP 1~4 직접 실행 결과를 2절에 기재(A).
- Q03 G2: ① Planning이 제목·상세·단계별 재료·분량 생산, `ingredient_amounts` 활용, `label` 재사용 금지, 원문에 없는 분량 추정 금지.
- Q04 G16: ①(이번 제출 한정) 사전 검수 시연 계획 + 명시적 안전 승인, 미검수 자동 생성은 미리보기, 대표 레시피 팀 확정(R3), 검수 데이터 우선 제안(Y). 작업 단위 실행은 제출 후.
- Q05 G5: 안1 + 조건. 같은 메뉴 판정 적용, DB 우선·허용 시 자동 외부 검색 의도 유지, `allow_external` 기본 False 제안, 미리보기 경로는 임시 구현으로 기록.
- Q06 G3: 생성기 변경 가능. 가열 작업·가열 시작 시각 기산 제안, Cooking validator 동시 변경, 값은 팀 안전 결정.
- Q07 D-001: Planning(WIP 온도계 분기 포함)은 안지성, Recommendation 두 파일은 키워드 오탐으로 제외 요청, Cooking은 한부용.
- Q08 D-002: `SAFETY_CONFIRMATION` 사용, 필수 중심온도 입력 제거, 온도계 유무로 계획 전체 차단 안 함, 사진·외관·시간으로 안전 확정 안 함.
- Q09 LangGraph: AS-IS·WIP·TO-BE 구분, 미연동 기능은 TO-BE로 유지, `sources/` 원본은 이번 PR에서 수정 안 함.
- Q10 G10·G12: 가전 연동·조리 중 사진 확인 기능 유지 방향, 최소 연동 협의. 가전 미승인은 수동 조리 안내 우선, 조리 방법 변경 시 재계획.

## 바꾼 파일
- standard/parts/agent.md
- handoffs/2026-12-11/1730-Ahnjiseong-agent-spec-1211.md (이 파일)

## 따른 지침
- audit AGENTS.md(커밋·push·PR·Issue는 사용자, 결정 대기 쟁점 코드 미반영, `private/` 접근 안 함), handoffs/README.md 형식, 사용자 12/11 17:14 지시. 코드 저장소 지침과 충돌 없음(읽기만).

## 남은 일·막힌 것
- 한부용 개별 안전 승인: G16, G3(값·적용 작업·기산), G12.
- 한부용 결정·기록: G2, G5, D-001 담당표 정정(Recommendation 제외), WIP 이름 규칙 인정 여부, G10.
- 담당자 협의: 김민(G2 필드·G5 TEXT 투영·외부 검색 비동기·사진 Celery Job), 김아현(G2 표시·G16 표시 문구), 한부용(Cooking validator 동시 변경, 가전 미승인 동작, dev 플래그), j-wonee(#146~#152 리뷰).
- 대표 시연 가라아게 레시피 확정(`maff-chicken-karaage-v1` vs `ext-b474ad2f3d840b82`).
- 로컬 미보존 작업(추적 안 된 문서 2, worktree 변경 5파일, 로컬 브랜치 2, stash 1)은 기록만 하고 보존 여부 미정. 이번 제출에 포함하지 않았다.
- 직전 handoff 초안 `handoffs/2026-12-11/1600-Ahnjiseong-agent-step5-spec.md`는 커밋되지 않은 상태로 남아 있다(제출 포함 여부 사용자 확인).

## 다음에 할 일 (승인 대기 상태의 계획, 확정된 코드 작업 목록 아님)
1. PR 승인·decisions.md 기록 후 agent.md "코드 작업 목록"을 채운다.
2. 코드 저장소 새 개발 세션: Planning 스택 #149·#152를 D-001·D-002에 맞게 수정 후 리뷰·순서 병합.
3. G2 `title`·단계별 재료·분량 생산(필드 합의 후), G3 승인값 생성(Cooking 동시 변경), G16 시연 허용 조건, G5 `allow_external` 기본값 변경.
4. LangGraph 설명서 v1.2(AS-IS·WIP·TO-BE)를 안지성 산출물로 따로 제출.
