# EWP-1281 save accum data to db (개발 티켓 기반 임시 TC)

| 항목 | 값 |
|---|---|
| 개발 티켓 | EWP-1281 [ET] save accum data to db |
| 기존 연결 TC | 없음 |
| 상태 | 검토 대기 |

## TC 1

| 항목 | 값 |
|---|---|
| 제목 | [AC GEN2][EWP-1281][NEW] save accum data to db |
| 검증 항목 | 테스트 방법 (SQA) TC-01 |
| Level1 Category | |
| Gen2 Project | ALL |
| Priority | Medium |
| Priority 근거 | <기준표 중 어디에 해당하는지 한 줄> |
| G2T | |

| # | Action | Data | Expected Result |
|---|---|---|---|
| 1 | 장비에 SSH로 터미널을 접속한다 | | |
| 2 | 디렉토리를 이동한다: `cd /edge/db` | | |
| 3 | 파일 내용을 확인한다: `cat <파일명>` | | 파일 내에 `aaa`가 있는지 확인한다 |
