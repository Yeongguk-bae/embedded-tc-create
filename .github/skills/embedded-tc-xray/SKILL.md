---
name: embedded-tc-xray
description: SRS를 기반으로 Embedded TC를 작성하고 Jira Xray에 업로드한다. (작성 중)
---

# SRS 기반 Embedded TC 작성 → Xray 업로드

> 초안. TC 작성 형식은 사용자가 정의하는 대로 채운다.

## 사전 준비
- Atlassian MCP 연결. Jira cloudId는 `my.desk.qcells.com`.
- 환경변수 `XRAY_CLIENT_ID`, `XRAY_CLIENT_SECRET`. 출력하거나 커밋하지 않는다.

## 작업 순서
TBD

## 작성 규칙
TBD

## 초안 형식
TBD

## Xray 업로드
- 인증 `POST https://xray.cloud.getxray.app/api/v2/authenticate`, GraphQL `/api/v2/graphql`.
- `createFolder` → `createTest`(Manual) 순서. 실행은 dry → create 1 → 확인 후 나머지.
