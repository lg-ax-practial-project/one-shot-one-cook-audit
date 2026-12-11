# 개발 명세서 D1~D6 공통 기준판 초안

- 작성: HBy-cloud / Claude Code (Opus 5.5) / 2026-12-11 17:24
- 파트 문서: standard/parts/infra-cooking.md

## 한 일
- `sources/20_spec/`의 최신판(D1 v4, D2, D3 API·AGENT·Validation v1.1, D4 v1.2, D5 v2.3, D6 v0.3)을 `standard/specs/`에 복사하고, 원문 양식은 그대로 둔 채 결정과 임시값만 반영했다.
- D-001·D-002를 반영했다. 온도계 측정과 EVT-13을 지우고, 대신 EVT-01 `safety_confirmed`와 안전 최소 시간을 넣었다(D1·D2·D3·D5·D6, TC-19 재작성).
- 결정 대기 쟁점(G2~G19)에는 audit 추천안을 `〔임시·G번호〕` 표시와 함께 넣었다. 목록은 `standard/specs/README.md`에 있다.
- G3의 안전 최소 시간 값과 기산 작업은 안전값이라 임의로 정하지 않고 비워 두었다.

## 실행한 것과 결과
| 명령 | 결과(통과/실패·요약) |
|---|---|
| 치환 스크립트(각 치환이 정확히 1회 일치하는지 검사) | 통과, 실패 0 |
| 남은 `EVT-13`·`temperature_measure`·`재계산` 검색 | D5의 "재계산 제외" 문장만 남음(의도한 것) |
| 계정 번호·키 패턴 검색 | 없음 |

## 사용자가 정한 것 (의견·선택)
- 범위는 D1~D6 전체로, 위치는 audit `standard/`로 정했다(한부용).

## 바꾼 파일
- standard/specs/README.md, D1_요구사항_명세서.md, D2_화면_설계서.md, D3_API_Contract.md, D3_AGENT_Contract.md, D3_Validation.md, D4_DB_모델링_설계서.md, D5_Agent_기능_명세.md, D6_테스트_검증_명세서.md
- standard/README.md(specs 링크 추가)
- AGENTS.md 1절: 질문마다 왜 묻는지·답이 어디에 쓰이는지를 한 줄로 먼저 밝히는 규칙 추가(한부용 요청)
- standard/parts/frontend.md: 김아현 질문 8개에 "왜" 한 줄씩 추가
- README.md: 왜 만들었나·명세 현황·기준 순서 중심으로 재작성, 폴더 표 축소(한부용 요청)

## 따른 지침
- audit AGENTS.md(커밋·push는 사용자), 개발 문서 목록 4절 1번(미정은 임시값으로 채움)

## 남은 일·막힌 것
- 임시값이 결정되면 표시를 `〔D-번호〕`로 바꿔야 한다. G3·G12·G16은 안전 관련이라 한부용이 개별로 정한다.
- G10·G11 API 목록은 D3 본문 표에 아직 넣지 않았다. 머리말에 알려진 차이로만 적었다.
- 파트 문서(`standard/parts/*.md`)의 "이 파트의 명세"가 이 판을 가리키게 하는 작업은 하지 않았다.

## 다음에 할 일
1. 한부용이 `standard/specs/README.md` 임시값 목록을 검토하고, 확정한 항목을 decisions.md에 D-003부터 기록한다.
