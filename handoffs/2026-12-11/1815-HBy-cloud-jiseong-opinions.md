# D-003 재반영과 안지성 의견 반영 (임시값)

- 작성: HBy-cloud / Claude Code (Opus 5.5) / 2026-12-11 18:15
- 파트 문서: standard/parts/infra-cooking.md

## 한 일
- PR #2가 D-003 커밋(d6cd197)보다 먼저 squash 머지돼 main에 D-003이 빠졌다. main에서 `spec/infra-cooking-notion-canonical`을 만들어 cherry-pick(8eeb48a)했다(한부용 실행).
- PR #3(안지성 의견)에 맞춰 명세 임시값을 고쳤다. G16: 미리 검수한 시연 계획 + 명시적 안전 승인만 시작하고, 미검수 자동 생성은 미리보기만. G3: 기산은 가열 시작 시각, 값은 비워 둠. G5: `allow_external` 기본 False. G2: 원문에 없는 분량은 추정 금지.
- decisions.md D-001 담당표: Agent Planning은 안지성으로 확정하고, Recommendation 두 파일은 오탐이라 제외했다.

## 사용자가 정한 것 (의견·선택)
- 안지성 의견대로 임시값을 바꾸기로 했다(한부용). 각 G의 최종 결정은 아직 대기다.

## 바꾼 파일
- standard/specs/README.md, D1_요구사항_명세서.md, D3_API_Contract.md, D5_Agent_기능_명세.md, audit/decisions.md

## 따른 지침
- audit AGENTS.md

## 남은 일·막힌 것
- G3 값, G12, G16 최종은 한부용의 안전 결정
- 대표 시연 가라아게 레시피 확정(`maff-chicken-karaage-v1` vs `ext-b474ad2f3d840b82`)

## 다음에 할 일
1. 이 브랜치를 PR로 올리고 관리자 예외로 머지한다.
