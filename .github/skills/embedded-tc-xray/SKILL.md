---
name: embedded-tc-xray
description: SRS를 기반으로 Embedded TC를 작성하고 Jira Xray에 업로드한다. (작성 중)
---

# SRS 기반 Embedded TC 작성 → Xray 업로드

> 초안. TC 작성 형식은 사용자가 정의하는 대로 채운다.

## 사전 준비
- Atlassian MCP 연결. Jira cloudId는 `my.desk.qcells.com`.
- 환경변수 `XRAY_CLIENT_ID`, `XRAY_CLIENT_SECRET`. 출력하거나 커밋하지 않는다.

## 입력: SRS (Jira AGSRS)
- 계층: **Feature** `[SIDxx00]<대분류>` → **Epic** `[SysRS][SIDxxxx] <중분류>` → **SRS 스토리** `[SRS][SIDxxxx] <세부 기능>`
  - 예: AGSRS-121 `[SID0600]Energy Control` → AGSRS-123 `[SysRS][SID0602] TOU Support` → AGSRS-685 `[SRS][SID0602] TOU Schedule Execution`
- 신규 SRS 본문: 개요 → 관련 인터페이스 → 요구사항(`REQ-SIDxxxx-nn`) → 검증 방법 표(REQ / 시험 조건 / 확인 수단 / 수용 기준) → 검증 방법 예시(명령어)
- 구형 SRS는 `내용` + `관련 PRD`만 있고 REQ ID가 없을 수 있다.
- `Test Case` 필드(customfield_13900): Required / Ready / Not Required / Not Available
  - **SRS 스토리의 `Test Case` 필드만 본다.** 스토리는 개발자가 관리하지만 상위 Epic·Feature의 필드는 갱신되지 않았을 수 있으므로, 상위 이슈의 `Test Case` 값은 확인하거나 보강 요청에 올리지 않는다.

## 대전제: SRS 보강 요청
SRS가 이 문서의 규칙(이후 추가되는 규칙 포함)대로 TC를 작성하기에 **부족하거나 규칙에 어긋나면**, 추측해서 채우지 않고 **SRS 보강을 요청**한다.
- 초안에는 `[확인 필요]` 표시로 남기고, **보강 요청이 있어도 초안 TC는 항상 검토용으로 업로드한다** (`--review`, 아래 **초안 업로드 원칙**). 보강 요청 때문에 업로드를 막지 않는다.
- SRS에 보강이 필요한 사항(부족·규칙 위반·모호함·SRS 간 불일치 등)은 **항상 해당 TC의 설명(description)에 기록**한다. 누락하지 않는다.
- 보강 요청은 **사용자에게 목록으로 보고**하고, **해당 TC의 설명(description) 탭에 작성**한다 (Jira 댓글 등 SRS 이슈에는 직접 쓰지 않음).
  - 초안 `## SRS 보강 요청` 표를 upload.py가 TC 생성 시 설명에 넣는다. `TC` 열에 TC 번호를 적으면 그 TC에만 넣는다 (비우면 초안의 모든 TC).
  - 이미 올린 TC의 설명은 MCP `editJiraIssue`로 갱신한다 (`--sync`는 스텝만 교체).
- 보강 요청 항목: SRS 키, 어긋난 규칙(번호), 부족한 내용, 필요한 보강 내용.

| 대상 | 보강 요청 예시 |
|---|---|
| 내용 | REQ·검증 방법·수용 기준이 없어 Action/Expected Result를 쓸 수 없음, 검증 명령어 없음 |
| 계층 | 상위 Epic 또는 Feature 없음, 제목 접두 태그(`[SIDxxxx]`, `[SysRS]`, `[SRS]`) 형식 위반 |
| 필드 | Feature 이름이 `config.json`의 `level1`에 없음 등 TC 필드를 규칙대로 지정할 수 없음 |

## 초안 업로드 원칙
- **초안으로 생성한 TC는 항상 업로드한다.** 사용자 승인을 기다리지 않고 초안 작성 직후 검토용 업로드(`--review`, 상태 `검토 대기`)까지 진행한다 (dry → `--create`).
- 보강 요청 SRS도 동일하게 업로드하며, 보강 요청 표는 TC 설명에 들어간다.
- 정식 업로드(`승인` → 링크·main 이동)는 기존대로 사용자 검토 후에 한다.

## 마무리 요청
사용자가 "마무리", "검토 완료", "main으로 옮겨줘" 등으로 말하면 **설명을 다시 묻지 않고** 작업 순서 5번의 **검토 통과 후 main 이동** 1~8번을 해당 TC·SRS에 바로 수행한다 (제목 접미사 제거 → `Test` 링크 + 방향 확인 → Xray 폴더 이동 → G2T `TC_READY FOR EXECUTION` → SRS `완료`·`Test Case = Ready`·코멘트 → 초안 `업로드 완료` → commit·push).
- 도구: 상태 전이 `transitionJiraIssue`(`transitionId`: G2T 5→9→10, SRS 10), 링크 `executeWrite` `createJiraIssueLink`, 폴더 `upload.py`의 `Xray.create_folder` + GraphQL `updateTestFolder(issueId:, folderPath:)`(반환 문자열, 하위 선택 없음), 코멘트 `addOrEditJiraIssueComment`.
- SRS 상태 변경은 연결 TC가 모두 완료이고 SRS가 `Dev Done`일 때만 한다. 아니면 사용자에게 보고한다.
- 마무리 후 결과(G2T 키, 이동 폴더, SRS 상태)만 짧게 보고한다.

## 작업 순서
1. **대상 SRS 확인**: 사용자가 지정한 SRS 키(또는 JQL, 예: `Test Case = Required`)로 대상을 정한다.
2. **SRS 조회** (Atlassian MCP): 본문(REQ·검증 방법·검증 방법 예시), 상위 Epic·Feature, `Test Case` 필드, `is tested by` 링크.
3. **규칙 검사**: 계층·내용·필드가 규칙에 맞는지 본다. 부족하면 **SRS 보강 요청** 목록에 올린다 (대전제).
4. **중복 확인** (5번): 이미 연결된 TC가 있으면 초안의 `기존 연결 TC`에 적고 사용자에게 알린다.
   - **참고 TC 조회** (6-1번): 연결된 TC와 `/Gen2 - Embedded/<대분류>/<중분류>` 폴더의 사람이 쓴 TC 스텝을 읽고 조작 방식(Web HMI 경로 등)을 확인한다.
5. **초안 작성**: `drafts/<SRS키>.md` (아래 **초안 형식**), 상태 `검토 대기`. commit·push 후 사용자에게 요약 보고.
   - 사람이 Jira에서 직접 봐야 하면 **검토용 업로드**: `python3 upload.py --review` (dry) → `--review --create --limit 1` → `--review --create`.
     - 검토용으로 올리는 **모든 TC** 제목 끝에 ` (AI TC 검토중)`(`config.json`의 `review_suffix`)을 붙인다 (`[확인 필요]` 등 표시 유무와 무관). G2T-2854, G2T-2855는 이전 접미사 ` (검토중)`을 그대로 쓴다 (`review_suffix_legacy`).
     - SRS·개발 티켓 링크는 **걸지 않는다** (검토 통과 후 연결). 초안 상태는 `검토 중`이 된다.
     - 검토 중 수정: 초안을 고친 뒤 `python3 upload.py --sync` (dry) → `--sync --create`로 Jira 스텝을 교체한다.
     - 검토 통과 후 **main 이동** (사용자가 "원래 디렉토리로 옮기자"고 하면):
       1. 초안을 고쳤으면 `--sync`로 Jira 스텝 갱신.
       2. 제목에서 ` (AI TC 검토중)`(이전 TC는 ` (검토중)`) 제거 (MCP `editJiraIssue`).
       3. 설명의 AI 생성 표시는 유지한다 (3번). 해결된 보강 요청 표는 지운다.
       4. `Test` 링크 추가: MCP `executeWrite` `createJiraIssueLink` (`linkType` `Test`, `inwardIssue` = TC, `outwardIssue` = SRS). 생성 후 JQL `issue in linkedIssues("<SRS>", "is tested by")`로 방향 확인.
       5. Xray 폴더 이동: `/Gen2 - Embedded/<대분류>/<중분류>`(없으면 `createFolder`) → `updateTestFolder(issueId, folderPath)`. AI 폴더에는 남기지 않는다 (빈 `(AI)` 폴더는 미러 구조라 유지).
       6. G2T 상태를 `TC_READY FOR EXECUTION`까지 변경 (12번, 중간 전이 포함 한 번에).
       7. SRS 상태 갱신 (11번): 연결 TC가 모두 완료면 SRS `DONE`·`Test Case = Ready`·코멘트.
       8. 초안 상태 `업로드 완료`, commit·push.
6. **사용자 검토**: 사용자가 승인하면 상태를 `승인`으로 바꾼다. 보강 요청 SRS도 초안 상태는 `검토 대기`로 두고 검토용으로 업로드한다 (`보강 요청` 상태로 막지 않음).
7. **업로드**: `python3 upload.py` (dry) → `--create --limit 1` → 사용자 확인 → `--create`.
8. **링크 확인**: upload.py가 `⚠ Test 링크 없음`을 출력하면 Atlassian MCP로 `Test` 링크(TC `tests` SRS)를 추가한다.
9. **결과 보고**: 생성된 G2T 키·차단 건·보강 요청 목록을 보고하고, G2T 키가 기록된 초안을 commit·push.
10. **SRS 상태 갱신** (11번): 연결된 TC가 모두 `TC_READY FOR EXECUTION`이 되면 SRS를 `DONE`·`Test Case = Ready`로 바꾸고 코멘트를 남긴다.

## 작성 규칙
> 기본 룰 출처: [Yeongguk-bae/g2t-tc-review](https://github.com/Yeongguk-bae/g2t-tc-review) SKILL.md.
> 생성한 TC는 g2t-tc-review 검사(A~G)를 모두 통과해야 한다.

### 1. TC 단위
- SRS 스토리 1개 = TC 1개가 기본. 시험 조건이 크게 다르면 TC를 분리한다.
- 스텝이 많아 한 TC가 여러 기능을 검증하게 되면 **기능 단위로 TC를 나눈다** (G2T-2860 리뷰).
- SRS 1개에 TC 여러 개는 허용, **TC 1개는 SRS 1개에만** 연결한다.

### 2. 제목
```
[AC GEN2][대분류][중분류] Summary
```
| 항목 | 값 |
|---|---|
| 대분류 | 연결 SRS의 상위 **Feature** 제목 (`[SIDxxxx]` 등 접두 태그 제거) |
| 중분류 | 연결 SRS의 상위 **Epic** 제목 (`[SysRS][SIDxxxx]` 접두 태그 제거) |
| 표기 | Feature/Epic 제목을 **그대로 복사** (띄어쓰기·기호까지 일치, `Web HMI` ≠ `WebHMI`) |
| 축약어 | `config.json`의 `feature_alias`에 있는 Feature는 축약어만 사용 (예: `Cloud and Mobile Communication` → `CMC`) |
| Summary | TC 이름. 아래 **Summary 작성** 참고 |

- 예: `[AC GEN2][Energy Control][TOU Support] TOU Schedule Execution`
- SRS 없이 개발 티켓으로 쓰는 TC는 형식이 다르다 → 10번 참고.

#### Summary 작성
- **SRS 전체를 TC 1개로 검증**하면 SRS 스토리 이름(접두 태그 제거)을 그대로 쓴다.
- **요구사항이 많아 TC를 나누면** 그 TC가 검증하는 REQ 내용을 짧게 요약해 쓴다.
  - 기술 용어(Telemetry, metricPath, TOU 등)는 영어, 나머지는 한국어. `<대상> <검증 내용> 확인` 형태로 간결하게.
  - 문장 전체를 옮기지 않는다.

| SRS / REQ | Summary |
|---|---|
| `[SRS][SID0602] TOU Schedule Execution` (TC 1개) | `TOU Schedule Execution` |
| `[SRS][SID1008] Source Data Collection` – REQ-SID1008-08 "텔레메트리에서 지표 정의에 쓰이는 경로(metricPath, calculation의 경로)만 받아 두고, 나머지는 버려야 한다." | `Telemetry 정상 경로 확인` |

→ 최종: `[AC GEN2][<Feature>][<Epic>] Telemetry 정상 경로 확인`

### 3. Jira 필드
- **Embedded Level1 Category**(customfield_14100, 드롭다운) **반드시 설정**. 값 = 연결 SRS의 상위 **Feature 이름**(접두 태그 제거). (예외: 개발 티켓 기반 `[NEW]` TC는 비움, 10번)
  - `feature_alias` 적용 **전** 원래 Feature 이름으로 매칭한다 (제목은 `CMC`, Category는 `Cloud and Mobile Communication`).
  - **기준은 SRS**. `config.json`의 `level1`(키 = Feature 이름 → Jira 옵션 ID)로 찾아 **ID로 설정**한다.
    - Jira 옵션 표기가 달라도(`Web HMI`, `Real-Time Monitor`) 그대로 둔다. 정리는 나중에 g2t-tc-review 데일리 검토 결과로 일괄 수정.
  - `level1`에 Feature가 없으면 **보강 요청** (대전제: Jira 옵션 추가 또는 SRS 수정).
  - SRS 연결 예외 TC(4번)는 제목 대분류로 매칭한다.
  - `Intergration`은 대응 Feature가 없으므로 **자동 생성에서 사용하지 않는다** (필요 시 사용자가 수동 작성).
- System = Embedded, Device Required = YES, 이슈 타입 = Xray Test (레이블 `N/A` 금지)
- **Priority**: 객관 지표가 아니므로 **SRS를 읽고 아래 기준으로 판단**해 초안 `Priority`·`Priority 근거`(한 줄)에 적는다. 사용자가 초안·검토에서 확인한다. 값이 없거나 근거가 비면 upload.py가 차단한다.

| Highest | High | Medium | Low |
|---|---|---|---|
| 시스템 또는 핵심 서비스 불가 상태 유발 / 모든 사용자에게 즉시 영향 / 회피·우회 불가 | 주요 기능 오류 / 우회 경로 존재하나 불편함 큼 | 주요 기능 아닌 일반 기능 오류 / 제한된 상황에서만 영향 | 기능이 동작 안 해도 서비스 이용에 큰 지장 없음 |

  - 판단 대상은 "이 TC가 검증하는 기능이 실패하면 어떻게 되나". SRS 1개에서 나온 TC라도 검증 범위가 다르면 다를 수 있다.
- **보고자는 항상 `youngguk.bae`** (`config.json` `fixed_fields.reporter`). 지정하지 않으면 Xray API 키 소유자가 보고자가 된다.
- **설명(description) 첫 줄에 AI 생성 표시**: `**AI 생성 TC** (embedded-tc-xray, 출처 <SRS키>, 초안 drafts/<파일>)` (`config.json`의 `ai_marker`). upload.py가 생성 시 넣고, main(`/Gen2 - Embedded`)으로 옮긴 뒤에도 **지우지 않는다**. SRS 보강 요청 표는 그 아래에 둔다.

### 4. SRS 연결
- 링크 타입 **`Test`** (TC `tests` SRS) 1개만 생성. AGSRS 외 이슈에 `Test` 링크를 걸지 않는다.
- 연결 대상 SRS는 상위 Epic·Feature가 모두 있어야 한다. 없으면 생성하지 않고 **SRS 보강 요청** (대전제, 검토 분류 E).
- 예외(SRS 연결 안 함): 중분류 `Sanity Check`, `Performance and Stability`의 중분류 `Long Term` (SRS Epic 없는 폴더). `Long Term`은 **TC를 더 만들지 않는다** (자동 생성 대상 아님). g2t-tc-review는 `Performance and Stability` 전체를 예외로 두지만 수정하지 않는다 (사용자 결정).

### 5. 중복 방지
- 생성 전 대상 SRS에 `is tested by`로 연결된 G2T TC가 있는지 확인한다. (예: AGSRS-684에 G2T-2810, G2T-2817 중복)

### 6. 스텝 (Action / Expected Result)
- 열은 **Action / Data / Expected Result**. Data는 대부분 비운다.
- **Data**: 명령어나 조작만으로는 수행할 수 없고 **외부의 무언가가 필요할 때만** 쓴다.
  - 예: 스크립트(`test.sh`), 설정 파일, 입력 데이터 파일 등을 해당 스텝의 Data에 첨부한다.
  - Action에는 첨부한 파일을 어떻게 쓰는지 적는다 (예: `Data의 test.sh를 실행한다: ./test.sh`).
  - 첨부 파일이 아직 없으면 `[첨부 필요] <파일명>`으로 표시한다.
- 문체: Action `~한다`(xxx을 시도한다), Expected Result `~을 확인한다`.
- **Action은 빠짐없이** 모두 적는다. Expected Result는 모든 Action에 대응할 필요 없다.
- **처음 보는 사람, 리눅스를 모르는 사람도 그대로 따라 할 수 있게** 쓴다.
  - 실행할 명령어는 **스텝당 1개**. 그 명령어를 위한 준비 동작(터미널 열기, SSH 접속, 경로 이동)은 **같은 스텝에 합친다**. 준비 동작만 있는 스텝을 따로 만들지 않는다 (G2T-2861·2867 리뷰).
    - 예: ``터미널 1을 열고 장비에 SSH로 접속해 realtime_monitor 로그를 띄운다: `journalctl -b -f --no-pager | grep -a '\[RT\]'` ``
  - 로그·구독 종료(`Ctrl+C`)처럼 **기대 결과가 없는 정리 스텝은 넣지 않는다** (G2T-2884 리뷰). 다음 시험에 영향을 주는 설정 원상 복구는 넣는다.
  - 설정 변경·값 확인은 **방법(Web HMI 경로 또는 명령어)을 반드시 적는다**. "version을 0.0으로 바꾼다", "oem을 바꾼다", "DB 값과 비교한다"처럼 방법 없이 쓰지 않는다. 로그로 확인하면 확인할 로그 문구를 Expected에 적는다. 방법을 모르면 `[확인 필요]` + **SRS 보강 요청** (G2T-2883·2885 리뷰).
  - 명령어 출처는 SRS의 **검증 방법 예시**를 우선하고, 없으면 `[확인 필요]`로 표시하고 **SRS 보강 요청** (대전제).
- **장비 명령 제한**: 장비 셸(`-sh`)에는 **`python3`가 없다**. `python3`·`jq` 등 설치 여부가 확인되지 않은 도구를 쓰지 않는다. 메시지 값 추출은 `grep -oE`로 한다 (예: 6-4의 `\| grep -oE '<지표>"[^}]*'`) (G2T-2882·2883·2884·2886 리뷰).
  - **`sqlite3`는 장비 셸에 없고 컨테이너 안에서만 실행된다.** DB 조회는 `docker exec -it ac_system_gen2 sqlite3 /edge/db/<DB 파일> "<SQL>"` 형식으로 쓴다 (예: `docker exec -it ac_system_gen2 sqlite3 /edge/db/edge_storage.db "SELECT value FROM persistent_state WHERE key='energy_monitor_accum_data';"`). 결과는 출력 문자열로 판정하고 `python3 -m json.tool` 등으로 가공하지 않는다 (G2T-2881 리뷰).
- **셀 안 `|`는 명령어·정규식 안에서도 모두 `\|`로 쓴다** (`\| grep`, `'(MI\|Ext_PV)_Active_Power'`). 빠뜨리면 표 칸이 잘려 Data·Expected에 명령어 조각이 들어간다. upload.py는 칸이 4개를 넘는 스텝을 차단한다 (G2T-2878 리뷰).
- **명령어 표기**: Action 끝에 `` 설명: `명령어` `` 형식으로 쓴다. upload.py가 설명 아래 `{noformat}` 블록으로 바꿔 **복사해 바로 실행**할 수 있게 한다 (G2T-2862 리뷰, 사람 TC G2T-2748과 같은 형식).
  - 문장 중간의 백틱(버튼·키·설정 이름·로그 문구)은 업로드 시 일반 텍스트가 된다. 명령어는 문장 중간에 넣지 않는다.
- **TC 본문에 내부 참조를 쓰지 않는다**: `SKILL 6-5` 같은 스킬 번호, 초안 파일명 등. 시험자가 알아야 할 내용(예: "계통 수입·수출 5000 W 이내")을 직접 쓴다 (G2T-2860 리뷰).

예시:

| # | Action | Data | Expected Result |
|---|---|---|---|
| 1 | 터미널 1을 열고 장비에 SSH로 접속해 파일 내용을 확인한다: `cat /edge/db/<파일명>` | | 파일 내에 `aaa`가 있는지 확인한다 |
| 2 | 터미널 2를 열고 장비에 SSH로 접속해 Data의 test.sh를 실행한다: `./test.sh` | `test.sh` | 출력 결과에 `PASS`가 있는지 확인한다 |

### 6-1. 조작 방식 결정 (Web HMI / API / MQTT)
SRS는 **무엇을 확인할지**(MQTT·로그·DB)는 쓰지만 **시험자가 어디서 조작하는지**는 빠뜨리는 경우가 많다. 검증 방법 예시의 `mosquitto_pub`는 개발자용 주입 방법일 수 있다.
조작 방식은 순서를 고정하지 않고 **근거가 있는 방식**을 쓴다. 아래 순서로 근거를 찾는다.

| # | 근거 | 결과 |
|---|---|---|
| 1 | 연결된 TC·같은 폴더(`/Gen2 - Embedded/<대분류>/<중분류>`)의 사람이 쓴 TC | 그 TC의 조작 방식을 따른다 (예: G2T-2748 Web HMI Energy Policy. 경로 표기는 `docs/ui-paths.md`의 실제 화면 경로로 보정) |
| 2 | WebHMI Feature SRS에 그 설정 키·기능을 바꾸는 화면이 있음 | Web HMI로 조작한다 |
| 3 | [`docs/ui-paths.md`](../../../docs/ui-paths.md) (조작 경로 사전, **WebHMI 설정 항목** 표)에 있음 | WebHMI 페이지에서 설정을 변경해 본다 |
| 4 | 1~3에 근거 없음 | SRS·개발 티켓의 검증 방법 예시(`mosquitto_pub`, API 등)를 그대로 쓴다. 정상 케이스다 |
| 5 | UI 근거와 MQTT 예시가 모두 있는데 시험 목적이 애매함 | 초안 전에 사용자에게 묻는다 |

- **UI에서 고를 수 없는 값**(미정의 값, 범위 밖 값 등)은 UI 근거가 있어도 `mosquitto_pub`·API로 넣는다 (예: G2T-2748 정책 값 2).
- 확인 수단(MQTT 구독, 로그, DB)은 조작 방식과 별개다. Web HMI로 조작해도 SRS의 확인 수단으로 결과를 본다.
- 리뷰에서 조작 경로를 지적받으면 `docs/ui-paths.md`에 추가한다.

### 6-2. Web HMI 수동(Manual) 제어 공통 절차
Web HMI `Configuration > Basic power control > Power Control` 화면의 공통 동작이다 (SRS와 무관하게 항상 적용, 2026-11-24 사용자 지침).
TC에 **"매뉴얼로 충전/방전한다", "수동 제어"** 등이 나오면 아래 설정을 **한 스텝에 하나씩** 순서대로 넣는다.

**적용 범위** — Engineer 모드는 **실제로 충·방전을 제어할 때만** 켠다.

| TC 목적 | 조작 |
|---|---|
| 실제 충·방전(전력 방향·크기, SoC 변화 등)을 확인 | 아래 수동 제어 절차 |
| 정책 설정 저장·조회·알림·로그 확인 (`EMS Energy Policy`는 App·Web에서도 설정하므로 정책 자체를 바꾸는 시험이 필요) | `EMS Energy Policy`를 그대로 바꾼다 (MANUAL_CHARGE 등 포함). Engineer 모드는 켜지 않는다 |

| 순서 | 설정 | 값 | 비고 |
|---|---|---|---|
| 1 | `Engineer Control Mode` | Enable → `Apply Changes` | `MPU Operation CMD`는 Engineer Enable일 때만 바꿀 수 있다 |
| 2 | `MPU Operation CMD` | Manual | NOP·Auto는 Engineer Disable 상태의 Standby·Self Consumption에 대응한다. 수동 제어는 Manual만 가능 |
| 3 | `Power Control Point` | Battery 또는 System | Manual에서만 설정 가능 |
| 4a | (Battery) `Battery Target Power` | **양수 = 방전, 음수 = 충전** (W, -23000~23000) | 배터리만 사용 |
| 4b | (Battery) `PV Power Limit` | 0~38400 W | 충전 중 PV 발전 제한. **0이면 발전하지 않음** |
| 4c | (System) `System Target Power` | -48000~48000 W | PV·배터리·Grid 시스템 전체로 충전 또는 방전 |
| 5 | `Apply Changes` | | |

- 원상 복구는 `Engineer Control Mode`를 Disable로 바꾸고 `Apply Changes`를 누른다.
- SID0607 강제 충·방전 명령(`set_force_charge_discharge_mode`)은 이 수동 제어와 별개다. `EMS Energy Policy`(Time of Use 등) 상태에서 시작하면 Engineer 모드(상태 14)로 바뀌고, 끝나면 **시작 전 정책으로 돌아와야** 한다. 시작 전 제어가 정책인 경우와 수동 제어인 경우를 모두 확인한다 (G2T-2871 리뷰, 2026-11-24).
- 목표값은 **충·방전 값을 바로 입력**한다. 0으로 먼저 저장했다가 다시 바꾸는 스텝을 넣지 않는다.
- 목표값은 UI 범위가 넓어도 **6-5 실험실 전력 한도(배터리 ±3000 W 이내)**를 지킨다.
- 값의 범위·부호는 `docs/ui-paths.md` **MPU_Operation_CMD**·**Power_Control_Point** 행을 따른다.
- 예: "배터리로 3 kW 방전" → Engineer Enable → Manual → Battery → `Battery Target Power` 3000 → Apply. "PV 끄고 배터리 충전 2 kW" → … → `Battery Target Power` -2000, `PV Power Limit` 0 → Apply.

### 6-3. 실물 배터리 SoC (주입 금지)
시험 장비는 **실물 배터리**를 쓴다. 배터리가 SoC를 계속 보내므로 SoC를 강제로 바꿀 수 없다 (모든 TC 공통, 2026-11-24 사용자 지침).

- `telemetry` 등으로 **SoC를 주입하는 스텝을 쓰지 않는다**. SRS 검증 방법 예시의 SoC 주입은 배터리 미연결·시뮬레이터 전용이다 (예시의 **주석에 적힌 환경 조건을 반드시 읽는다**).
- SoC가 시작 조건이면 "배터리 SoC를 40%로 맞춘다"로 쓴다 (6-2 수동 제어로 충·방전해 맞춤). Expected는 "배터리 SoC가 40%인지 확인한다".
- 목표 SoC 도달이 확인 조건이면 "배터리 SoC가 60%에 도달할 때까지 기다린다"로 쓴다.
- 예: "SoC 40% → 60% 충전 확인" 선행 작업은 "SoC 40% 주입"이 아니라 "SoC를 40%로 맞춘다".
- **SoC 변동은 최소로**: 실물 충·방전은 시간이 오래 걸리므로 목표 SoC는 현재 SoC에서 **10% 이내**로 잡는다 (예: 40% → 45% 충전, 진행 중 35%로 변경해 방전). 다음 시나리오는 앞 시나리오가 끝난 SoC에서 이어간다.
- **SoC 경계 구간(10% 미만, 90% 초과 등)은 실물 시험에서 제외**한다. 히스테리시스에 걸려 SoC를 맞추기 어렵다. SRS에 있어도 노트에 제외 사유를 적는다 (G2T-2871 리뷰, 2026-11-24).
- 상태 전환만 보면 되는 시험(예: 취소)은 도달을 기다리지 않고 시작 직후 바로 중지한다.

### 6-4. 실물 운전 기준 (측정값 주입 금지)
모든 TC는 **실험실 실물 운전**을 기준으로 쓴다. 시뮬레이터·시뮬레이션·장치 분리 환경을 전제로 쓰지 않는다 (2026-11-24 사용자 지침).

- 계통(Grid)·부하(Load)·PV·MI·배터리 전력 등 **실제 측정값을 `telemetry`로 주입하지 않는다**. 실장비는 device_manager가 같은 경로 값을 계속 보내므로 주입 값과 섞인다.
- 조건은 실물 운전으로 만든다: 계통 수입 = 6-2 수동 제어로 `PV Power Limit` 0, `Battery Target Power` 충전(예: -3000), 계통 수출 = `Battery Target Power` 방전(예: +3000, 실험실 부하보다 커야 함).
- 기대 값은 고정 숫자가 아니라 **실측 값과 비교**한다. 실측 값은 device_manager가 보내는 telemetry를 구독해 본다: `mosquitto_sub -h localhost -V mqttv5 -t 'emsp/<수신 서비스>/device_manager/noti/telemetry' \| grep -oE '<지표>"[^}]*'` (SRS 주입 예시 토픽의 송신자 `sqa_tester`를 `device_manager`로 바꾼 것).
- 예: "계통 수입 1200 W 주입 → 20 Wh/분 누적"은 "수동 제어로 배터리 충전 -3000 W(PV 0) → 보고 `IncWhImp`가 실측 `Grid_Active_Power` × 60 ÷ 3600과 같은지"로 쓴다.
- 형식 오류 메시지(숫자가 아닌 값, 배열이 아닌 메시지, 없는 경로) 주입처럼 **실측 값을 대신하지 않는 시험**은 그대로 쓸 수 있다.

### 6-5. 실험실 전력 한도 (계통 5000 W 이내)
실험실 안전을 위해 **계통(Grid) 수입·수출은 5000 W 이내**로 한다. Grid·Load·PV·Battery를 합한 전력 흐름이 이 한도를 넘지 않게 배터리 충·방전 전력을 정한다 (모든 TC 공통, 2026-11-24 사용자 지침).

| 항목 | 실험실 값 | 비고 |
|---|---|---|
| Load | 최대 2000 W | |
| PV(MI) | 1000~1500 W | 항상 최대 발전이다. 실험실마다 MI 개수가 달라 정확한 값은 없고, 발전량은 조절할 수 없다 |
| Grid | 수입·수출 각 5000 W 이내 | 안전 한도 |

- 계통 수입 = Load + 배터리 충전 − PV, 계통 수출 = PV + 배터리 방전 − Load. 둘 다 5000 W 이내여야 한다.
- 예: PV 1000 W 발전, Load 2000 W 사용, 배터리 충전 → PV 1000 W는 모두 Load가 쓰고 남은 Load 1000 W는 Grid가 공급한다. 배터리 충전은 3000 W 정도로 잡는다 (Grid 수입 약 4000 W).
- **수동 제어(6-2)**: `Battery Target Power`는 **±3000 W 이내**로 쓴다. PV가 없을 때 Load 2000 W + 충전 3000 W = 수입 5000 W이므로 3000 W가 상한이다. `System Target Power`도 계통 전력이 5000 W를 넘지 않는 값으로 잡는다.
- **Auto(정책) 운전**: `EMS Energy Policy`(SELF_CONSUMPTION, MANUAL_CHARGE, MANUAL_DISCHARGE, TIME_OF_USE, CHARGE_FROM_SOLAR, CHARGE_FROM_SOLAR_AND_GRID 등)로 실제 충·방전이 일어나면 각 전력 수치를 직접 제어할 수 없다. 그 정책을 처음 적용하는 스텝 바로 앞에 **"Battery 충방전 limit를 제한한다 (계통 수입·수출 5000 W 이내)"** 스텝을 넣는다 (스킬 번호를 적지 않는다, 6번). 방법·값은 테스터가 알고 있으므로 따로 적지 않는다 (참고: `docs/ui-paths.md` Battery Setting의 `BatteryN Charge Limit`·`Discharge Limit`). STANDBY처럼 충·방전이 없는 정책은 넣지 않는다.

### 7. Precondition
- 자동 생성 시 **항상 비워둔다** (Precondition 이슈 생성·연결도 하지 않음).
- 필요한 경우 사용자가 Jira에서 수동으로 작성한다.

### 8. Gen2 Project·Device Required
- **Device Required = `YES` 고정** (`fixed_fields`). G2T는 Fleet·Mobile과 함께 쓰는 공용 프로젝트이고, 이 필드는 그쪽 구분용이다. Embedded TC는 모두 `YES` (기존 470건 전부 YES).
- **Gen2 Project**: 결정 규칙은 **나중에 추가 예정**. 그 전까지 `config.json`의 `defaults` 임시 기본값 **`ALL`**을 쓴다. 초안에서 `SOL`/`TPO`/`ADV`/`ALL`로 바꾸면 그 값을 쓴다.

### 9. 예외 패턴
> **현재는 적용하지 않는다.** TC는 **Happy case만** 작성한다 (SRS에 적힌 정상 동작·검증 방법 기준).
> 아래 목록은 나중에 예외 TC를 작성할 때를 위한 참고 목록이다. 적용 시점·방식은 사용자가 정한다.

- SRS에 예외 처리가 없을 수 있으므로, SRS가 다루는 대상에 해당하는 예외를 아래 패턴으로 찾는다.
- 목록은 계속 누적한다. TC 작성 중 새 패턴이 떠오르면 사용자에게 제안하고, 승인되면 추가한다.
- 시스템 단위 예외(전원·재부팅, 프로세스, 저장 공간, 네트워크, 클라우드·MQTT, 외부 장치 통신, 업데이트, Web HMI 세션, 보안·권한)는 **별도 TC로 관리**하므로 이 목록에 넣지 않는다.

#### E1. 날짜
날짜(또는 월/일) 입력·범위를 다루는 기능이면 아래를 확인한다.

| # | 패턴 | 예시 |
|---|---|---|
| E1-1 | 범위 역방향: 시작 > 종료 | `2026 ~ 2028`이면 `2028 ~ 2026`도 확인 |
| E1-2 | 존재하지 않는 날짜 | `2026-12-32` |
| E1-3 | 윤년: 윤년이 아닌 해의 2월 29일 | `2027-02-29` |
| E1-4 | 해넘이 구간 (연도 없이 월/일만 지정) | `12-01 ~ 01-01` |
| E1-5 | 달마다 다른 말일 | `04-31`, `06-31`(없는 날짜) / `01-31`(있는 날짜) |
| E1-6 | 범위 값 오류 | 월 `00`·`13`, 일 `00` |
| E1-7 | 윤년 정상 케이스 (E1-3과 짝) | `2028-02-29`는 받아들여야 함 |
| E1-8 | 시작 = 종료 | `03-01 ~ 03-01` (기간 0 또는 하루) |
| E1-9 | 경계 포함 여부 | 시작일·종료일 당일에 실제로 동작하는지 |
| E1-10 | 과거 날짜 | 이미 지난 기간 등록 |
| E1-11 | 범위 겹침 | 두 스케줄 기간이 겹칠 때 우선순위 |
| E1-12 | 형식 오류·빈 값 | `2026/12/01`, `1-1`(0 없음), 빈 값 |
| E1-13 | 2038년 문제 | 32비트 시간을 쓰는 경우 `2038-01-19` 이후 날짜 |

#### E2. 시간
시간(시:분:초) 입력·구간·타이밍을 다루는 기능이면 아래를 확인한다.

| # | 패턴 | 예시 |
|---|---|---|
| E2-1 | 자정을 넘는 시간 구간 | `22:00 ~ 06:00`, `23:59:59` → `00:00:00` 전환 |
| E2-2 | 서머타임(DST) 전환 | 1시간이 건너뛰어지거나 반복되는 구간에서 스케줄(TOU 등) 동작 |
| E2-3 | 장비 시각 변경 | 동작 중 NTP 동기화·수동 시각 변경 시 스케줄 재계산 |
| E2-4 | 범위 값 오류 | `24:00`, `25:00`, `12:60`, `-01:00` |
| E2-5 | 시작 = 종료 | `00:00 ~ 00:00` → 0시간인지 24시간인지 |
| E2-6 | 역방향 시간 (E2-1과 구분) | `14:00 ~ 10:00` → 자정을 넘는 구간으로 받는지, 오류로 거부하는지 |
| E2-7 | 경계 시각 동작 | 구간 시작·종료 정각에 전환되는지, SRS의 허용 지연(예: 60초 이내) 준수 |
| E2-8 | 연속 구간과 빈 구간 | `10:00~12:00`과 `12:00~14:00` 경계 전환, 설정하지 않은 구간은 기본 모드 |
| E2-9 | 시간대(Time Zone) 변경 | 장비 시간대 변경 시 스케줄이 현지 시간 기준인지 UTC 기준인지 |
| E2-10 | 재부팅·전원 차단 | 꺼져 있는 동안 구간 시작 시각이 지난 뒤 부팅하면 현재 구간이 적용되는지 |
| E2-11 | 시간 동기화 안 됨 | RTC 초기화(1970)·NTP 실패 상태에서 스케줄 동작·알림 |
| E2-12 | 동작 중 설정 변경 | 구간 진행 중 스케줄 수정·삭제가 바로 반영되는지 |
| E2-13 | 타임아웃 경계 | 응답 타임아웃 직전·정각·직후 (예: 29초 / 30초 / 31초) |
| E2-14 | 주기 동작 정확도 | 주기 작업(예: 60초 업로드)을 오래 돌릴 때 시간이 밀리거나 빠지는지 |
| E2-15 | 형식 오류·빈 값 | `9:00`(0 없음), `09:00 AM`, 초 단위 `10:00:30`, 빈 값 |

#### E3. 경계값
허용 범위가 있는 숫자 입력·설정값이면 **경계 바로 바깥값만 한 번씩** 입력한다. (예: 배터리 충전량 허용 범위 `1 ~ 7600`)

| # | 패턴 | 예시 |
|---|---|---|
| E3-1 | 최댓값 + 1 | `7601` |
| E3-2 | 최솟값 - 1 | `0` (최솟값이 `0`이면 `-1`) |

- (적용 시) 예외 패턴의 기대 동작(거부·오류 메시지·자동 보정 등)이 SRS에 없으면 추측하지 않는다. Expected Result를 `[확인 필요]`로 두고 **SRS 보강 요청**에 올린다 (대전제).

### 10. SRS 없이 개발 티켓으로 작성 (임시 TC)
개발 티켓이 먼저 생기고 SRS는 개발 후에 작성되는 경우, 개발 티켓을 SRS 대신 입력으로 써서 **임시 TC**를 먼저 작성할 수 있다.
- **기준은 SRS**다. 개발 티켓은 "이렇게 만들었다", SRS는 "이렇게 동작해야 한다". SRS가 나오면 TC를 SRS에 맞춘다.
- 임시 TC 표시
  - 제목: `[AC GEN2][<개발 티켓 키>][NEW] Summary`
    - 개발 티켓에는 Feature/Epic이 없으므로 `[대분류][중분류]` 대신 티켓 키와 `[NEW]`를 쓴다.
    - Summary: 개발 티켓 제목에서 접두 태그(`[ET]` 등)를 뗀 것. TC를 나누면 2번 **Summary 작성** 규칙대로 요약한다.
    - 예: [EWP-1281](https://my.desk.qcells.com/browse/EWP-1281) `[ET] save accum data to db` → `[AC GEN2][EWP-1281][NEW] save accum data to db`
  - Embedded Level1 Category: **비워 둔다** (분류는 SRS가 나온 뒤 정한다).
  - 레이블 `SRS-Pending` (`config.json`의 `srs_pending_label`)을 추가한다.
  - 개발 티켓과는 `Test`가 아닌 **일반 링크**(relates)로 연결한다 (`Test` 링크는 AGSRS에만, 4번).
  - Xray 폴더: `(AI Generated)` **최상위 폴더에 바로** 둔다 (하위 `(AI)` 폴더 아님). SRS가 나오기 전에는 감사를 통과해도 `/Gen2 - Embedded`로 옮기지 않는다.
  - 스텝: 개발 티켓에 테스트 방법(예: EWP-1281 "테스트 방법 (SQA)")이 있으면 그 명령어·시나리오를 우선 쓴다. 없으면 `[확인 필요]`.
- SRS가 나오면 TC와 대조하고, 다르면 원인별로 처리한다. TC를 구현에 맞춰 조용히 고치지 않는다.

| 원인 | 처리 |
|---|---|
| TC 작성 오류 (개발 티켓 해석 오류) | TC를 SRS에 맞게 수정 |
| 구현이 SRS와 다름 | 개발자·SRS 작성자에게 어느 쪽이 맞는지 확인 요청 (사용자에게 보고만, 대전제) |
| └ SRS가 맞음 | 결함 등록, TC는 SRS 기준 유지 |
| └ 구현이 맞음 (SRS 누락·오류) | SRS 수정 요청, 수정된 SRS 기준으로 TC 수정 |

- 대조가 끝나면 정식 TC로 바꾼다. 이후 일반 TC와 같은 흐름(감사 → main)을 따른다.
  - 제목을 `[AC GEN2][<Feature>][<Epic>] Summary`(2번)로 바꾸고, Level1 Category를 설정한다 (3번).
  - SRS에 `Test` 링크를 걸고 `SRS-Pending` 레이블을 뗀다.
  - `<Feature> (AI)/<Epic> (AI)` 하위 폴더로 옮긴다.
- 초안은 `drafts/<개발 티켓 키>.md` (템플릿 [`drafts/_TEMPLATE_DEV.md`](../../../drafts/_TEMPLATE_DEV.md)). upload.py가 위 규칙(제목 형식, Category 비움, `SRS-Pending` 레이블, `Relates` 링크)을 적용한다.

### 11. SRS 상태 갱신 (TC 작성 완료 후)
- **선행 조건**: SRS에 `is tested by`로 연결된 G2T TC가 **모두** 작성 완료여야 한다.
  - TC 작성 완료 = G2T 상태가 `TC_READY FOR EXECUTION` (`config.json`의 `tc_ready_status`). **이 상태만** 완료로 본다 (12번).
  - TC가 여러 개면 하나라도 미완료면 SRS를 바꾸지 않는다.
- **변경** (Atlassian MCP):
  1. SRS 상태 `DEV DONE` → `DONE` (`transitionJiraIssue`). SRS가 `DEV DONE`이 아니면 바꾸지 않고 사용자에게 보고한다.
  2. `Test Case` 필드(customfield_13900) → `Ready` (`config.json`의 `srs_test_case.Ready`).
  3. SRS에 코멘트 추가 (`addOrEditJiraIssueComment`). 날짜는 작업일 `YY-MM-DD`:
     ```
     YY-MM-DD
     AC Gen2 SRS 최신화
     SQA TestCase -> Ready
     SRS -> DONE & TestCase Ready
     ```
- 확인 JQL: `issue in linkedIssues("<SRS>", "is tested by")` (TC 상태), `key = <SRS>` (SRS 상태·Test Case).

### 12. G2T TC 상태
| 상태 | 의미 |
|---|---|
| `해야 할 일` | 신규 작성 중 (AI 폴더 업로드 직후 상태) |
| `진행 중` | 작성 중 (경유 상태) |
| `TC_REVIEW (Embedded)` | 작성 완료된 TC를 검토하는 중 (사람이 쓴 TC 검토용) |
| `TC_READY FOR EXECUTION` | **작성 완료** (이 상태만 완료로 본다, 11번) |
| `TC_UPDATE` | 작성 완료 후 기능 추가·변경·신설 등으로 재수정 중 |

- **main 이동 시 `TC_READY FOR EXECUTION`까지 한 번에 바꾼다** (main 이동 = 사용자·추후 AI 감사가 작성 완료로 판단했다는 뜻).
  - 전이 (MCP `transitionJiraIssue`, ID는 `config.json` `tc_status.transitions`): `해야 할 일` →(5 Start TC Update by Tester) `진행 중` →(9 Request TC Review (from Tester to ems Manager)) `TC_REVIEW (Embedded)` →(10 Finish TC Create) `TC_READY FOR EXECUTION`.
  - 이어서 11번(SRS 상태 갱신)을 확인한다: 그 SRS에 연결된 TC가 모두 완료면 SRS를 `DONE`·`Ready`로 바꾸고 코멘트를 남긴다.
  - AGSRS 전이: `Dev Done` →(10 Complete Testcase) `완료`(DONE). `Test Case`는 전이 전에 `editJiraIssue`로 `Ready`(12999).

## 초안 형식
- 파일: `drafts/<SRS키>.md` (SRS 1개 = 파일 1개, TC 여러 개는 `## TC n` 섹션으로). 템플릿: [`drafts/_TEMPLATE.md`](../../../drafts/_TEMPLATE.md)
  - `_`로 시작하는 파일은 업로드 대상에서 제외된다.
- 머리 표(`| 항목 | 값 |`): `SRS` / `Epic` / `Feature`는 `<키> <Jira 제목 그대로>`, `Test Case 필드`, `기존 연결 TC`, `상태`.
  - 상태: `검토 대기` → `승인`(사용자) → `업로드 완료`(upload.py)
    - 검토용 업로드: `검토 대기` → `검토 중`(upload.py `--review`) → 검토 통과 후 `업로드 완료`
  - SRS 연결 예외 TC(4번)는 `SRS` 칸을 비워도 된다.
  - 개발 티켓 기반 임시 TC(10번): 파일 `drafts/<개발 티켓 키>.md`, 머리 표는 `SRS`/`Epic`/`Feature` 대신 `개발 티켓` (`<키> <Jira 제목 그대로>`). `Level1 Category`는 비운다. 템플릿: [`drafts/_TEMPLATE_DEV.md`](../../../drafts/_TEMPLATE_DEV.md)
- `## TC n` 섹션: 필드 표(`제목`, `검증 REQ`, `Level1 Category`, `Gen2 Project`, `Priority`, `Priority 근거`, `G2T`) + 스텝 표 `| # | Action | Data | Expected Result |`.
  - `G2T`는 비워 둔다. 업로드 후 upload.py가 키를 기록하고, 키가 있는 TC는 다시 올리지 않는다.
  - 셀 안 `|`는 `\|`, 줄바꿈은 `<br>`. 셀 끝의 `` : `명령어` ``는 업로드 시 설명 아래 `{noformat}명령어{noformat}` 블록이 되고, 나머지 백틱은 지워진다 (6번 명령어 표기). `SRS 보강 요청` 표(설명)는 기존대로 `{{명령어}}`.
  - Data 첨부 파일은 `drafts/attachments/<SRS키>/<파일명>`에 두고 Data 칸에 `` `파일명` ``으로 적는다.
- `## SRS 보강 요청` 섹션: `| TC | 규칙 | 부족한 내용 | 필요한 보강 |` (없으면 비움). TC 생성 시 해당 TC의 설명에 들어간다 (`TC` 비우면 모든 TC).

## Xray 업로드
- 인증 `POST https://xray.cloud.getxray.app/api/v2/authenticate`, GraphQL `/api/v2/graphql`.
- 저장 위치: 프로젝트 **AC GEN2 SQA TC (G2T)** Test Repository 최상위 폴더 **`/Gen2 - Embedded(AI Generated)`** (`config.json`의 `xray_folder`).
  - **모든 TC(SRS TC, 개발 티켓 TC, 검토용 포함)는 이 AI 검토 폴더에만 올린다.** 기존 수동 TC 폴더 `/Gen2 - Embedded`에는 직접 넣지 않고, 검토 통과 후 **main 이동** 절차(작업 순서 5번)로 옮긴다.
  - 하위 폴더: `/Gen2 - Embedded`의 `<대분류>/<중분류>` 구조(138개)를 그대로 복사하고 이름 끝에 ` (AI)`를 붙였다 (예: `/Gen2 - Embedded(AI Generated)/Energy Control (AI)/TOU Support (AI)`). 새 폴더를 만들 때도 ` (AI)`를 붙인다.
  - 운영 흐름 (git 브랜치 비유): `/Gen2 - Embedded` = **main**(검증된 TC), `(AI Generated)` = **작업 브랜치**(AI 생성 TC 대기 공간).
    1. 이 스킬로 생성한 TC는 항상 `(AI Generated)`에 저장한다.
    2. 별도 감사 프로젝트에서 품질을 감사한다 (= 리뷰).
    3. 기준을 충족한 TC만 `/Gen2 - Embedded`로 이동하거나 기존 TC를 업데이트한다 (= merge). 이동·업데이트는 감사 통과 후에만 한다.
    4. `SRS-Pending` 임시 TC(10번)는 SRS 대조가 끝날 때까지 main으로 옮기지 않는다.
- `createFolder`(폴더 없을 때만) → `createTest`(Manual, `folderPath` 지정) 순서. 실행은 dry → create 1 → 확인 후 나머지.

### upload.py
```
python3 upload.py                      # dry: 규칙 검사 + 중복 확인 + 생성될 내용 출력 (쓰기 없음)
python3 upload.py --create --limit 1   # 1건만 생성 → Jira에서 확인
python3 upload.py --create             # 남은 건 모두 생성
python3 upload.py drafts/AGSRS-685.md  # 특정 초안만
python3 upload.py --review [--create]  # 검토용 ('검토 대기' 초안, 링크 없음, 제목에 (AI TC 검토중))
python3 upload.py --sync [--create] drafts/AGSRS-679.md  # 이미 올린 TC(G2T 키 있음)의 스텝을 초안으로 교체
```
- 대상: 상태 `승인` + `G2T` 칸이 빈 TC.
- 차단(업로드 안 함): `[확인 필요]`/`[첨부 필요]` 남음, 제목·Level1 Category가 Feature/Epic과 불일치, `Intergration`, 첨부 파일 없음, Action 빈 스텝, 칸이 4개 넘는 스텝(`|` 이스케이프 누락), 같은 제목 TC 존재(대소문자 무시), SRS에 이미 연결된 다른 TC 존재.
  - 개발 티켓 TC: 제목이 `[AC GEN2][<개발 티켓 키>][NEW] Summary`가 아님, Level1 Category가 채워짐, 개발 티켓 키가 AGSRS.
  - 제목 접두는 대소문자까지 `title_prefix`(`[AC GEN2]`)와 같아야 한다.
- 필드: `fixed_fields`(System·TC Owner·Device Required YES·Labels·보고자 youngguk.bae) + Level1 Category·Gen2 Project를 옵션 ID로, Priority를 이름으로 설정. `--sync`는 Priority를 바꾸지 않으므로 변경 시 MCP `editJiraIssue`. 설명(description) = AI 생성 표시 + 초안의 `SRS 보강 요청` 표 (해당 TC 행만). 설명 지정이 거부되면 설명 없이 생성하고 `⚠ 설명(AI 표시·보강 요청) 미반영`을 출력 → MCP로 추가.
- 개발 티켓 TC: Level1 Category는 보내지 않고, 레이블 `SRS-Pending`을 추가하며, 개발 티켓에 `Relates` 링크(`config.json`의 `dev_link_type`)를 건다. 폴더는 `xray_folder` 최상위.
- SRS 링크: `jira.update.issuelinks`로 `Test` 링크(개발 티켓 TC는 `Relates`)를 함께 보내고, 생성 후 JQL `linkedIssues`로 확인한다. Xray GraphQL에는 링크 mutation이 없으므로, 링크가 없으면 MCP로 추가한다.
- 폴더: SRS TC는 `<xray_folder>/<대분류> (AI)/<중분류> (AI)` (없으면 상위부터 생성), 개발 티켓 TC는 `xray_folder` 최상위.
  - 폴더 이름 = SRS Feature·Epic 이름 그대로 (대소문자·기호 포함, 2026-11-24 두 트리 모두 맞춤, `docs/xray-folder-name-check.md`). 대분류는 축약어(`CMC`) 대신 원래 Feature 이름, Epic 이름의 `/`는 경로 구분자라 ` & `로 바꾼다 (예: `Force Charge/Discharge` → `Force Charge & Discharge`).
- 보고자: 생성 후 JQL로 확인한다. 지정이 거부되면 보고자 없이 다시 생성하고 `⚠ 보고자가 youngguk.bae이 아님`을 출력한다 → MCP `editJiraIssue`로 `reporter: {"accountId": "63f2d4f6526117e1514b1315"}` 설정.
- 생성 후 초안에 G2T 키, 모든 TC 완료 시 상태 `업로드 완료`(`--review`면 `검토 중`)를 기록한다.
- `--review`: 대상 상태 `검토 대기`. 마커가 있어도 차단하지 않고 모든 TC 제목에 ` (AI TC 검토중)`을 붙인다. 링크를 보내지 않으며, SRS에 이미 연결된 TC는 알림만 한다 (같은 제목 TC는 여전히 차단).
