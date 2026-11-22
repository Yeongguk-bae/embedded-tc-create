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

## 대전제: SRS 보강 요청
SRS가 이 문서의 규칙(이후 추가되는 규칙 포함)대로 TC를 작성하기에 **부족하거나 규칙에 어긋나면**, 추측해서 채우지 않고 **SRS 보강을 요청**한다.
- 해당 SRS의 TC는 업로드하지 않는다 (초안은 `[확인 필요]` 표시로 남길 수 있음).
- 보강 요청은 **사용자에게 목록으로 보고만** 한다 (Jira 댓글 등 SRS 이슈에 직접 쓰지 않음).
- 보강 요청 항목: SRS 키, 어긋난 규칙(번호), 부족한 내용, 필요한 보강 내용.

| 대상 | 보강 요청 예시 |
|---|---|
| 내용 | REQ·검증 방법·수용 기준이 없어 Action/Expected Result를 쓸 수 없음, 검증 명령어 없음 |
| 계층 | 상위 Epic 또는 Feature 없음, 제목 접두 태그(`[SIDxxxx]`, `[SysRS]`, `[SRS]`) 형식 위반 |
| 필드 | Feature 이름이 Feature가 `config.json`의 `level1`에 없음 등 TC 필드를 규칙대로 지정할 수 없음 |

## 작업 순서
TBD

## 작성 규칙
> 기본 룰 출처: [Yeongguk-bae/g2t-tc-review](https://github.com/Yeongguk-bae/g2t-tc-review) SKILL.md.
> 생성한 TC는 g2t-tc-review 검사(A~G)를 모두 통과해야 한다.

### 1. TC 단위
- SRS 스토리 1개 = TC 1개가 기본. 시험 조건이 크게 다르면 TC를 분리한다.
- SRS 1개에 TC 여러 개는 허용, **TC 1개는 SRS 1개에만** 연결한다.

### 2. 제목
```
[AC Gen2][대분류][중분류] Summary
```
| 항목 | 값 |
|---|---|
| 대분류 | 연결 SRS의 상위 **Feature** 제목 (`[SIDxxxx]` 등 접두 태그 제거) |
| 중분류 | 연결 SRS의 상위 **Epic** 제목 (`[SysRS][SIDxxxx]` 접두 태그 제거) |
| 표기 | Feature/Epic 제목을 **그대로 복사** (띄어쓰기·기호까지 일치, `Web HMI` ≠ `WebHMI`) |
| 축약어 | `config.json`의 `feature_alias`에 있는 Feature는 축약어만 사용 (예: `Cloud and Mobile Communication` → `CMC`) |
| Summary | TC 이름. 아래 **Summary 작성** 참고 |

- 예: `[AC Gen2][Energy Control][TOU Support] TOU Schedule Execution`

#### Summary 작성
- **SRS 전체를 TC 1개로 검증**하면 SRS 스토리 이름(접두 태그 제거)을 그대로 쓴다.
- **요구사항이 많아 TC를 나누면** 그 TC가 검증하는 REQ 내용을 짧게 요약해 쓴다.
  - 기술 용어(Telemetry, metricPath, TOU 등)는 영어, 나머지는 한국어. `<대상> <검증 내용> 확인` 형태로 간결하게.
  - 문장 전체를 옮기지 않는다.

| SRS / REQ | Summary |
|---|---|
| `[SRS][SID0602] TOU Schedule Execution` (TC 1개) | `TOU Schedule Execution` |
| `[SRS][SID1008] Source Data Collection` – REQ-SID1008-08 "텔레메트리에서 지표 정의에 쓰이는 경로(metricPath, calculation의 경로)만 받아 두고, 나머지는 버려야 한다." | `Telemetry 정상 경로 확인` |

→ 최종: `[AC Gen2][<Feature>][<Epic>] Telemetry 정상 경로 확인`

### 3. Jira 필드
- **Embedded Level1 Category**(customfield_14100, 드롭다운) **반드시 설정**. 값 = 연결 SRS의 상위 **Feature 이름**(접두 태그 제거).
  - `feature_alias` 적용 **전** 원래 Feature 이름으로 매칭한다 (제목은 `CMC`, Category는 `Cloud and Mobile Communication`).
  - **기준은 SRS**. `config.json`의 `level1`(키 = Feature 이름 → Jira 옵션 ID)로 찾아 **ID로 설정**한다.
    - Jira 옵션 표기가 달라도(`Web HMI`, `Real-Time Monitor`) 그대로 둔다. 정리는 나중에 g2t-tc-review 데일리 검토 결과로 일괄 수정.
  - `level1`에 Feature가 없으면 **보강 요청** (대전제: Jira 옵션 추가 또는 SRS 수정).
  - SRS 연결 예외 TC(4번)는 제목 대분류로 매칭한다.
  - `Intergration`은 대응 Feature가 없으므로 **자동 생성에서 사용하지 않는다** (필요 시 사용자가 수동 작성).
- System = Embedded, 이슈 타입 = Xray Test (레이블 `N/A` 금지)

### 4. SRS 연결
- 링크 타입 **`Test`** (TC `tests` SRS) 1개만 생성. AGSRS 외 이슈에 `Test` 링크를 걸지 않는다.
- 연결 대상 SRS는 상위 Epic·Feature가 모두 있어야 한다. 없으면 생성하지 않고 **SRS 보강 요청** (대전제, 검토 분류 E).
- 예외(SRS 연결 안 함): 대분류 `Performance and Stability`, 중분류 `Sanity Check`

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
  - 결과 확인이 필요 없는 준비 동작(접속, 이동 등)도 별도 스텝으로 넣고 Result는 비운다.
- **처음 보는 사람, 리눅스를 모르는 사람도 그대로 따라 할 수 있게** 쓴다.
  - 명령어는 1스텝 1개로 나누고, 입력할 명령어를 Action에 그대로 적는다 (`` `명령어` ``).
  - 접속 방법, 경로 이동, 터미널을 새로 여는 시점, 종료 방법(`Ctrl+C`)까지 적는다.
  - 명령어 출처는 SRS의 **검증 방법 예시**를 우선하고, 없으면 `[확인 필요]`로 표시하고 **SRS 보강 요청** (대전제).

예시:

| # | Action | Data | Expected Result |
|---|---|---|---|
| 1 | 장비에 SSH로 터미널을 접속한다 | | |
| 2 | 디렉토리를 이동한다: `cd /edge/db` | | |
| 3 | 파일 내용을 확인한다: `cat <파일명>` | | 파일 내에 `aaa`가 있는지 확인한다 |
| 4 | Data의 test.sh를 실행한다: `./test.sh` | `test.sh` | 출력 결과에 `PASS`가 있는지 확인한다 |

### 7. Precondition
- 자동 생성 시 **항상 비워둔다** (Precondition 이슈 생성·연결도 하지 않음).
- 필요한 경우 사용자가 Jira에서 수동으로 작성한다.

### 8. 사용자 정의 예정
- Gen2 Project·Device Required 결정 기준

## 초안 형식
TBD (스텝 표는 `| # | Action | Data | Expected Result |`)

## Xray 업로드
- 인증 `POST https://xray.cloud.getxray.app/api/v2/authenticate`, GraphQL `/api/v2/graphql`.
- 저장 위치: 프로젝트 **AC GEN2 SQA TC (G2T)** Test Repository 최상위 폴더 **`/Gen2 - Embedded(AI Generated)`** (`config.json`의 `xray_folder`).
  - 자동 생성 TC는 모두 이 폴더에만 넣는다. 기존 수동 TC 폴더 `/Gen2-Embedded`에는 넣지 않는다.
- `createFolder`(폴더 없을 때만) → `createTest`(Manual, `folderPath` 지정) 순서. 실행은 dry → create 1 → 확인 후 나머지.
