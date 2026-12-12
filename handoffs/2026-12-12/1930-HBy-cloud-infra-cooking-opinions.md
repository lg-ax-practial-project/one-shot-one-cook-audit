# 한부용 파트 의견 제출 (infra-cooking)

- 작성: 2026-12-12 19:30, HBy-cloud (Claude Code)
- 상태: 의견 제출 완료, 일부 대기

## 사용자가 정한 것

- G9·G19·G6·G7·G14·G16·G3·G10·G12 의견을 에이전트 추천대로 고름. 내용은 `standard/parts/infra-cooking.md` 의견 칸에 있음
- G3 최소 시간 값은 정하지 않고 팀장 확정을 요청함

## 에이전트가 한 것

- 실행 확인 1: Cooking 엔진·안전 테스트 50개 통과(코드 main `c7ab52e`, 로컬 `.venv`)
- 실행 확인 2: 자동 생성 정책에 `min_elapsed_sec=60`을 넣으면 `GENERATED_POLICY_MISMATCH`로 거절됨(임시 테스트, 저장소에 남기지 않음)
- G7: 버전 세 층을 코드에서 확인(`sessions.py:44,127`, `agent_cooking.py:58`, `engine.py:82,321`, `schemas.py:124`)
- G14: `compose.ec2.yaml`에 없는 플래그 7개 확인(`config.py:8,12,19,21`)
- WIP 브랜치 없음 확인

## 따른 지침

- audit `AGENTS.md`(의견은 사용자 판단, 커밋은 사용자), 코드 저장소는 읽기와 테스트만

## 남은 일

- 실행 확인 3번: dev 서버 실제 플래그 값 확인(한부용, SSM 접속. 키·IP는 기록하지 않음)
- `AGENT_MODULE`에 넣을 실제 Agent 모듈 이름을 김민·안지성에게 확인
- G3 값: 팀장 확정 요청
- G16 구현은 안지성이 검수된 시연 계획(ID·버전·지문)을 넘긴 뒤
- D-001 측정 제거: 안지성과 같이 할지(권장) 정해야 함
- 이 의견들을 임시 명세·결정표에 반영(D-005, 반영 작업은 다음 단계)
