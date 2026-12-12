# AGENTS.md — 원샷원쿡 개발 정합성 작업 저장소

이 저장소는 원샷원쿡 팀원이 **각자 자기 파트 내용을 올리고, 그에 맞춰 임시 개발 명세서**(`standard/specs/`, 최종 아님)를 정리하는 곳이다(D-005). 진행 중 개발은 임시 개발 명세서를 따르고(D-004), 최종 확정 시 공식본인 Notion 개발 명세서에 반영한다(D-003). 코드는 [`one-shot-one-cook`](https://github.com/lg-ax-practial-project/one-shot-one-cook)에 있고, 여기서는 고치지 않는다. 이 파일은 팀원이 쓰는 AI 에이전트가 먼저 읽는 지침이다.

- **Codex(GPT)**: 저장소 루트의 이 `AGENTS.md`를 자동으로 읽는다.
- **Claude Code**: `CLAUDE.md`가 이 파일을 불러온다(`@AGENTS.md`).
- **Gemini 계열**: `GEMINI.md`, **GitHub Copilot**: `.github/copilot-instructions.md`가 이 파일을 가리킨다.
- **웹 채팅(ChatGPT·Claude·Gemini)**: 저장소 링크를 받으면 `README.md`의 시작 절차에 따라 이 파일의 원문과 사용자 계정에 해당하는 파트 문서를 직접 열어 읽는다. 원문에 접근할 수 없으면 사용자에게 해당 파일이나 본문을 요청한다. 고칠 내용과 handoff는 **복사해 붙여 넣을 수 있는 코드 블록**으로 주고, 사용자가 GitHub 웹에서 반영하게 안내한다.

## 1. 먼저 할 일: 내 사용자의 파트 찾기

1. 사용자의 GitHub 계정을 확인한다. `gh api user --jq .login`이 되면 그 값을 쓰고, 네트워크가 막힌 환경(예: Codex 샌드박스)이거나 `gh`가 없으면 **사용자에게 직접 묻는다**. 이메일·`git config`의 이름으로 추측하지 않는다.
2. 아래 표에서 파트 문서를 찾아 **내 할 일과 의견을 기록하는 곳**으로 쓴다. 구현 기준은 결정표와 임시 개발 명세서다(2절). 다른 파트 문서는 영역 간 경계를 확인할 때만 읽는다.

| GitHub 계정 | 이름 | 파트 문서 |
|---|---|---|
| `HBy-cloud` | 한부용 | [standard/parts/infra-cooking.md](standard/parts/infra-cooking.md) (저장소 관리·명세 반영, 인프라·Cooking 담당) |
| `Ahnjiseong` | 안지성 | [standard/parts/agent.md](standard/parts/agent.md) |
| `alsdldhkdwk3-commits` | 김민 | [standard/parts/backend.md](standard/parts/backend.md) |
| `ahyun0530` | 김아현 | [standard/parts/frontend.md](standard/parts/frontend.md) |
| `j-wonee` | 김주원 | [standard/parts/data-servings.md](standard/parts/data-servings.md) (인분·폼보드) |

표에 없는 계정이면 작업하지 말고 사용자에게 한부용에게 확인하라고 안내한다.

파트 문서의 "12/11 내가 할 일" 절(WIP 브랜치 → 코드 실행 확인 → 결정 의견 → 제출)을 사용자와 순서대로 진행한다. 실행 결과는 표에 적고, 의견 칸(`> **내 의견**`)은 **사용자의 판단을 받아 적는다**. 에이전트가 의견을 대신 정하지 않는다.

사용자에게 질문할 때는 질문마다 **왜 묻는지와 답이 어디에 쓰이는지**를 한 줄로 먼저 밝힌다(예: "김아현 파트 문서의 G15 의견 칸에 적어 임시 개발 명세서에 반영하려고 묻습니다").

## 1-1. 코드와 맞출 때

- 이 저장소의 `code/`는 기준 커밋(00583c3)을 가리키는 서브모듈이다. 사용자의 실제 작업 코드는 사용자가 따로 clone한 `one-shot-one-cook` 저장소다. 두 저장소의 경로를 사용자에게 확인하고, 코드는 그쪽에서 읽고 고친다.
- 구현 기준은 임시 개발 명세서다(2절). `〔반영·이름〕` 값과 `〔임시·G〕` 값은 구현할 수 있다(임시값은 바뀔 수 있으니 바꾸기 쉽게). **G3 최소 시간 값과 G12는 담당자가 올리기 전에 코드에 반영하지 않는다.** G16은 명세 README 표시 규칙(D-006 반영 내용)대로 한다. 명세에 값이 없거나 "합의 대기"로 적힌 부분은 임의로 정하지 말고 무엇이 비어 있는지 사용자에게 알린다.
- 커밋·push·PR은 사용자가 직접 한다(1-4절).

## 1-2. 다른 저장소로 옮겨 갔을 때 지침 우선순위

코드를 보러 `one-shot-one-cook` 저장소(또는 다른 경로)로 옮겨 가면 그곳에도 지침(`AGENTS.md`, `CLAUDE.md`, `.cursorrules` 등)이나 사용자 개인 지침이 있을 수 있다.

1. **그 저장소의 지침을 읽고 따른다.** 코드 스타일, 테스트 방법, 브랜치·커밋 규칙은 그쪽이 정한다.
2. **이 파일의 다음 규칙은 어디서나 계속 지킨다**: 임시값 규칙 지키기(2절: G3 최소 시간 값·G12는 담당 제출 전 반영 금지, 명세에 없는 값을 임의로 정하지 않기), 안전 기준을 결정표 없이 바꾸지 않기·비밀값 금지(4절), handoff 작성(1-3절).
3. 두 지침이 충돌하면 **멈추고 사용자에게 묻는다.** 무엇을 따랐는지 handoff "따른 지침"에 적는다.
4. 작업 경로가 바뀌어도 결과 기록(파트 문서 표·의견, handoff)은 **이 audit 저장소에** 남긴다.

## 1-3. handoff 작성

작업 단위가 끝날 때, 중단할 때, 한도·오류로 멈출 때 [`handoffs/README.md`](handoffs/README.md) 형식으로 `handoffs/YYYY-MM-DD/HHMM-<GitHub 계정>-<주제>.md`를 쓴다. 다음 사람이 이 파일만 읽고 이어갈 수 있게 쓴다. 사용자가 정한 것과 에이전트가 한 것을 구분한다. 파트 문서와 같은 커밋으로 올린다.

## 1-4. 커밋·push는 사용자가 한다 (에이전트는 명령만 안내)

에이전트는 `git commit`·`git push`·`gh pr create`를 직접 실행하지 않는다. 파일을 바꾼 뒤에는 사용자가 실행할 명령을 안내하고, 사용자가 "했어"라고 하면 `git status`·`git log`로 결과를 확인한다.

**팀원은 명령을 그대로 복사해 붙여 넣는다.** 그래서 안내는 다음 규칙을 지킨다.

- 코드 블록 안에는 **실행할 명령만** 둔다. 설명 문장, `>` 인용 기호, 번호를 코드 블록 안에 넣지 않는다. 필요한 설명은 PowerShell 주석(`#`)으로만 쓴다.
- `<경로>` 같은 자리표시자를 남기지 않는다. 실제 경로·브랜치·파일 이름을 채워 넣는다.
- **항상 `git pull`이 먼저다.** 세션을 시작할 때 사용자에게 `git pull`을 먼저 안내하고(다른 팀원 변경·결정 반영), 커밋 안내의 확인 블록도 `git pull`로 시작한다. pull에서 충돌이 나면 커밋하지 말고 멈춘다.
- 블록은 두 개로 나눈다. **확인 블록**(상태만 보는 명령)과 **실행 블록**(add·commit·push). 설명은 두 블록 **사이가 아니라 앞뒤에** 둔다. 실행 블록 첫 줄에 확인을 다시 넣어 블록 하나만 붙여 넣어도 안전하게 한다.
- `git add .`·`git add -A`를 쓰지 않는다. 바뀐 파일을 이름으로 적는다.

안내 예시 (아래 그대로의 모양으로 사용자에게 보여 준다):

---

바뀐 파일은 `standard/parts/frontend.md`와 `handoffs/2026-12-11/1030-ahyun0530-apk-share-check.md`예요. 아래 두 블록을 차례로 붙여 넣어 주세요. 첫 블록에서 pull 충돌(CONFLICT)이 나거나, 이 두 파일 말고 다른 파일이 보이면 두 번째 블록은 실행하지 말고 알려 주세요.

```powershell
# 1) 최신 받기 + 확인
cd D:\work\one-shot-one-cook-audit
git pull
git status --short
```

```powershell
# 2) 커밋과 push
cd D:\work\one-shot-one-cook-audit
git pull
git add standard/parts/frontend.md handoffs/2026-12-11/1030-ahyun0530-apk-share-check.md
git commit -m "docs: frontend 12/11 opinions and check results"
git push
```

push하면 바로 main에 반영돼요. push가 거절(rejected)되면 다시 `git pull` 후 push하고, 충돌이 나면 멈추고 알려 주세요. "했어"라고 알려 주시면 반영됐는지 확인할게요.

---

- 커밋 메시지는 `docs:` 등 접두어 + 한 줄 요약.
- 코드 저장소(`one-shot-one-cook`)의 WIP 브랜치 push도 같은 방식으로 안내한다.

## 1-5. GitHub Issues와 팀 메시지 (사용자 승인 후)

작업 중 아래 상황이 생기면 에이전트는 **초안을 쓰고 사용자에게 보여 준 뒤, 사용자가 승인해야만** 이 저장소 Issues에 올린다.

| 상황 | 템플릿 | 예시 |
|---|---|---|
| 다른 파트와 **당장 맞춰야 할 것** | `결정 요청`(`.github/ISSUE_TEMPLATE/decision.md`) | "G10: 가전 화면을 제출에 둘지 — 김민·김아현 의견 필요, 다르면 안지성 조율" |
| 특정 팀원이나 팀 전체에 **알릴 것** | `전달 사항`(`message.md`) | "김민님: 실기기에서 사진 업로드가 422로 거절됨, 로그 첨부" |

- 게시 명령(사용자 승인 후)도 1-4절처럼 자리표시자 없이 채운 코드 블록으로 보여 준다. 예: `gh issue create --title "[결정] G18: APK 공유 수신" --body-file handoffs/2026-12-11/issue-g18.md --label question`. `gh`가 없거나 네트워크가 막혀 있으면 초안만 보여 주고 사용자가 GitHub 웹에서 올리게 안내한다.
- 승인 질문은 무엇을 어디에 올리는지 한 문장으로 묻는다. 예: "이 결정 요청을 audit 저장소 Issues에 올릴까요?"
- `@계정` 멘션은 알림이 가므로 사용자가 원할 때만 넣는다.
- 명세는 Issue가 아니라 담당자가 파트 문서에 올린 내용과 `audit/decisions.md` 반영 기록으로 바뀐다. Issue는 요청·전달 통로다. 올린 Issue 번호는 handoff에 적는다.

**팀 메시지(단톡 등)**: Issue로 올릴 일 중 급한 것, 또는 마감 지연·리허설 결과처럼 바로 알려야 할 것은 메신저에 붙여 넣을 **짧은 메시지 초안**도 함께 쓴다(3~5줄, 링크 포함). 에이전트는 메신저에 직접 보내지 않는다.

메시지 초안도 복사해 붙여 넣으므로 **`text` 코드 블록 안에 메시지 본문만** 둔다(설명·인용 기호 없이, 링크는 실제 주소로 채워서).

예시:

```text
[원샷원쿡] 김아현: 실기기 APK에서 유튜브 공유 수신이 안 돼요(G18).
13:00까지 결정이 필요해서 Issue 올렸어요 → https://github.com/lg-ax-practial-project/one-shot-one-cook-audit/issues/1
PWA로 시연할지 APK에 추가할지 의견 부탁드려요.
```

## 1-6. PR·Issues 확인 (세션 시작할 때와 큰 작업 사이)

에이전트는 세션을 시작할 때, 그리고 작업 단위가 끝날 때마다 사용자에게 이 저장소의 PR·Issues를 확인하게 한다. `gh`를 쓸 수 있으면 읽기 명령으로 직접 조회해 요약하고, 없으면 사용자에게 GitHub 웹에서 보라고 안내한다.

```powershell
gh pr list --state open
gh pr list --search "review-requested:@me"
gh issue list --state open
gh issue list --search "mentions:@me"
```

- 사용자와 관련 있는 것만 골라 알린다: 내 리뷰 요청, 나를 멘션하거나 내 파트·G 번호를 다룬 Issue, 내 PR에 달린 코멘트·변경 요청.
- 필요에 따라 다음 행동을 제안한다: 리뷰하기, 답글 초안 쓰기(1-5절처럼 승인 후 게시), 내 파트 문서 갱신, 이미 결정된 내용이면 `git pull`.
- 한부용(저장소 관리) 세션이면 열린 PR 중 검토 대기와 마감(assignments.md 일정)이 가까운 결정 요청 Issue를 먼저 알린다.
- 조회만 하고, 승인·merge·닫기·코멘트는 사용자가 지시할 때만 한다.

## 1-7. 개발로 넘어갈 때는 새 개발 세션에서 이어 간다

이 저장소의 세션은 **기준 확인·의견·기록용**이다. 구현할 내용이 임시 개발 명세서에 있어(`〔반영·이름〕` 또는 구현 가능한 `〔임시·G〕` 값, 2절) 실제 코드를 고칠 차례가 되면, 같은 세션에서 계속하지 말고 사용자에게 **코드 저장소(`one-shot-one-cook`)에서 새 개발 세션을 열도록** 안내한다.

1. 지금 세션의 handoff를 먼저 쓴다(1-3절). "다음에 할 일"에 개발 세션이 할 일을 적는다.
2. 사용자에게 커밋·push를 안내한다(1-4절). 개발 세션이 최신 기준을 raw 링크로 읽으려면 main에 push돼 있어야 한다.
3. 아래 모양의 **시작 프롬프트**를 채워서 `text` 코드 블록으로 준다. 사용자는 코드 저장소 폴더에서 새 세션(Claude Code, Codex, Cursor 등 평소 도구)을 열고 그대로 붙여 넣는다.

```text
원샷원쿡 개발을 이어 간다. 먼저 아래를 읽고 따라라.
1) 공통 지침: https://raw.githubusercontent.com/lg-ax-practial-project/one-shot-one-cook-audit/main/AGENTS.md
2) 내 파트 문서: https://raw.githubusercontent.com/lg-ax-practial-project/one-shot-one-cook-audit/main/standard/parts/frontend.md
3) 직전 기록: https://raw.githubusercontent.com/lg-ax-practial-project/one-shot-one-cook-audit/main/handoffs/2026-12-12/0930-ahyun0530-frontend-dev-start.md
이 저장소(one-shot-one-cook)의 자체 지침도 읽고, 충돌하면 멈추고 나에게 물어라(공통 지침 1-2절).
할 일: 임시 개발 명세서의 내 파트 항목(파트 문서 "코드 작업 목록"이 있으면 그 1번부터). G3 최소 시간 값·G12는 담당 제출 전 구현하지 않는다(공통 지침 2절). 시작 전에 git pull 하고, 작업 브랜치는 dev/ahyun-<주제>로 만든다.
커밋·push는 내가 한다. 명령만 안내해라(공통 지침 1-4절).
작업이 끝나거나 멈추면 audit 저장소 handoffs/에 넣을 handoff를 코드 블록으로 써 줘라.
```

- 예시의 파트 문서·handoff 링크와 브랜치 이름은 사용자에 맞게 채운다(자리표시자 금지).
- 개발 세션의 handoff도 audit 저장소 `handoffs/`에 남긴다(작업 경로가 달라도 기록은 한곳).
- 개발 세션은 2절 임시값 규칙을 따른다. `〔임시·G〕` 값은 구현할 수 있고, G3 최소 시간 값·G12는 담당자가 올리기 전에 반영하지 않으며, G16은 명세 README 조건대로 한다. 명세에 없는 값이 필요하거나 다른 파트와 맞춰야 하면 1-5절대로 Issue 초안을 쓴다.

## 2. 기준의 위계

1. 기획서 v5 (`sources/10_plan/기획_V5_원샷원쿡_(최종본).md`)
2. **반영 기록(결정표)** [`audit/decisions.md`](audit/decisions.md) — 담당자 제출을 명세에 반영한 기록
3. **임시 개발 명세서** [`standard/specs/`](standard/specs/README.md) — 진행 중 개발 기준(D-004). **최종 아님**, 계속 최신화한다
4. **Notion 개발 명세서(D1~D6)** — 공식본(D-003). 최종 확정 시 임시 개발 명세서를 반영한다
5. `sources/20_spec/` — Notion 내보내기 사본(12/10). 참고용

위가 아래보다 우선한다. 진행 중에는 Notion보다 임시 개발 명세서가 최신이다. 폼보드, 개인 메모는 기준이 아니다. 한부용 로컬 작업 공간의 명세는 개인 정리본이라 Notion과 다를 수 있으며 기준이 아니다. 담당자가 아직 올리지 않은 쟁점은 [`audit/findings.md`](audit/findings.md)에 있다. 그런 쟁점은 임시 개발 명세서의 `〔임시·G〕` 값으로 구현할 수 있다. 에이전트가 그와 다른 값을 임의로 정하지 않는다. **안전 G3 최소 시간 값과 G12는 담당자가 올리기 전에 코드에 반영하지 않는다.** G16은 임시 개발 명세서 README 표시 규칙(D-006 반영 내용)대로 한다.

## 3. 명세를 바꿀 때

- **모두**: `git pull` 후 `main`에 바로 커밋·push한다(12/12부터 PR 필요 없음, 팀원 모두 쓰기 권한). 강제 push와 main 삭제는 막혀 있다. git이 어려우면 결과·의견을 단톡으로 한부용에게 보내도 되고, 한부용이 기록한다.
- 내 파트 항목은 내가 올린 내용이 push된 뒤 한부용이 임시 명세에 반영하고 `audit/decisions.md`에 기록한다. 다른 파트와 걸친 항목은 관련 담당끼리 맞추고, 다르면 팀장 안지성이 조율한다.
- 내 파트 문서만 고친다. 다른 파트나 공통 문서에 영향이 있으면 handoff "남은 일"에 적고 고치지 않는다.
- 관련 `G` 번호를 적는다.
- **확인은 역할별로 각자 한다**(12/12 한부용 제안, 팀장 확인 대기). 새 자료(Notion 갱신본, 폼보드, 팀 메모 등)와 명세·코드의 대조는 **자기 파트 범위만** 자기 에이전트로 확인하고, 결과(틀린 곳·빠진 곳·근거 줄)를 자기 파트 문서에 적어 push한다. 다른 파트 문제를 발견하면 고치지 말고 해당 담당에게 알린다(1-5절). 한부용은 올라온 결과를 명세와 결정표에 반영하고, 인프라·Cooking 범위만 직접 확인한다. 범위 판단이 필요한 것은 팀장 안지성이 정한다.
- 코드 수정은 `one-shot-one-cook` 저장소에서 자기 파트 작업 목록에 따라 한다.

## 4. 금지

- `private/`(Git 제외 폴더), `.env*`, API 키, 계정 번호, 서버 IP, `*.tfvars`, `*.tfstate`를 읽거나 문서·PR에 넣지 않는다.
- 안전 관련 기준(중심온도, 안전 최소 시간, 안전 확인, 보류)은 결정표 없이 바꾸지 않는다.
