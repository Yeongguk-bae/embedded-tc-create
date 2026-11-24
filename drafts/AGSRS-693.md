# AGSRS-693 Accumulated Value Retention

| 항목 | 값 |
|---|---|
| SRS | AGSRS-693 [SRS][SID1008] Accumulated Value Retention |
| Epic | AGSRS-219 [SysRS][SID1008] Telemetry foundation |
| Feature | AGSRS-214 [SID1000]Unified Edge Platform |
| Test Case 필드 | Required |
| 기존 연결 TC | G2T-2720 (사람 작성, SRS 검증 표 문장을 스텝으로 옮긴 형태, 폴더 `/Gen2 - Embedded`) |
| 상태 | 검토 중 |

> 사람이 직접 시험하는 흐름: 터미널 1에 보고 구독, 터미널 2에서 DB 조회·로그 확인. 조작할 설정 화면이 없어 SRS 검증 방법 예시(`sqlite3`, `journalctl`)를 따른다 (규칙 6-1 근거 4).
> Happy case만 작성: REQ-43(저장값 `version` 불일치·읽기 불가 시 삭제)은 오류 케이스라 제외한다. REQ-44(복원이 늦게 도착)는 타이밍 조건을 만들 방법이 없어 제외하고 보강 요청에 올린다.

## TC 1

| 항목 | 값 |
|---|---|
| 제목 | [AC GEN2][Unified Edge Platform][Telemetry foundation] 누적값 DB 저장과 같은 날 재부팅 후 복원 확인 |
| 검증 REQ | REQ-SID1008-41, REQ-SID1008-42, REQ-SID1008-46 |
| Level1 Category | Unified Edge Platform |
| Gen2 Project | ALL |
| Priority | High |
| Priority 근거 | 재부팅 후 누적 에너지가 사라지면 일·전체 누적 데이터가 유실되는 주요 기능 오류, 복구 불가 |
| G2T | G2T-2881 |

| # | Action | Data | Expected Result |
|---|---|---|---|
| 1 | 터미널 1을 열고 장비에 SSH로 접속한다 | | |
| 2 | 보고 값을 구독한다: `mosquitto_sub -h localhost -V mqttv5 -F '%U %p' -t 'emsp/+/energy_monitor/req/send_d2c_message' \| python3 -c "import sys,json;[print(l.split(' ',1)[0],*(lambda s:[s.get(k) for k in ('grid_200_DailyWhImp','grid_200_IncWhImp','grid_200_DailyWhExp')])(json.loads(json.loads(l.split(' ',1)[1])['message'])['site']['points']),flush=True) for l in sys.stdin]"` | | |
| 3 | 터미널 2를 열고 장비에 SSH로 접속한다 | | |
| 4 | 보고가 한 번 출력된 직후, 터미널 1에 출력된 `grid_200_DailyWhImp` 값을 기록한다 | | |
| 5 | 터미널 2에서 저장된 누적값을 조회한다: `sqlite3 /edge/db/edge_storage.db "SELECT value FROM persistent_state WHERE key='energy_monitor_accum_data';" \| python3 -m json.tool \| head -40` | | `dailyCumulativeValues`에 `grid_200_DailyWhImp`가 있고 값이 스텝 4에서 기록한 보고값과 같은지 확인한다<br>`version`이 `0.1`이고 `timestamp`가 최근 보고 시각인지 확인한다 |
| 6 | 터미널 2에서 누적·복원 로그를 확인한다: `journalctl -b --no-pager \| grep -a '\[ET\]' \| grep -a -e 'accum_data' -e 'DailyCumulative' -e 'Restor' -e 'Midnight'` | | 누적값 저장 로그가 출력되는지 확인한다 |
| 7 | [확인 필요] 터미널 2에서 같은 날 안에 장비를 재부팅한다 (재부팅 방법 없음) | | |
| 8 | 부팅이 끝나면 터미널 2를 열고 장비에 SSH로 다시 접속한다 | | |
| 9 | 복원 로그를 확인한다: `journalctl -b --no-pager \| grep -a '\[ET\]' \| grep -a -e 'accum_data' -e 'DailyCumulative' -e 'Restor' -e 'Midnight'` | | 저장값 복원 로그가 출력되는지 확인한다 |
| 10 | 터미널 1을 닫고 새 터미널 1에서 장비에 SSH로 접속한 뒤 스텝 2의 구독 명령을 다시 실행한다 | | 재부팅 후 첫 보고의 `grid_200_DailyWhImp`가 스텝 4 값 이상으로 이어지는지 확인한다 (0부터 다시 시작하지 않음) |
| 11 | 터미널 1에서 `Ctrl+C`로 구독을 종료한다 | | |

## TC 2

| 항목 | 값 |
|---|---|
| 제목 | [AC GEN2][Unified Edge Platform][Telemetry foundation] 전날 저장값 복원 시 일 누적 초기화·전체 누적 유지 확인 |
| 검증 REQ | REQ-SID1008-42 (전날 저장값), REQ-SID1008-46 |
| Level1 Category | Unified Edge Platform |
| Gen2 Project | ALL |
| Priority | Medium |
| Priority 근거 | 날짜가 바뀐 뒤 재부팅하는 경우에만 영향을 주는 제한된 상황의 일반 기능 오류 |
| G2T | G2T-2882 |

| # | Action | Data | Expected Result |
|---|---|---|---|
| 1 | 터미널 1을 열고 장비에 SSH로 접속한다 | | |
| 2 | 저장된 누적값을 조회하고 `Cumulative` 값을 기록한다: `sqlite3 /edge/db/edge_storage.db "SELECT value FROM persistent_state WHERE key='energy_monitor_accum_data';" \| python3 -m json.tool \| head -40` | | |
| 3 | [확인 필요] 저장값의 `timestamp`를 전날로 바꾼다 (변경 명령 없음) | | |
| 4 | [확인 필요] 장비를 재부팅한다 (재부팅 방법 없음) | | |
| 5 | 부팅이 끝나면 터미널 1을 열고 장비에 SSH로 다시 접속한다 | | |
| 6 | 보고 값을 구독한다: `mosquitto_sub -h localhost -V mqttv5 -F '%U %p' -t 'emsp/+/energy_monitor/req/send_d2c_message' \| python3 -c "import sys,json;[print(l.split(' ',1)[0],*(lambda s:[s.get(k) for k in ('grid_200_DailyWhImp','grid_200_IncWhImp','grid_200_DailyWhExp')])(json.loads(json.loads(l.split(' ',1)[1])['message'])['site']['points']),flush=True) for l in sys.stdin]"` | | 첫 보고의 `grid_200_DailyWhImp`가 0에서 다시 시작하는지 확인한다<br>[확인 필요] 전체 누적(`Cumulative`) 지표가 스텝 2 값 이상으로 이어지는지 확인한다 (보고 지표 이름 없음) |
| 7 | 터미널 1에서 `Ctrl+C`로 구독을 종료한다 | | |

## TC 3

| 항목 | 값 |
|---|---|
| 제목 | [AC GEN2][Unified Edge Platform][Telemetry foundation] 현지 자정 일 누적 초기화 확인 |
| 검증 REQ | REQ-SID1008-45, REQ-SID1008-46 |
| Level1 Category | Unified Edge Platform |
| Gen2 Project | ALL |
| Priority | High |
| Priority 근거 | 자정에 일 누적이 초기화되지 않으면 일별 에너지 통계가 모두 틀어지는 주요 기능 오류 |
| G2T | G2T-2883 |

| # | Action | Data | Expected Result |
|---|---|---|---|
| 1 | 터미널 1을 열고 장비에 SSH로 접속한다 | | |
| 2 | 보고 값을 구독한다: `mosquitto_sub -h localhost -V mqttv5 -F '%U %p' -t 'emsp/+/energy_monitor/req/send_d2c_message' \| python3 -c "import sys,json;[print(l.split(' ',1)[0],*(lambda s:[s.get(k) for k in ('grid_200_DailyWhImp','grid_200_IncWhImp','grid_200_DailyWhExp')])(json.loads(json.loads(l.split(' ',1)[1])['message'])['site']['points']),flush=True) for l in sys.stdin]"` | | |
| 3 | 터미널 2를 열고 장비에 SSH로 접속한다 | | |
| 4 | [확인 필요] 장치 시각을 현지 23:59로 설정한다 (설정 방법 없음) | | |
| 5 | 터미널 2에서 로그를 띄운다: `journalctl -b -f --no-pager \| grep -a '\[ET\]' \| grep -a -e 'accum_data' -e 'DailyCumulative' -e 'Restor' -e 'Midnight'` | | |
| 6 | 자정이 지나고 다음 보고가 나올 때까지 기다린다 | | 터미널 1의 `grid_200_DailyWhImp`가 0부터 다시 시작하는지 확인한다<br>터미널 2에 `Midnight reset: DailyCumulative values reset completed` 로그가 출력되는지 확인한다 |
| 7 | 터미널 2에서 `Ctrl+C`로 로그를 종료한다 | | |
| 8 | 터미널 1에서 `Ctrl+C`로 구독을 종료한다 | | |

## SRS 보강 요청

| TC | 규칙 | 부족한 내용 | 필요한 보강 |
|---|---|---|---|
| 1,2 | 6 | 장비 재부팅 방법(명령 또는 Web HMI 경로)이 없음 | 재부팅 방법 |
| 2 | 6 | REQ-42 저장 `timestamp`를 전날로 바꾸는 명령이 없음 (DB 갱신 방식) | 변경 명령 예시 |
| 2 | 6 | `Cumulative`(전체 누적) 지표의 보고 이름 예시가 없어 복원 확인 대상 지표를 특정할 수 없음 | 확인할 `Cumulative` 지표 이름 |
| 3 | 6 | REQ-45 장치 시각을 23:59로 설정하는 방법이 없음 | 시각 설정 방법 |
| 1 | 6 | REQ-44 복원값이 부팅 후 누적보다 늦게 도착하는 상황을 만드는 방법이 없음 (초안 제외) | 재현 방법 |
| 1 | 6 | REQ-46 저장·복원 로그의 기대 문구가 `Midnight reset: ...` 외에는 없음 | 저장·복원 로그 문구 |
| 1~3 | 9 | REQ-43(`version` 불일치·읽기 불가 시 삭제)은 오류 케이스라 Happy case 범위가 아니어서 제외함 | 필요 시 오류 케이스 TC 작성 여부 확인 |

## 기존 TC 비교

- 기존 TC: G2T-2720 (사람 작성, 폴더 `/Gen2 - Embedded`, 8스텝)

| # | 차이 | 내 TC | 기존 TC | 판단 |
|---|---|---|---|---|
| 1 | 내용 | DB 조회·로그 명령과 값 비교를 스텝화 | 검증 표 문장, 마지막 스텝에 예시 전체 | 내 TC (처음 보는 사람도 수행) |
| 2 | 구성 | 같은 날 복원 / 전날 복원 / 자정 리셋 3개 TC | 1개 TC | 시험 조건이 달라 분리 (규칙 1) |
| 3 | REQ-43 | 제외 (오류 케이스) | 포함 | 사용자 판단 필요 |
