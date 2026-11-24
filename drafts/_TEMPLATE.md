# AGSRS-685 TOU Schedule Execution

| 항목 | 값 |
|---|---|
| SRS | AGSRS-685 [SRS][SID0602] TOU Schedule Execution |
| Epic | AGSRS-123 [SysRS][SID0602] TOU Support |
| Feature | AGSRS-121 [SID0600]Energy Control |
| Test Case 필드 | Ready |
| 기존 연결 TC | 없음 |
| 상태 | 검토 대기 |

## TC 1

| 항목 | 값 |
|---|---|
| 제목 | [AC GEN2][Energy Control][TOU Support] TOU Schedule Execution |
| 검증 REQ | REQ-SID0602-01, REQ-SID0602-02 |
| Level1 Category | Energy Control |
| Gen2 Project | ALL |
| Priority | High |
| Priority 근거 | TOU 스케줄 미실행 시 주요 기능(에너지 제어) 오류, 수동 정책 변경으로 우회 가능하나 불편함 큼 |
| G2T | |

| # | Action | Data | Expected Result |
|---|---|---|---|
| 1 | 장비에 SSH로 터미널을 접속한다 | | |
| 2 | 디렉토리를 이동한다: `cd /edge/db` | | |
| 3 | 파일 내용을 확인한다: `cat <파일명>` | | 파일 내에 `aaa`가 있는지 확인한다 |
| 4 | Data의 test.sh를 실행한다: `./test.sh` | `test.sh` | 출력 결과에 `PASS`가 있는지 확인한다 |

## SRS 보강 요청

| TC | 규칙 | 부족한 내용 | 필요한 보강 |
|---|---|---|---|
| | | | |
