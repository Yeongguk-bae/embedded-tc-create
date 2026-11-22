# Jira 필드 정리 (2026-11-20 조회)

사이트: `my.desk.qcells.com`

## TC 프로젝트: G2T (AC GEN2 SQA TC, id 13909)
이슈 타입 `Xray Test` (12490). 기존 Embedded TC 470건 (예: G2T-2816~2818).

| 필드 | ID | 필수 | 값 |
|------|----|------|----|
| System | customfield_13867 | ✅ | Embedded = 12965 (고정) |
| TC Owner | customfield_14101 | ✅ | QCells = 13378 (고정) |
| Gen2 Project | customfield_14102 | ✅ | SOL 13380 / TPO 13381 / ADV 13382 / ALL 13383 |
| Device Required | customfield_14193 | ✅ | YES 13577 / NO 13578. Embedded는 YES 고정 (NO는 Fleet·Mobile용) |
| Embedded Level1 Category | customfield_14100 | | 드롭다운. 값 = SRS 상위 Feature 이름. 옵션은 `config.json` 참고 (Level2 없음) |
| Labels | labels | | `Embedded` |

- 기존 제목 형식: `[AC GEN2][<Level1>][<기능>] <제목>` (예: `[AC GEN2][Energy Control][TOU Support] TOU Schedule Execution`)
- SRS 연결: 링크 타입 `Test` — TC `tests` SRS / SRS `is tested by` TC

## SRS 프로젝트: AGSRS (AC Gen2 System Requirements Specification, id 13543)
- 구조: 에픽 `[SysRS][SIDxxxx] ...` → 스토리 `[SRS][SIDxxxx] ...`
- 설명: `내용`(요구사항 목록) + `관련 PRD`(PRD-US_ACSYS-Gen4-xxxx)
- Labels가 기능 영역(예: Interface)을 나타냄
- `Test Case` 필드 (customfield_13900):

| 값 | ID | 스토리 수 |
|----|----|-----------|
| Required | 12998 | 29 |
| Ready | 12999 | 237 |
| Not Required | 13031 | |
| Not Available | 13644 | |
