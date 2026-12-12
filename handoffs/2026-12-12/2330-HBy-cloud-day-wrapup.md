# 12/12 한부용 세션 마무리

- 작성: 2026-12-12 23:30, HBy-cloud (Claude Code)
- 상태: 하루 마무리. 명세 쪽 내 할 일은 끝, Cooking·인프라는 다른 팀원 답 대기
- 앞선 기록: `1810-HBy-cloud-notion-1212-check.md`, `1930-HBy-cloud-infra-cooking-opinions.md`, `2200-HBy-cloud-cooking-doneness.md`

## 사용자가 정한 것

- 확인은 역할별로 각자 한다(AGENTS.md 3절, **한부용 제안·팀장 확인 대기**)
- 내 파트 의견 9개 제출(G3·G6·G7·G9·G10·G12·G14·G16·G19), G3 값은 팀장 확정 요청
- 김민 G8 변경(PostgreSQL 단일화) 반영
- #149(온도계 측정)는 D-001과 다르므로 지성에게 확인 요청, 1번(D-001 유지) 권고
- 명세 동결 시각 제안(12/13 오후)과 Notion 반영 담당은 팀장에게 요청
- 병합 순서 제안을 단톡에 보냄

## 에이전트가 한 것 (오늘 저장소에 남은 결과)

| 커밋 | 내용 |
|---|---|
| `1b492a8`·`c1a71b9` | AGENTS.md 역할별 확인 규칙(제안·확인 대기) |
| `bc9a6fe` | infra-cooking 의견·실행 확인 1·2 |
| `4c9a1d6` | 명세 v0.6, D-009 |
| `3f770df` | dev 서버 플래그 확인(G14, 실행 확인 3) |
| `dca649e` | 명세 v0.7, D-010(G8 PostgreSQL 단일화) |
| `7eb1171`·`0b359d3` | Cooking PR #155 진행, 재촬영 한도 "변경 불필요" 정정 |

- 코드 저장소: PR #155 초안(`dev/buyong-cooking-doneness`, base 안지성 `claude/project-thread-7g93z5`), Cooking이 `DONENESS_CONFIRMED` 수용. 로컬 전체 테스트 1044 통과·1 실패(Backend 기대값, 김민 브랜치에서 해결됨)
- 리뷰(codex gpt-6.3-astra) 2회: #155(2건 수정), 병합 순서·김민 브랜치(아래 남은 일)
- 정정: 재촬영 한도 3은 시도 횟수(1+재촬영 2)라 이미 일치. 작업 목록의 "3→2"는 내 착오였음

## 확인한 사실

- Notion 12/12 내보내기의 개발 명세는 12/10 판과 같음(audit 변경 미반영)
- dev 서버: `AGENT_MODULE=app.services.fixture_agent`, `TEXT_RECOGNITION_ENABLED`·`VIDEO_LINK_RECOGNITION_ENABLED`·`AGENT_MENU_PLANNING` 없음(꺼짐). `AGENT_MENU_PLANNING`은 `TAVILY_API_KEY` 필요(인프라 H23)
- 저장소는 squash 자동 병합(`auto-merge.yml:44`): 쌓인 브랜치는 앞 단계 병합 뒤 자기 커밋만 `git rebase --onto`로 옮겨야 함
- 김민 `dev/min-backend-integration`(`d09c731`, #155 위): 익힘 확인·카드 필드·G5·OpenAPI 정상. `openapi.json`은 생성본과 같고 HTTP 상태 문구만 라이브러리 버전 차이

## 남은 일

- **병합 순서(제안, 팀장 확정 대기)**: #153 → 안지성 Planning(main 위로, 충돌 4개 Planning 파일) → #155(커밋 `31d3be9`만 rebase --onto) → 김민 integration(자기 커밋만) → #154(dev DB 전환 일정 따로)
- 김민·안지성: 사진 인식 후보 `recipe_version` 버그(`jobs.py:90`, `menu_plan.py` `db_candidates`에 version 없음) + 여러 후보 테스트
- 안지성: G3 최소 시간 값, 검수된 시연 계획(G16), #149 방향, G2 필드는 브랜치에 계약 v1 있음(명세 반영 필요), 해산물 85℃를 Cooking이 75℃로 검사(기존 동작) 인지
- 김민·안지성: `AGENT_MODULE` 실제 모듈 이름, 플래그 켤 때 필요한 키 → 한부용이 `compose.ec2.yaml` 수정
- 김민·한부용: G8 dev 전환 일정(리허설 피해서, 0003·0004 마이그레이션 권한)
- 한부용: 안지성 계약 v1(`docs/contracts/planning-step-card-contract.md`)·변경 요청서가 main에 들어오면 명세 G2·D-001 반영 갱신, OpenAPI CI 차이 검사 시 라이브러리 버전 고정
- 팀장: 명세 동결 시각·Notion 반영 담당, 역할별 확인 규칙 확인, 병행 조리·링크 입력 흐름·손동작과 v5 관계
- **김주원 요청(목업용, 12/12 밤)**: 로그인 화면, 스플래시, S02 보류 요청. 처음 판단(로그인은 D3 `D3_API_Contract.md:336` "로그인 API 만들지 않음"이라 범위 밖)은 **아래 팀장 답으로 바뀜**(그 행은 12/3 운영값 제안이었음). 스플래시는 기준 문서와 충돌 없음, 김아현 판단. 별도 목업용 설계서는 만들지 않고 단일 D2에 반영하기로 답함
- **안지성 답(22:11~22:14, 단톡)**과 정리(astra 6.3 검증 반영):
  - S02 등록·수정 기능 유지("주방 등록"을 가전 등록으로 이해, 보류는 전달 오해). 시연 사용자 선택 후 동의·등록 상태에 따라 S01/S02/S03 분기(D2 앱 진입 행), **등록 완료 사용자만 S02 생략 가능**, 사용자 선택이 S01 동의·OS 권한을 대신하지 않음. 등록 완료 사용자로 시작하는 시연만으로 E2E-01(동의·등록부터) 검증을 대신하지 않음
  - Mock 전송 유지 의사 확인(안지성 원래 제안과 같음). **12/14 승인→Mock 연동 포함 여부는 재확인 중**. 포함되면 FR-APP-02, D2 S08, D3 가전 계약, D6 TC-11·E2E-01, Backend 승인 이벤트 422(backend.md), 내 Cooking 가전 처리가 함께 바뀜. G10의 "명세에만 있는 API 10개" 포함 여부는 별도
  - **Issue #10은 G10·G12를 함께 다룸** → G12 처리 상태도 확인한 뒤 닫을지 판단(G10 답만으로 닫지 않음)
  - 로그인(가상 사용자 선택): 기획·명세에 없어 별도 조율, 김민 담당, 김아현과 인터페이스 협의 대기. 인증 방식(기존 사용자별 고정 토큰 유지 여부, 서버 세션 발급은 새 계약), 사용자별 동의·가전 시드, 적용 DB(전환 전 SQLite `records`, D-010), 토큰 공급 방식은 김민·한부용 확인 필요. `user_demo_02`는 소유권 격리 테스트(D6 TC-18)용이라 시연 선택지로 바로 쓰지 않음. D4에 동의·가전 구조는 이미 있어 스키마 변경 필요 여부는 미정
  - 명세 변경은 담당 제출 후 반영
- **김아현 G18 변경 제안(22:26, 단톡)**: APK·PWA 둘 다 하겠다, APK 관련 PR 올려도 되는지 확인 요청 → 소스는 올려도 된다고 답함(리뷰 astra 6.3·opus·neon 3명 반영). 함께 전달한 것: 호출어·손동작은 웹 전용(`navigation.js:1643` `if (!nativeHost)`)이라 PWA 주 시연·APK 보조 권장, PR CI는 웹만 빌드하고 자동 squash 병합되므로 Draft PR·로컬 `flutter build apk --release --dart-define=API_BASE_URL=...` 먼저, `.apk`·서명 키·`local.properties` 금지, CI APK는 실행마다 서명이 다를 수 있음(추정), 실기기는 안지성 폰, 코드 동결 12/13 21:00. **명세 반영은 김아현이 frontend.md G18에 "APK+PWA, 주 시연, APK에서 빠지는 기능"을 적은 뒤**(D-008 G18·D1 FR-IN-01·FR-COOK-03·폼보드 표현 함께 변경)
  - 인프라(한부용): APK 빌드(최대 30분)가 `web-deploy.yml`의 워크플로 단위 동시 실행 제한 안에 있어 다음 웹 배포를 늦출 수 있음 → 필요하면 APK 작업 분리 검토(12/16 파이프라인 동결 전 판단). `*.apk`·`*.aab` 확장자 제외 규칙은 `build/` 밖에 없음
- 김아현: Flutter 온도 입력 UI 제거, "꼭 사용할 재료 선택" D2 반영 여부

## 따른 지침

- audit `AGENTS.md`(커밋·push는 사용자, 의견은 사용자 판단, G3 값·G12 미구현), 워크스페이스 `AGENTS.md`(비밀값 미기록: 서버 ID·키 값은 문서에 적지 않음)
