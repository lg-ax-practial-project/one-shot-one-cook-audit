# D-003 문구 바로잡기: Notion은 원래 공식 명세

- 작성: HBy-cloud / Claude Code (Opus 5.5) / 2026-12-11 18:30
- 파트 문서: standard/parts/infra-cooking.md

## 한 일
- README의 "판이 흩어져 있었다 → Notion으로 정했다"를 "공식 명세는 원래 Notion, 문제는 타입 기준(OpenAPI·schemas·계약서)이 엇갈리는 것"으로 고쳤다.
- D-003을 "원래 기준 확인"으로 바꾸고 경위를 추가했다. findings의 G6은 타입 기준만 결정 대기로 남겼다.
- AGENTS.md 2절에 "한부용 로컬 명세는 개인 정리본이라 Notion과 다를 수 있다"를 적었다.

## 사용자가 정한 것 (의견·선택)
- 공식 명세는 원래 Notion이었다. 로컬은 한부용이 개인적으로 정리한 것이라 다를 수밖에 없다(한부용).

## 바꾼 파일
- README.md, AGENTS.md, audit/decisions.md, audit/findings.md, standard/specs/README.md

## 따른 지침
- audit AGENTS.md

## 남은 일·막힌 것
- G6 타입 기준(OpenAPI·`app.schemas.contracts`·모노레포 계약서)은 G1과 함께 결정 대기

## 다음에 할 일
1. PR로 올리고 push가 끝난 뒤 관리자 예외로 머지한다.
