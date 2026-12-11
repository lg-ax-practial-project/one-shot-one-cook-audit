# 안내를 Notion 우선으로 정리 (검증 지금 1~5 반영)

- 작성: HBy-cloud / Claude Code (Opus 5.5) / 2026-12-11 19:00
- 파트 문서: standard/parts/infra-cooking.md

## 한 일
- 방향 검증(astra·opus 모두 사본 FAIL, 로컬 FAIL)의 "지금" 처방 1~5를 반영했다. 근거는 루트 `handoffs/2026-12-11/1823-*-audit-dir-r*.md`.
- README: 첫 안내를 "구현 기준은 팀 Notion 개발 명세서 + 결정표"로 바꿨다. `standard/specs`는 "변경 미리보기(기준 아님)"로 내렸고, 결정표가 Notion보다 위인 이유(반영 지연)를 적었다. Notion 링크는 학원 워크스페이스라 넣지 않았다.
- AGENTS.md·standard/README: 파트 문서를 "기준"이 아니라 "할 일·의견 기록용"으로 바꿨다.
- standard/specs 머리말 8개와 README: "변경 미리보기, 기준 아님"으로 바꿨다. 〔D-001·D-002〕는 결정표 근거로 구현할 수 있다고 적었다.
- findings G6과 작업명세 7장: 모노레포 정본 추천을 철회했다.
- frontend.md: 김아현 질문 8개 절차를 지우고 "기획 문서 정리는 Notion에서 사람이 한다. 범위만 한부용과 정한다"로 줄였다.
- 로컬 루트(Git 아님): `AGENTS.md:9`, `docs/README.md`, `docs/specs/README.md`에 "개인 정리본, 기준 아님, 정본은 Notion"을 적었다.

## 사용자가 정한 것 (의견·선택)
- 지금 1~5 진행. Notion 링크는 넣지 않는다(학원 워크스페이스). Notion은 12/10 이후 수정이 없어 사본 내용은 현재 Notion과 같다(한부용).

## 바꾼 파일
- README.md, AGENTS.md, audit/findings.md, audit/정합성_전수조사_작업명세.md, standard/README.md, standard/parts/frontend.md, standard/specs/README.md, standard/specs/D1~D6 머리말

## 따른 지침
- audit AGENTS.md, 루트 AGENTS.md

## 남은 일·막힌 것 (제출 전 처방 6~8)
- standard/specs 사본을 decisions.md "명세 반영 대상" 표 형식의 변경 목록(바꿀 문구·반영 담당·상태)으로 바꾸기, 임시값은 본문에서 빼기
- Notion 반영 담당 정하기(D-001·D-002부터)
- PR 템플릿 근거 칸을 "Notion 페이지·절 또는 D·G 번호"로 바꾸기

## 다음에 할 일
1. 이 변경을 PR로 올려 머지한 뒤, Notion 반영 담당을 정한다.
