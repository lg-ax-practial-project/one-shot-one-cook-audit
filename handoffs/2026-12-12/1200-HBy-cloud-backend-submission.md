# 백엔드 제출 기록 (김민, 단톡 대리 기록)

- 작성: HBy-cloud / Claude Code / 2026-12-12
- 파트 문서: standard/parts/backend.md

## 한 일

- 김민이 단톡으로 보낸 Backend 의견 11개(G1·G8·G10·G11·G13·G17·G2·G4·G5·G7·G12)와 실행 결과를 파트 문서 빈칸에 옮겼다. 원문 문장만 옮겼고, 원문에 이유가 없는 칸은 "(원문에 별도 이유 없음)"으로 적었다.
- 루트 README 제출 현황과 임시 명세 README "쟁점별 담당과 상태"의 김민 칸을 "의견 제출"로 고쳤다. 명세 본문(D1~D6)과 결정표는 고치지 않았다.

## 실행한 것과 결과

- `gh api .../collaborators`: 김민·김아현·김주원은 `read`, 안지성·한부용은 `admin`. 김민의 push 403은 쓰기 권한이 없어서 난 것이다. 김아현은 GitHub 웹 편집으로 자동 fork(`patch-1`)에서 PR #9를 올렸다.
- 김민 로컬 커밋 `a5d8f2f`는 audit 원격에 없다. 그래서 내용은 단톡 원문 기준이다.

## 사용자가 정한 것

- 없음(제출 내용만 기록함).

## 바꾼 파일

- standard/parts/backend.md, README.md, standard/specs/README.md, 이 handoff

## 따른 지침

- 작업 공간 AGENTS.md, audit 저장소 AGENTS.md 3절("git이 어려우면 단톡 → 한부용이 기록")

## 남은 일·막힌 것

- G12가 충돌한다. 김아현은 사진 연결, 김민은 Agent 조리 세션에서만 사진 버튼을 숨기는 안이다. 숨길 세션을 구분하는 기준도 정해야 한다. 한부용(Cooking 사진·안전) 의견이 아직 없고, 팀원 의견이 다르면 안지성이 조율한다.
- 김민이 한부용에게 확인을 요청한 것: G7 내부 Cooking 버전·`task_revision`의 초기값과 갱신 조건.
- 프론트·백엔드 의견을 명세 본문과 `audit/decisions.md`에 반영하는 일이 남았다.
- 팀원 쓰기 권한: 앞으로 fork PR로 받을지, 팀원에게 `write` 권한을 줄지 한부용이 정한다. `main`은 보호돼 있어서 `write`를 줘도 직접 push는 막힌다.

## 다음에 할 일

1. 한부용이 이 변경을 main에 커밋·push한다.
2. G12 조율 메시지를 김아현·김민에게 보낸다.
