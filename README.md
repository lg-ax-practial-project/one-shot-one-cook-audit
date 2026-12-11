# one-shot-one-cook-audit

> 팀원은 웹 AI에 이 저장소 링크를 보내세요. 아래는 링크를 받은 에이전트가 따라야 할 시작 절차입니다.

## 웹 AI 에이전트 시작 절차

1. 사용자가 이 저장소 링크만 보냈다면 담당 파트 검토 요청으로 처리하라. 먼저 [AGENTS.md 원문](https://raw.githubusercontent.com/lg-ax-practial-project/one-shot-one-cook-audit/main/AGENTS.md)을 열고 읽어라. raw 링크가 열리지 않으면 [GitHub 파일 보기](AGENTS.md)로 시도하라.
2. `AGENTS.md` 1절에 따라 사용자의 GitHub 계정을 확인하고 계정표에 연결된 담당 파트 문서를 직접 열어라. 계정을 확인할 수 없으면 사용자에게 GitHub 아이디를 물어라. 필요한 문서의 본문을 열 수 없으면 해당 파일을 첨부하거나 본문을 붙여 달라고 요청하고 검토를 멈춰라.
3. 검토를 시작할 때 확인한 담당 파트 경로와 절 제목을 밝히고 `AGENTS.md`의 절차를 따라라. 검토 결과마다 근거 문서와 절 제목을 붙이고, 결정이 필요한 내용은 결정표와 쟁점 목록을 확인해 상태를 표시하라. 웹 채팅에서는 수정안과 handoff를 붙여 넣을 수 있는 코드 블록으로 제공하라.

원샷원쿡 개발 정합성 전수조사 작업 공간입니다. 팀 개발 명세(Notion D1~D6)와 모노레포 코드가 서로 어긋나 개발이 멈춘 상황에서, **팀이 다시 함께 개발할 수 있는 공통 개발 기준**을 만드는 것이 목적입니다.

- 기준 코드: [`one-shot-one-cook`](https://github.com/lg-ax-practial-project/one-shot-one-cook) `main` `00583c3`(#144). `code/` 서브모듈로 고정합니다.
- 이 저장소에서는 코드를 고치지 않습니다. 코드는 결정된 기준에 따라 각 영역 담당자가 `one-shot-one-cook`에서 고칩니다.
- 결정권자: 한부용

## 구조

| 경로 | 내용 |
|---|---|
| [`audit/정합성_전수조사_작업명세.md`](audit/정합성_전수조사_작업명세.md) | 조사 방법, 판정 기준, 차단 건, 일정 |
| [`audit/decisions.md`](audit/decisions.md) | 결정표(결정된 것만 기준이 됩니다) |
| [`audit/findings.md`](audit/findings.md) | 통합 목록: 쟁점 G1~G19와 결정 순서 |
| [`audit/assignments.md`](audit/assignments.md) | 쟁점별 담당자와 답할 것 |
| `audit/reports/` | 트랙 보고서 6개와 교차 검증 2개 |
| [`audit/prep-notes.md`](audit/prep-notes.md) | 사전 작업 결과와 먼저 보이는 차이 |
| `audit/id-index.csv`, [`audit/id-index-summary.md`](audit/id-index-summary.md) | 명세↔코드 키 색인(API 경로, 코드 문자열, DB 테이블) |
| `audit/prs/`, `audit/prs.tsv` | PR 141건 본문·파일 목록 |
| [`sources/`](sources/README.md) | 기획서·명세(D1~D6)·팀 전달 자료 정리본과 판 표 |
| [`AGENTS.md`](AGENTS.md) | 팀원 AI 에이전트 지침: 계정별 파트 문서 안내 |
| [`standard/`](standard/README.md) | 공통 개발 기준과 파트별 명세(`parts/`) |
| [`handoffs/`](handoffs/README.md) | 팀원 에이전트 작업 기록(형식 고정) |
| Issues | 결정 요청·전달 사항(템플릿 2종, 사용자 승인 후 게시) |
| `code/` | 기준 코드(서브모듈, 00583c3) |
| `private/` | 로컬 전용(Git 제외) |

## 현재 결정

- D-001 중심온도 측정 제거
- D-002 대신 기존 사용자 안전 확인(`SAFETY_CONFIRMATION`) + 안전 최소 시간 유지

자세한 내용과 담당자별 작업은 [결정표](audit/decisions.md)를 보세요.

## 작업 방식

1. `git pull`로 기준을 갱신하고 `AGENTS.md`와 자기 파트 문서에서 확정된 결정과 코드 작업 목록을 확인한다.
2. 명세를 바꿀 때는 `main`에 직접 push하지 않고 브랜치(`spec/<파트>-<주제>`)를 만들어 PR을 연다.
3. 한부용이 검토·승인 후 merge한다. 결정 사항은 `audit/decisions.md`에 기록된다.
4. 결정이 승인되고 파트 문서의 코드 작업 목록이 채워지면 handoff를 남기고 `one-shot-one-cook`에서 새 개발 세션을 연다.
