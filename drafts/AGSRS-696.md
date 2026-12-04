# AGSRS-696 Auto Update Flag and Window Settings

| 항목 | 값 |
|---|---|
| SRS | AGSRS-696 [SRS][SID0714] Auto Update Flag and Window Settings |
| Epic | AGSRS-695 [SysRS][SID0714] Scheduled Auto Update Window & Auto Update Flag |
| Feature | AGSRS-149 [SID0700] Software Update Lifecycle, Recovery & Audit Management |
| Test Case 필드 | Required |
| 기존 연결 TC | 없음 |
| 상태 | 검토 중 |

> 조작 방식: Auto Update 설정 키는 Web HMI에 없고(`docs/ui-paths.md`), Cloud가 아직 값을 쓰지 않는다(AGSRS-695 알려진 제약 3). system_setting 값은 기존 TC G2T-2884와 같이 `db_manager` `update_records`로 바꾼다 (6-1 근거 1·4). Auto 배포는 기존 TC G2T-2331과 같이 Azure IoT Hub 포털 Device Update에서 시작하고, UM 상태·로그는 G2T-2432의 `update_monitor` IPC와 로그 파일로 본다.
> 시간창은 02:00을 기다리지 않고 장비 현지 시각 기준으로 창 값을 바꿔 열고 닫는다 (SRS 런타임 변경 반영 요구). 기본 창 TC(TC 4)만 실제 02:00 도달을 기다린다.
> Happy case만 작성한다: SRS의 TC-SID0714-FL-02(무효 Flag 값), WS-02(무효 키 쌍 행렬), WS-03(start == end 무효)은 제외한다.

## TC 1

| 항목 | 값 |
|---|---|
| 제목 | [AC GEN2][Software Update Lifecycle, Recovery & Audit Management][Scheduled Auto Update Window & Auto Update Flag] Auto Update Flag OFF 시 Auto 시작 거부 확인 |
| 검증 REQ | Flag 값 해석, Flag OFF 동작 (TC-SID0714-FL-01) |
| Level1 Category | Software Update Lifecycle, Recovery & Audit Management |
| Gen2 Project | ALL |
| Priority | High |
| Priority 근거 | Flag OFF가 무시되면 사이트가 원하지 않는 자동 업데이트가 설치됨 (주요 기능 오류, 배포 취소로 우회 가능하나 불편함 큼) |
| G2T | G2T-2915 |

| # | Action | Data | Expected Result |
|---|---|---|---|
| 1 | 터미널 1을 열고 장비에 SSH로 접속해 update_monitor 로그를 띄운다: `tail -f /edge/log/update_monitor/update_monitor.log` | | |
| 2 | 터미널 2를 열고 장비에 SSH로 접속해 응답을 구독한다: `mosquitto_sub -h localhost -V mqttv5 -F '%U %t %p' -t 'emsp/sqa_tester/+/res/#'` | | |
| 3 | 터미널 3을 열고 장비에 SSH로 접속해 현재 Auto Update 설정 값을 조회한다: `docker exec -it ac_system_gen2 sqlite3 /edge/db/edge_storage.db "SELECT key,value FROM system_setting WHERE key LIKE 'auto_fw_update%';"` | | 출력된 키와 값을 기록하고, `auto_fw_update_flag`가 없거나 `true`인지 확인한다 |
| 4 | 터미널 3에서 장비 현지 시각을 확인한다: `date` | | 출력 시각이 사이트 현지 시각인지 확인한다 |
| 5 | 터미널 3에서 download·execution 창을 현재 시각이 포함되도록 바꾼다 (예: 현재 14:10이면 13:00~16:00): `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0714 -t 'emsp/db_manager/sqa_tester/req/update_records' -m '{"db":"edge_storage.db","table":"system_setting","records":[{"key":"auto_fw_update_download_start_time","value":"13:00"},{"key":"auto_fw_update_download_end_time","value":"16:00"},{"key":"auto_fw_update_execution_start_time","value":"13:00"},{"key":"auto_fw_update_execution_end_time","value":"16:00"}]}'` | | |
| 6 | 터미널 3에서 Auto Update Flag를 OFF로 바꾼다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0714 -t 'emsp/db_manager/sqa_tester/req/update_records' -m '{"db":"edge_storage.db","table":"system_setting","records":[{"key":"auto_fw_update_flag","value":"false"}]}'` | | |
| 7 | 터미널 3에서 Auto Update 일정을 조회한다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0714 -t 'emsp/update_monitor/sqa_tester/req/get_auto_update_schedule' -m '{}'` | | 터미널 2의 `get_auto_update_schedule` 응답에서 Flag가 OFF이고, download·execution 창이 스텝 5에서 넣은 값인지 확인한다 |
| 8 | PC 브라우저에서 Azure IoT Hub 포털의 Device Update로 이동해 이 장비 그룹에 Auto Update 배포를 시작한다 | | 터미널 1에 `auto_update_disabled_at_start` 로그가 출력되는지 확인한다 |
| 9 | 배포가 끝날 때까지 기다린 뒤 Azure 포털 배포 상태에서 이 장비의 결과를 확인한다 | | 결과 코드가 `0 / 0x32010001`(resultCode / extendedResultCode)인지 확인한다 |
| 10 | 터미널 3에서 다운로드 상태를 조회한다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0714 -t 'emsp/update_monitor/sqa_tester/req/get_firmware_download_status' -m '{}'` | | 터미널 2의 응답에 이번 배포의 다운로드 세션이 없고, 다운로드·설치가 시작되지 않았는지 확인한다 |
| 11 | 터미널 3에서 Auto Update Flag를 ON으로 되돌린다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0714 -t 'emsp/db_manager/sqa_tester/req/update_records' -m '{"db":"edge_storage.db","table":"system_setting","records":[{"key":"auto_fw_update_flag","value":"true"}]}'` | | |
| 12 | 터미널 3에서 창 값을 스텝 3에서 기록한 값으로 되돌린다 (키가 없었으면 기본값 02:00~05:30 / 02:00~07:00): `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0714 -t 'emsp/db_manager/sqa_tester/req/update_records' -m '{"db":"edge_storage.db","table":"system_setting","records":[{"key":"auto_fw_update_download_start_time","value":"02:00"},{"key":"auto_fw_update_download_end_time","value":"05:30"},{"key":"auto_fw_update_execution_start_time","value":"02:00"},{"key":"auto_fw_update_execution_end_time","value":"07:00"}]}'` | | |

## TC 2

| 항목 | 값 |
|---|---|
| 제목 | [AC GEN2][Software Update Lifecycle, Recovery & Audit Management][Scheduled Auto Update Window & Auto Update Flag] 다운로드 중 Auto Update Flag OFF·ON 반영 확인 |
| 검증 REQ | Flag OFF 동작, 런타임 변경 반영 (TC-SID0714-FL-03) |
| Level1 Category | Software Update Lifecycle, Recovery & Audit Management |
| Gen2 Project | ALL |
| Priority | High |
| Priority 근거 | 진행 중 Flag OFF가 반영되지 않으면 끄라고 한 자동 업데이트가 계속 진행됨 (주요 기능 오류, 배포 취소로 우회 가능하나 불편함 큼) |
| G2T | G2T-2916 |

| # | Action | Data | Expected Result |
|---|---|---|---|
| 1 | 터미널 1을 열고 장비에 SSH로 접속해 update_monitor 로그를 띄운다: `tail -f /edge/log/update_monitor/update_monitor.log` | | |
| 2 | 터미널 2를 열고 장비에 SSH로 접속해 응답을 구독한다: `mosquitto_sub -h localhost -V mqttv5 -F '%U %t %p' -t 'emsp/sqa_tester/+/res/#'` | | |
| 3 | 터미널 3을 열고 장비에 SSH로 접속해 현재 Auto Update 설정 값을 조회한다: `docker exec -it ac_system_gen2 sqlite3 /edge/db/edge_storage.db "SELECT key,value FROM system_setting WHERE key LIKE 'auto_fw_update%';"` | | 출력된 키와 값을 기록하고, `auto_fw_update_flag`가 없거나 `true`인지 확인한다 |
| 4 | 터미널 3에서 장비 현지 시각을 확인한다: `date` | | 출력 시각이 사이트 현지 시각인지 확인한다 |
| 5 | 터미널 3에서 download 창은 현재 시각이 포함되도록, execution 창은 현재 시각 밖으로 바꾼다 (예: 현재 14:10이면 download 13:00~16:00, execution 17:00~18:00): `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0714 -t 'emsp/db_manager/sqa_tester/req/update_records' -m '{"db":"edge_storage.db","table":"system_setting","records":[{"key":"auto_fw_update_download_start_time","value":"13:00"},{"key":"auto_fw_update_download_end_time","value":"16:00"},{"key":"auto_fw_update_execution_start_time","value":"17:00"},{"key":"auto_fw_update_execution_end_time","value":"18:00"}]}'` | | |
| 6 | PC 브라우저에서 Azure IoT Hub 포털의 Device Update로 이동해 다운로드가 5분 이상 걸리는 크기의 Auto Update 배포를 이 장비 그룹에 시작한다 | | 터미널 1에 다운로드 시작 로그가 출력되는지 확인한다 |
| 7 | 터미널 3에서 다운로드 상태를 조회한다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0714 -t 'emsp/update_monitor/sqa_tester/req/get_firmware_download_status' -m '{}'` | | 터미널 2의 응답 상태가 다운로드 중이고 `downloaded_bytes`가 0보다 큰지 확인한다 |
| 8 | 터미널 3에서 변경 직전 시각을 출력하고 Auto Update Flag를 OFF로 바꾼다 (아래 한 줄을 그대로 입력한다): `date +%T; mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0714 -t 'emsp/db_manager/sqa_tester/req/update_records' -m '{"db":"edge_storage.db","table":"system_setting","records":[{"key":"auto_fw_update_flag","value":"false"}]}'` | | 출력 시각부터 5초 안에 터미널 1에 다운로드 일시정지 로그(`paused_out_of_window` 계열)가 출력되는지 확인한다 |
| 9 | 터미널 3에서 다운로드 상태를 조회한다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0714 -t 'emsp/update_monitor/sqa_tester/req/get_firmware_download_status' -m '{}'` | | 응답 상태가 일시정지(`paused_out_of_window` 계열)이고 `failed`가 아닌지 확인하고, `downloaded_bytes` 값을 기록한다 |
| 10 | 1분 기다린 뒤 터미널 3에서 다운로드 상태를 다시 조회한다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0714 -t 'emsp/update_monitor/sqa_tester/req/get_firmware_download_status' -m '{}'` | | `downloaded_bytes`가 스텝 9 값과 같은지(다운로드가 더 진행되지 않는지) 확인한다 |
| 11 | 배포 스크립트가 끝날 때까지 기다린 뒤 Azure 포털 배포 상태에서 이 장비의 결과를 확인한다 | | 결과 코드가 `0 / 0x32010002`(resultCode / extendedResultCode)인지 확인한다 |
| 12 | 터미널 3에서 Auto Update Flag를 ON으로 바꾼다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0714 -t 'emsp/db_manager/sqa_tester/req/update_records' -m '{"db":"edge_storage.db","table":"system_setting","records":[{"key":"auto_fw_update_flag","value":"true"}]}'` | | |
| 13 | Azure 포털에서 같은 Auto Update 배포를 다시 시작(Retry)한다 | | 터미널 1에 다운로드 재개 로그가 출력되는지 확인한다 |
| 14 | 터미널 3에서 다운로드 상태를 조회한다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0714 -t 'emsp/update_monitor/sqa_tester/req/get_firmware_download_status' -m '{}'` | | 응답 상태가 다운로드 중인지 확인한다. [확인 필요] `downloaded_bytes`가 스텝 9 값부터 이어지는지 확인한다 |
| 15 | Azure 포털에서 이 배포를 취소한다 | | |
| 16 | 터미널 3에서 창 값을 스텝 3에서 기록한 값으로 되돌린다 (키가 없었으면 기본값 02:00~05:30 / 02:00~07:00): `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0714 -t 'emsp/db_manager/sqa_tester/req/update_records' -m '{"db":"edge_storage.db","table":"system_setting","records":[{"key":"auto_fw_update_download_start_time","value":"02:00"},{"key":"auto_fw_update_download_end_time","value":"05:30"},{"key":"auto_fw_update_execution_start_time","value":"02:00"},{"key":"auto_fw_update_execution_end_time","value":"07:00"}]}'` | | |

## TC 3

| 항목 | 값 |
|---|---|
| 제목 | [AC GEN2][Software Update Lifecycle, Recovery & Audit Management][Scheduled Auto Update Window & Auto Update Flag] Auto Update Flag OFF 시 Push 업데이트 영향 없음 확인 |
| 검증 REQ | Flag 적용 범위 (TC-SID0714-FL-04) |
| Level1 Category | Software Update Lifecycle, Recovery & Audit Management |
| Gen2 Project | ALL |
| Priority | High |
| Priority 근거 | Flag OFF가 Push 업데이트까지 막으면 원격으로 긴급 업데이트를 할 수 없음 (주요 기능 오류, USB 업데이트로 우회 가능하나 불편함 큼) |
| G2T | G2T-2917 |

| # | Action | Data | Expected Result |
|---|---|---|---|
| 1 | 터미널 1을 열고 장비에 SSH로 접속해 update_monitor 로그를 띄운다: `tail -f /edge/log/update_monitor/update_monitor.log` | | |
| 2 | 터미널 2를 열고 장비에 SSH로 접속해 현재 Auto Update 설정 값을 조회한다: `docker exec -it ac_system_gen2 sqlite3 /edge/db/edge_storage.db "SELECT key,value FROM system_setting WHERE key LIKE 'auto_fw_update%';"` | | 출력된 키와 값을 기록한다 |
| 3 | 터미널 2에서 Auto Update Flag를 OFF로 바꾼다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0714 -t 'emsp/db_manager/sqa_tester/req/update_records' -m '{"db":"edge_storage.db","table":"system_setting","records":[{"key":"auto_fw_update_flag","value":"false"}]}'` | | |
| 4 | PC 브라우저에서 Web HMI에 로그인해 `Device Versions` 화면에서 현재 EMS 버전을 확인한다 | | 현재 버전을 기록한다 |
| 5 | [확인 필요] 이 장비에 다른 버전의 Push 업데이트(`batch_update_request`)를 보낸다 (SRS에 실행 방법 없음) | | 터미널 1에 Flag 거부 로그(`auto_update_disabled`)가 출력되지 않고, 다운로드와 설치가 바로 시작되는지 확인한다 |
| 6 | 설치와 재부팅이 끝날 때까지 기다린 뒤 Web HMI `Device Versions` 화면에서 EMS 버전을 확인한다 | | 버전이 Push로 보낸 버전으로 바뀌었는지 확인한다 |
| 7 | 터미널 2를 다시 열고 장비에 SSH로 접속해 Auto Update Flag를 ON으로 되돌린다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0714 -t 'emsp/db_manager/sqa_tester/req/update_records' -m '{"db":"edge_storage.db","table":"system_setting","records":[{"key":"auto_fw_update_flag","value":"true"}]}'` | | |

## TC 4

| 항목 | 값 |
|---|---|
| 제목 | [AC GEN2][Software Update Lifecycle, Recovery & Audit Management][Scheduled Auto Update Window & Auto Update Flag] 시간창 기본값 적용 확인 |
| 검증 REQ | 창 설정 키와 기본값, 쌍 단위 기본값 (TC-SID0714-WS-01) |
| Level1 Category | Software Update Lifecycle, Recovery & Audit Management |
| Gen2 Project | ALL |
| Priority | High |
| Priority 근거 | Cloud가 창 값을 쓰지 않아 현재 모든 장비가 기본 창으로 동작함. 기본 창이 틀리면 낮 시간에 자동 업데이트가 설치됨 (주요 기능 오류, Flag OFF로 우회 가능하나 불편함 큼) |
| G2T | G2T-2918 |

| # | Action | Data | Expected Result |
|---|---|---|---|
| 1 | 터미널 1을 열고 장비에 SSH로 접속해 update_monitor 로그를 띄운다: `tail -f /edge/log/update_monitor/update_monitor.log` | | |
| 2 | 터미널 2를 열고 장비에 SSH로 접속해 응답을 구독한다: `mosquitto_sub -h localhost -V mqttv5 -F '%U %t %p' -t 'emsp/sqa_tester/+/res/#'` | | |
| 3 | 터미널 3을 열고 장비에 SSH로 접속해 현재 Auto Update 설정 값을 조회한다: `docker exec -it ac_system_gen2 sqlite3 /edge/db/edge_storage.db "SELECT key,value FROM system_setting WHERE key LIKE 'auto_fw_update%';"` | | 출력된 키와 값을 기록하고, `auto_fw_update_flag`가 없거나 `true`인지 확인한다 |
| 4 | 시간 키 4개(`auto_fw_update_download_start_time` 등)에 값이 있으면 터미널 3에서 네 키를 빈 값으로 바꾼다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0714 -t 'emsp/db_manager/sqa_tester/req/update_records' -m '{"db":"edge_storage.db","table":"system_setting","records":[{"key":"auto_fw_update_download_start_time","value":""},{"key":"auto_fw_update_download_end_time","value":""},{"key":"auto_fw_update_execution_start_time","value":""},{"key":"auto_fw_update_execution_end_time","value":""}]}'` | | |
| 5 | 터미널 3에서 Auto Update 일정을 조회한다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0714 -t 'emsp/update_monitor/sqa_tester/req/get_auto_update_schedule' -m '{}'` | | 터미널 2의 응답에서 download 창이 02:00~05:30, execution 창이 02:00~07:00인지 확인한다 |
| 6 | 터미널 3에서 장비 현지 시각을 확인한다: `date` | | 출력 시각이 사이트 현지 시각이고 02:00~05:30 밖(낮 시간)인지 확인한다 |
| 7 | PC 브라우저에서 Azure IoT Hub 포털의 Device Update로 이동해 이 장비 그룹에 Auto Update 배포를 시작한다 | | 터미널 1에 창 밖 대기 로그(대기 사유와 시각 포함)가 출력되는지 확인한다 |
| 8 | 터미널 3에서 다운로드 상태를 조회한다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0714 -t 'emsp/update_monitor/sqa_tester/req/get_firmware_download_status' -m '{}'` | | 터미널 2의 응답에서 다운로드가 시작되지 않았는지 확인한다 |
| 9 | 장비 현지 시각 02:00이 지날 때까지 기다린다 (야간 시험) | | 02:00부터 60초 안에 터미널 1에 다운로드 시작 로그가 출력되는지 확인한다 |
| 10 | 다운로드가 끝나고 설치가 끝날 때까지 기다린 뒤 Azure 포털 배포 상태에서 이 장비의 결과를 확인한다 | | 설치가 02:00~07:00 안에 시작되었고 결과 코드가 600(설치 완료)인지 확인한다 |
| 11 | 스텝 4에서 키를 빈 값으로 바꿨으면 터미널 3을 다시 열고 장비에 SSH로 접속해 스텝 3에서 기록한 값으로 되돌린다 (예: 기록한 값이 기본값이면): `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0714 -t 'emsp/db_manager/sqa_tester/req/update_records' -m '{"db":"edge_storage.db","table":"system_setting","records":[{"key":"auto_fw_update_download_start_time","value":"02:00"},{"key":"auto_fw_update_download_end_time","value":"05:30"},{"key":"auto_fw_update_execution_start_time","value":"02:00"},{"key":"auto_fw_update_execution_end_time","value":"07:00"}]}'` | | |

## TC 5

| 항목 | 값 |
|---|---|
| 제목 | [AC GEN2][Software Update Lifecycle, Recovery & Audit Management][Scheduled Auto Update Window & Auto Update Flag] 자정 넘김 시간창·런타임 변경 반영 확인 |
| 검증 REQ | 형식과 창 의미, 런타임 변경 반영 (TC-SID0714-WS-04, WS-05) |
| Level1 Category | Software Update Lifecycle, Recovery & Audit Management |
| Gen2 Project | ALL |
| Priority | Medium |
| Priority 근거 | 자정을 넘기는 창 설정이나 창 변경 반영이 틀리면 그 설정을 쓰는 사이트만 업데이트 시각이 어긋남 (제한된 상황에서만 영향) |
| G2T | G2T-2919 |

| # | Action | Data | Expected Result |
|---|---|---|---|
| 1 | 터미널 1을 열고 장비에 SSH로 접속해 update_monitor 로그를 띄운다: `tail -f /edge/log/update_monitor/update_monitor.log` | | |
| 2 | 터미널 2를 열고 장비에 SSH로 접속해 응답을 구독한다: `mosquitto_sub -h localhost -V mqttv5 -F '%U %t %p' -t 'emsp/sqa_tester/+/res/#'` | | |
| 3 | 터미널 3을 열고 장비에 SSH로 접속해 현재 Auto Update 설정 값을 조회한다: `docker exec -it ac_system_gen2 sqlite3 /edge/db/edge_storage.db "SELECT key,value FROM system_setting WHERE key LIKE 'auto_fw_update%';"` | | 출력된 키와 값을 기록하고, `auto_fw_update_flag`가 없거나 `true`인지 확인한다 |
| 4 | 터미널 3에서 장비 현지 시각을 확인한다: `date` | | 출력 시각이 사이트 현지 시각인지 확인한다 |
| 5 | 터미널 3에서 download 창을 자정을 넘기고 현재 시각은 빠지도록 바꾸고(시작 = 현재 + 1시간, 끝 = 현재 - 1시간), execution 창은 현재 시각 밖으로 바꾼다 (예: 현재 14:10이면 download 15:00~13:00, execution 17:00~18:00): `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0714 -t 'emsp/db_manager/sqa_tester/req/update_records' -m '{"db":"edge_storage.db","table":"system_setting","records":[{"key":"auto_fw_update_download_start_time","value":"15:00"},{"key":"auto_fw_update_download_end_time","value":"13:00"},{"key":"auto_fw_update_execution_start_time","value":"17:00"},{"key":"auto_fw_update_execution_end_time","value":"18:00"}]}'` | | |
| 6 | 터미널 3에서 Auto Update 일정을 조회한다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0714 -t 'emsp/update_monitor/sqa_tester/req/get_auto_update_schedule' -m '{}'` | | 터미널 2의 응답에서 download 창이 스텝 5 값(예: 15:00~13:00)으로 기본값 대체 없이 적용되었는지 확인한다 |
| 7 | PC 브라우저에서 Azure IoT Hub 포털의 Device Update로 이동해 이 장비 그룹에 Auto Update 배포를 시작한다 | | 터미널 1에 창 밖 대기 로그(대기 사유와 시각 포함)가 출력되고 다운로드가 시작되지 않는지 확인한다 |
| 8 | 터미널 3에서 변경 직전 시각을 출력하고 download 창을 자정을 넘기고 현재 시각이 포함되도록 바꾼다 (시작 = 현재 - 1시간, 끝 = 현재 - 2시간, 예: 13:00~12:00, 아래 한 줄을 그대로 입력한다): `date +%T; mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0714 -t 'emsp/db_manager/sqa_tester/req/update_records' -m '{"db":"edge_storage.db","table":"system_setting","records":[{"key":"auto_fw_update_download_start_time","value":"13:00"},{"key":"auto_fw_update_download_end_time","value":"12:00"}]}'` | | 출력 시각부터 60초 안에 터미널 1에 다운로드 시작 로그가 출력되는지 확인한다 (UM·장비 재시작 없이) |
| 9 | 터미널 3에서 다운로드 상태를 조회한다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0714 -t 'emsp/update_monitor/sqa_tester/req/get_firmware_download_status' -m '{}'` | | 터미널 2의 응답 상태가 다운로드 중인지 확인한다 |
| 10 | Azure 포털에서 이 배포를 취소한다 | | |
| 11 | 터미널 3에서 창 값을 스텝 3에서 기록한 값으로 되돌린다 (키가 없었으면 기본값 02:00~05:30 / 02:00~07:00): `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0714 -t 'emsp/db_manager/sqa_tester/req/update_records' -m '{"db":"edge_storage.db","table":"system_setting","records":[{"key":"auto_fw_update_download_start_time","value":"02:00"},{"key":"auto_fw_update_download_end_time","value":"05:30"},{"key":"auto_fw_update_execution_start_time","value":"02:00"},{"key":"auto_fw_update_execution_end_time","value":"07:00"}]}'` | | |

## SRS 보강 요청

| TC | 규칙 | 부족한 내용 | 필요한 보강 |
|---|---|---|---|
| | 대전제, 6 | 요구사항 ID(`REQ-SID0714-nn`), 검증 방법 표(시험 조건 / 확인 수단 / 수용 기준), 검증 방법 예시(명령어)가 없음. SRS 안 TC-SID0714-* 절차에도 명령어가 없음 | REQ ID와 검증 방법 예시 명령어 추가 |
| | 6-1 | `auto_fw_update_*` system_setting 값을 시험자가 바꾸는 방법이 없음 (Web HMI 없음, Cloud 미지원). TC는 `db_manager` `update_records`로 바꿈 | 이 방법으로 UM이 변경을 감지하는지 확인, 또는 공식 변경 방법 명시 |
| | 6 | Auto 배포(`auto_schedule` 표식, source `adu_script_*`)를 Azure 포털에서 만드는 방법과 시험용 패키지·버전이 없음 | Auto 배포 준비 절차 (Push·Targeted와 구분 방법 포함) |
| | 6 | `get_auto_update_schedule`·`get_firmware_download_status` 요청 payload와 응답 필드 이름, 확인할 update_monitor 로그 문구(대기·일시정지·재개·Flag 거부)가 없음 | 응답 예시와 로그 문구 |
| 2 | 6 | Flag OFF 뒤 ON으로 바꿨을 때 일시정지된 다운로드 처리가 모호함 ("대기 중인 스크립트는 다음 조회에서 0x32010002로 종료" vs "대기 중인 시도는 재개"). 다음 Auto 배포에서 같은 오프셋부터 이어받는지 없음 | Flag ON 후 동작(재개 조건·이어받기 오프셋) 명확화 |
| 3 | 6 | Push(`batch_update_request`) 업데이트를 시험자가 보내는 방법이 없음 | Push 업데이트 실행 방법 |
| 4 | 6 | 시간 키 4개를 "키 없음" 상태로 만드는 방법이 없음 (TC는 빈 값으로 대체) | 키 삭제 방법, 또는 빈 값으로 대체해도 되는지 확인 |
