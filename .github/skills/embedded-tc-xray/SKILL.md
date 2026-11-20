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
- 구조: 에픽 `[SysRS][SIDxxxx] <기능>` → 스토리 `[SRS][SIDxxxx] <세부 기능>`
- 신규 SRS 본문: 개요 → 관련 인터페이스 → 요구사항(`REQ-SIDxxxx-nn`) → 검증 방법 표(REQ / 시험 조건 / 확인 수단 / 수용 기준) → 검증 방법 예시(명령어)
- 구형 SRS는 `내용` + `관련 PRD`만 있고 REQ ID가 없을 수 있다.
- `Test Case` 필드(customfield_13900): Required / Ready / Not Required / Not Available

## 작업 순서
TBD

## 작성 규칙
### 확정
- **TC 단위**: SRS 스토리 1개 = TC 1개가 기본. 단, 시험 조건이 크게 다르면 TC를 분리한다.
- **중복 방지**: 생성 전 대상 스토리에 이미 `is tested by`로 연결된 G2T TC가 있는지 확인한다. (예: AGSRS-684에 G2T-2810, G2T-2817 중복 존재)

### 사용자 정의 예정
- 제목 형식, 본문/스텝 형식, 언어
- (참고) 기존 제목: `[AC GEN2][<Level1>][<에픽명>] <스토리명>`

## 초안 형식
TBD

## Xray 업로드
- 인증 `POST https://xray.cloud.getxray.app/api/v2/authenticate`, GraphQL `/api/v2/graphql`.
- `createFolder` → `createTest`(Manual) 순서. 실행은 dry → create 1 → 확인 후 나머지.
