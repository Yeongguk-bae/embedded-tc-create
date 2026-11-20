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
| Summary | 사용자 정의 예정 (기존 예: SRS 스토리 제목에서 접두 태그 제거) |

- 예: `[AC Gen2][Energy Control][TOU Support] TOU Schedule Execution`

### 3. Jira 필드
- **Embedded Level1 Category**(customfield_14100) = 제목 대분류. 옵션에 없으면 업로드하지 말고 사용자에게 확인.
  - Category 옵션 이름이 Feature와 다르면 `config.json`의 `category_alias`(Category 값 → Feature 이름)로 대응
- System = Embedded, 이슈 타입 = Xray Test (레이블 `N/A` 금지)

### 4. SRS 연결
- 링크 타입 **`Test`** (TC `tests` SRS) 1개만 생성. AGSRS 외 이슈에 `Test` 링크를 걸지 않는다.
- 연결 대상 SRS는 상위 Epic·Feature가 모두 있어야 한다. 없으면 생성하지 않고 사용자에게 보고(검토 분류 E).
- 예외(SRS 연결 안 함): 대분류 `Performance And Stability`, 중분류 `Sanity Check`

### 5. 중복 방지
- 생성 전 대상 SRS에 `is tested by`로 연결된 G2T TC가 있는지 확인한다. (예: AGSRS-684에 G2T-2810, G2T-2817 중복)

### 6. 사용자 정의 예정
- Summary 작성 방식, 본문/스텝 형식, 언어, Gen2 Project·Device Required 결정 기준

## 초안 형식
TBD

## Xray 업로드
- 인증 `POST https://xray.cloud.getxray.app/api/v2/authenticate`, GraphQL `/api/v2/graphql`.
- `createFolder` → `createTest`(Manual) 순서. 실행은 dry → create 1 → 확인 후 나머지.
