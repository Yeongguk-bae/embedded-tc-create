# AGSRS-694 Configuration and Setting Changes

| 항목 | 값 |
|---|---|
| SRS | AGSRS-694 [SRS][SID1008] Configuration and Setting Changes |
| Epic | AGSRS-219 [SysRS][SID1008] Telemetry foundation |
| Feature | AGSRS-214 [SID1000]Unified Edge Platform |
| Test Case 필드 | Required |
| 기존 연결 TC | G2T-2719 (사람 작성, 제목 `[Configuration][NEW] Configuration and Setting Changes`, SRS 문장을 스텝으로 옮긴 형태, 폴더 `/Gen2 - Embedded`) |
| 상태 | 검토 중 |

> 사람이 직접 시험하는 흐름: 터미널 1에 보고 구독·로그, 터미널 2에서 `mosquitto_pub`로 `oem` 변경. configuration·시간대 변경은 클라우드·장치 설정이라 SRS에 방법이 없어 `[확인 필요]`로 남긴다 (규칙 6-1 근거 4).
> Happy case만 작성: REQ-49(configuration을 받기 전 변경 알림 무시)는 예외 케이스라 제외한다.

## TC 1

| 항목 | 값 |
|---|---|
| 제목 | [AC GEN2][Unified Edge Platform][Telemetry foundation] oem 설정 변경 후 다음 보고 반영 확인 |
| 검증 REQ | REQ-SID1008-50 |
| Level1 Category | Unified Edge Platform |
| Gen2 Project | ALL |
| Priority | Low |
| Priority 근거 | `oem` 값이 반영되지 않아도 보고·제어 등 서비스 이용에 큰 지장 없음 |
| G2T | G2T-2884 |

| # | Action | Data | Expected Result |
|---|---|---|---|
| 1 | 터미널 1을 열고 장비에 SSH로 접속한다 | | |
| 2 | 보고를 구독한다: `mosquitto_sub -h localhost -V mqttv5 -F '%U %p' -t 'emsp/+/energy_monitor/req/send_d2c_message' \| python3 -c "import sys,json;[print(l.split(' ',1)[0],*(lambda m:[m['version'],m['oem'],len(m.get('site',{}).get('points',{})),len(m.get('devices',[]))])(json.loads(json.loads(l.split(' ',1)[1])['message'])),flush=True) for l in sys.stdin]"` | | |
| 3 | 터미널 2를 열고 장비에 SSH로 접속한다 | | |
| 4 | 터미널 1에 출력된 첫 줄의 `oem` 값(세 번째 값)을 기록한다 | | |
| 5 | 터미널 2에서 `oem`을 변경한다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-7101 -t 'emsp/db_manager/sqa_tester/req/update_records' -m '{"db":"edge_storage.db","table":"system_setting","records":[{"key":"oem","value":"SQA_OEM"}]}'` | | |
| 6 | 다음 보고가 나올 때까지 기다린다 | | 터미널 1 다음 보고 줄의 `oem`이 `SQA_OEM`으로 바뀌었는지 확인한다 |
| 7 | 터미널 2에서 `oem`을 스텝 4에서 기록한 값으로 되돌린다 (예: 기록한 값이 `Qcells`이면): `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-7102 -t 'emsp/db_manager/sqa_tester/req/update_records' -m '{"db":"edge_storage.db","table":"system_setting","records":[{"key":"oem","value":"Qcells"}]}'` | | 다음 보고 줄의 `oem`이 원래 값으로 돌아왔는지 확인한다 |
| 8 | 터미널 1에서 `Ctrl+C`로 구독을 종료한다 | | |

## TC 2

| 항목 | 값 |
|---|---|
| 제목 | [AC GEN2][Unified Edge Platform][Telemetry foundation] Configuration 변경 후 재시작 없이 새 지표 보고 확인 |
| 검증 REQ | REQ-SID1008-47, REQ-SID1008-48, REQ-SID1008-52, REQ-SID1008-53 |
| Level1 Category | Unified Edge Platform |
| Gen2 Project | ALL |
| Priority | High |
| Priority 근거 | configuration 변경이 반영되지 않으면 새 지표가 보고되지 않아 재시작해야 하는 주요 기능 오류, 재시작으로 우회 가능하나 불편함 큼 |
| G2T | G2T-2885 |

| # | Action | Data | Expected Result |
|---|---|---|---|
| 1 | 터미널 1을 열고 장비에 SSH로 접속한다 | | |
| 2 | 변경 로그를 띄운다: `journalctl -b -f --no-pager \| grep -a '\[ET\]' \| grep -a -e 'Site JSON' -e 'state reset' -e 'reporting thread'` | | |
| 3 | 터미널 2를 열고 장비에 SSH로 접속한다 | | |
| 4 | 보고를 구독한다: `mosquitto_sub -h localhost -V mqttv5 -F '%U %p' -t 'emsp/+/energy_monitor/req/send_d2c_message'` | | |
| 5 | [확인 필요] 클라우드에서 지표 하나를 추가한 configuration을 배포한다 (배포 방법 없음) | | 터미널 1에 `Site JSON changed, refreshing instant metric map`, `TelemetryManager state reset` 로그가 출력되는지 확인한다 (energy_monitor 재시작 없음) |
| 6 | 변경 시점부터 보고 주기만큼 기다린다 | | 터미널 2에 추가한 지표가 새 보고에 들어 있고, 보고 시각이 변경 시점 기준(변경 후 보고 주기 뒤)인지 확인한다<br>[확인 필요] 누적값이 0부터 다시 시작하는지 확인한다 (확인할 지표 이름) |
| 7 | [확인 필요] 보고 직후 저장된 누적값을 조회한다 (SRS 693 예시를 가정, 이 SRS에 명령 없음): `sqlite3 /edge/db/edge_storage.db "SELECT value FROM persistent_state WHERE key='energy_monitor_accum_data';" \| python3 -m json.tool \| head -40` | | [확인 필요] 저장값이 그 보고에 쓴 configuration의 지표 구성과 같은지 확인한다 |
| 8 | 터미널 2에서 `Ctrl+C`로 구독을 종료한다 | | |
| 9 | 터미널 1에서 `Ctrl+C`로 로그를 종료한다 | | |

## TC 3

| 항목 | 값 |
|---|---|
| 제목 | [AC GEN2][Unified Edge Platform][Telemetry foundation] 시간대 변경 후 새 시간대 자정 일 누적 초기화 확인 |
| 검증 REQ | REQ-SID1008-51 |
| Level1 Category | Unified Edge Platform |
| Gen2 Project | ALL |
| Priority | Medium |
| Priority 근거 | 시간대를 바꾼 장비에서만 일 누적 초기화 시점이 어긋나는 제한된 상황의 일반 기능 오류 |
| G2T | G2T-2886 |

| # | Action | Data | Expected Result |
|---|---|---|---|
| 1 | 터미널 1을 열고 장비에 SSH로 접속한다 | | |
| 2 | 보고 값을 구독한다: `mosquitto_sub -h localhost -V mqttv5 -F '%U %p' -t 'emsp/+/energy_monitor/req/send_d2c_message' \| python3 -c "import sys,json;[print(l.split(' ',1)[0],*(lambda s:[s.get(k) for k in ('grid_200_DailyWhImp','grid_200_IncWhImp','grid_200_DailyWhExp')])(json.loads(json.loads(l.split(' ',1)[1])['message'])['site']['points']),flush=True) for l in sys.stdin]"` | | |
| 3 | 터미널 2를 열고 장비에 SSH로 접속한다 | | |
| 4 | 터미널 2에서 로그를 띄운다: `journalctl -b -f --no-pager \| grep -a '\[ET\]' \| grep -a -e 'DailyCumulative' -e 'Midnight'` | | |
| 5 | [확인 필요] 장치 시간대를 변경한다 (변경 방법·시간대 값 없음) | | |
| 6 | [확인 필요] 새 시간대의 자정이 지나고 다음 보고가 나올 때까지 기다린다 (장치 시각 조정 방법 없음) | | 터미널 1의 `grid_200_DailyWhImp`가 0부터 다시 시작하는지 확인한다<br>터미널 2에 `Midnight reset: DailyCumulative values reset completed` 로그가 새 시간대 자정에 출력되는지 확인한다 |
| 7 | 터미널 2에서 `Ctrl+C`로 로그를 종료한다 | | |
| 8 | 터미널 1에서 `Ctrl+C`로 구독을 종료한다 | | |

## SRS 보강 요청

| TC | 규칙 | 부족한 내용 | 필요한 보강 |
|---|---|---|---|
| 1 | 6 | REQ-50 기존 `oem` 값을 되돌리는 시험 뒤 정리 방법·기본 `oem` 값이 없음 (초안은 보고에 출력된 값을 기록해 복원) | 시험 후 복원 방법 |
| 2 | 6 | REQ-47·48 클라우드에서 지표를 추가한 configuration을 배포하는 방법(화면·절차)과 추가할 지표 이름이 없음 | configuration 배포 절차, 추가 지표 예시 |
| 2 | 6 | REQ-48 "누적값 0부터"를 확인할 지표와 DB 확인 명령이 없음 | 확인 대상 지표, 조회 명령 |
| 2 | 6 | REQ-52 configuration 변경 직후 DB 저장값과 보고값 비교 명령이 없음 (693의 `sqlite3` 예시를 가정) | 비교 명령 예시 |
| 3 | 6 | REQ-51 시간대 변경 방법·시간대 값·장치 시각 조정 방법이 없음 (`timezone_changed` 발생 방법) | 시간대 변경 절차, 시각 조정 방법 |
| 1~3 | 9 | REQ-49(configuration 수신 전 변경 알림 무시)는 예외 케이스라 Happy case 범위가 아니어서 제외함 | 필요 시 예외 케이스 TC 작성 여부 확인 |

## 기존 TC 비교

- 기존 TC: G2T-2719 (사람 작성, 폴더 `/Gen2 - Embedded`, 제목 중분류가 `[Configuration][NEW]`로 표준 형식과 다름)

| # | 차이 | 내 TC | 기존 TC | 판단 |
|---|---|---|---|---|
| 1 | 내용 | `oem` 변경 명령과 기대 값을 스텝화 | 검증 표 문장, 마지막 스텝에 예시 | 내 TC (처음 보는 사람도 수행) |
| 2 | 구성 | oem / configuration / 시간대 3개 TC | 1개 TC | 시험 조건이 달라 분리 (규칙 1) |
| 3 | REQ-49 | 제외 (예외 케이스) | 포함 | 사용자 판단 필요 |
