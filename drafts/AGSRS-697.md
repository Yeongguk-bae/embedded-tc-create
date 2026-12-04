# AGSRS-697 Auto Update Window Gating, Pause and Time Readiness

| 항목 | 값 |
|---|---|
| SRS | AGSRS-697 [SRS][SID0714] Auto Update Window Gating, Pause and Time Readiness |
| Epic | AGSRS-695 [SysRS][SID0714] Scheduled Auto Update Window & Auto Update Flag |
| Feature | AGSRS-149 [SID0700] Software Update Lifecycle, Recovery & Audit Management |
| Test Case 필드 | Required |
| 기존 연결 TC | 없음 |
| 상태 | 검토 중 |

> 조작 방식: AGSRS-696과 같다. 창 값은 `db_manager` `update_records`(G2T-2884), Auto 배포는 Azure IoT Hub 포털 Device Update(G2T-2331), UM 상태·로그는 `update_monitor` IPC와 로그 파일(G2T-2432)로 본다 (6-1 근거 1·4).
> 창 열림·닫힘은 장비 현지 시각 기준으로 창 값을 바꿔 만든다 (SRS 런타임 변경 반영 요구).
> Happy case만 작성한다: SRS의 TC-SID0714-TM-01(NTP 미동기), TM-02(NTP 응답 끊김)은 비정상 상황이라 제외한다. GT-04의 "설치 시작 직전(DM precheck 후) 창 재확인"은 시점을 맞출 수 없어 제외한다.

## TC 1

| 항목 | 값 |
|---|---|
| 제목 | [AC GEN2][Software Update Lifecycle, Recovery & Audit Management][Scheduled Auto Update Window & Auto Update Flag] Download Window 밖 대기·창 열림 시 다운로드 시작 확인 |
| 검증 REQ | Download Window (TC-SID0714-GT-01, GT-02) |
| Level1 Category | Software Update Lifecycle, Recovery & Audit Management |
| Gen2 Project | ALL |
| Priority | High |
| Priority 근거 | 창 밖 대기가 안 되면 낮 시간에 자동 다운로드가 시작되고, 창이 열려도 시작하지 않으면 자동 업데이트가 되지 않음 (주요 기능 오류, Push로 우회 가능하나 불편함 큼) |
| G2T | G2T-2920 |

| # | Action | Data | Expected Result |
|---|---|---|---|
| 1 | 터미널 1을 열고 장비에 SSH로 접속해 update_monitor 로그를 띄운다: `tail -f /edge/log/update_monitor/update_monitor.log` | | |
| 2 | 터미널 2를 열고 장비에 SSH로 접속해 응답을 구독한다: `mosquitto_sub -h localhost -V mqttv5 -F '%U %t %p' -t 'emsp/sqa_tester/+/res/#'` | | |
| 3 | 터미널 3을 열고 장비에 SSH로 접속해 현재 Auto Update 설정 값을 조회한다: `docker exec -it ac_system_gen2 sqlite3 /edge/db/edge_storage.db "SELECT key,value FROM system_setting WHERE key LIKE 'auto_fw_update%';"` | | 출력된 키와 값을 기록하고, `auto_fw_update_flag`가 없거나 `true`인지 확인한다 |
| 4 | 터미널 3에서 장비 현지 시각을 확인한다: `date` | | 출력 시각이 사이트 현지 시각인지 확인한다 |
| 5 | 터미널 3에서 download·execution 창을 현재 시각 밖으로 바꾼다 (예: 현재 14:10이면 download 16:00~17:00, execution 17:00~18:00): `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0714 -t 'emsp/db_manager/sqa_tester/req/update_records' -m '{"db":"edge_storage.db","table":"system_setting","records":[{"key":"auto_fw_update_download_start_time","value":"16:00"},{"key":"auto_fw_update_download_end_time","value":"17:00"},{"key":"auto_fw_update_execution_start_time","value":"17:00"},{"key":"auto_fw_update_execution_end_time","value":"18:00"}]}'` | | |
| 6 | PC 브라우저에서 Azure IoT Hub 포털의 Device Update로 이동해 이 장비 그룹에 Auto Update 배포를 시작한다 | | 터미널 1에 창 밖 대기 로그(대기 사유와 시각 포함)가 출력되는지 확인한다 |
| 7 | 10분 기다린 뒤 터미널 3에서 다운로드 상태를 조회한다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0714 -t 'emsp/update_monitor/sqa_tester/req/get_firmware_download_status' -m '{}'` | | 10분 동안 터미널 1에 다운로드 시작 로그가 없고, 터미널 2의 응답에서 다운로드가 시작되지 않았는지 확인한다 |
| 8 | 터미널 3에서 변경 직전 시각을 출력하고 download 창을 현재 시각이 포함되도록 바꾼다 (예: 13:00~16:00, 아래 한 줄을 그대로 입력한다): `date +%T; mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0714 -t 'emsp/db_manager/sqa_tester/req/update_records' -m '{"db":"edge_storage.db","table":"system_setting","records":[{"key":"auto_fw_update_download_start_time","value":"13:00"},{"key":"auto_fw_update_download_end_time","value":"16:00"}]}'` | | 출력 시각부터 60초 안에 터미널 1에 다운로드 시작 로그가 출력되는지 확인한다 |
| 9 | 터미널 3에서 다운로드 상태를 조회한다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0714 -t 'emsp/update_monitor/sqa_tester/req/get_firmware_download_status' -m '{}'` | | 터미널 2의 응답 상태가 다운로드 중이고 `downloaded_bytes`가 0보다 큰지 확인한다 |
| 10 | Azure 포털에서 이 배포를 취소한다 | | |
| 11 | 터미널 3에서 창 값을 스텝 3에서 기록한 값으로 되돌린다 (키가 없었으면 기본값 02:00~05:30 / 02:00~07:00): `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0714 -t 'emsp/db_manager/sqa_tester/req/update_records' -m '{"db":"edge_storage.db","table":"system_setting","records":[{"key":"auto_fw_update_download_start_time","value":"02:00"},{"key":"auto_fw_update_download_end_time","value":"05:30"},{"key":"auto_fw_update_execution_start_time","value":"02:00"},{"key":"auto_fw_update_execution_end_time","value":"07:00"}]}'` | | |

## TC 2

| 항목 | 값 |
|---|---|
| 제목 | [AC GEN2][Software Update Lifecycle, Recovery & Audit Management][Scheduled Auto Update Window & Auto Update Flag] 다운로드 중 Download Window 종료 시 일시정지·이어받기 확인 |
| 검증 REQ | Download Window (TC-SID0714-GT-03) |
| Level1 Category | Software Update Lifecycle, Recovery & Audit Management |
| Gen2 Project | ALL |
| Priority | High |
| Priority 근거 | 일시정지가 실패로 처리되거나 이어받기가 안 되면 큰 패키지의 자동 업데이트가 끝나지 않음 (주요 기능 오류, Push로 우회 가능하나 불편함 큼) |
| G2T | G2T-2921 |

| # | Action | Data | Expected Result |
|---|---|---|---|
| 1 | 터미널 1을 열고 장비에 SSH로 접속해 update_monitor 로그를 띄운다: `tail -f /edge/log/update_monitor/update_monitor.log` | | |
| 2 | 터미널 2를 열고 장비에 SSH로 접속해 응답을 구독한다: `mosquitto_sub -h localhost -V mqttv5 -F '%U %t %p' -t 'emsp/sqa_tester/+/res/#'` | | |
| 3 | 터미널 3을 열고 장비에 SSH로 접속해 현재 Auto Update 설정 값을 조회한다: `docker exec -it ac_system_gen2 sqlite3 /edge/db/edge_storage.db "SELECT key,value FROM system_setting WHERE key LIKE 'auto_fw_update%';"` | | 출력된 키와 값을 기록하고, `auto_fw_update_flag`가 없거나 `true`인지 확인한다 |
| 4 | 터미널 3에서 장비 현지 시각을 확인한다: `date` | | 출력 시각이 사이트 현지 시각인지 확인한다 |
| 5 | 터미널 3에서 download 창은 현재 시각이 포함되도록, execution 창은 현재 시각 밖으로 바꾼다 (예: 현재 14:10이면 download 13:00~16:00, execution 17:00~18:00): `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0714 -t 'emsp/db_manager/sqa_tester/req/update_records' -m '{"db":"edge_storage.db","table":"system_setting","records":[{"key":"auto_fw_update_download_start_time","value":"13:00"},{"key":"auto_fw_update_download_end_time","value":"16:00"},{"key":"auto_fw_update_execution_start_time","value":"17:00"},{"key":"auto_fw_update_execution_end_time","value":"18:00"}]}'` | | |
| 6 | PC 브라우저에서 Azure IoT Hub 포털의 Device Update로 이동해 다운로드가 5분 이상 걸리는 크기의 Auto Update 배포를 이 장비 그룹에 시작한다 | | 터미널 1에 다운로드 시작 로그가 출력되는지 확인한다 |
| 7 | 터미널 3에서 변경 직전 시각을 출력하고 download 창을 현재 시각 밖으로 바꾼다 (예: 16:00~17:00, 아래 한 줄을 그대로 입력한다): `date +%T; mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0714 -t 'emsp/db_manager/sqa_tester/req/update_records' -m '{"db":"edge_storage.db","table":"system_setting","records":[{"key":"auto_fw_update_download_start_time","value":"16:00"},{"key":"auto_fw_update_download_end_time","value":"17:00"}]}'` | | 출력 시각부터 5초 안에 터미널 1에 `paused_out_of_window` 일시정지 로그가 출력되는지 확인한다 |
| 8 | 터미널 3에서 다운로드 상태를 조회한다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0714 -t 'emsp/update_monitor/sqa_tester/req/get_firmware_download_status' -m '{}'` | | 터미널 2의 응답 상태가 `paused_out_of_window`, `failure_class`가 `none`이고 `failed`가 아닌지 확인하고, `session_id`와 `downloaded_bytes` 값을 기록한다 |
| 9 | 1분 기다린 뒤 터미널 3에서 다운로드 상태를 다시 조회한다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0714 -t 'emsp/update_monitor/sqa_tester/req/get_firmware_download_status' -m '{}'` | | `downloaded_bytes`가 스텝 8 값과 같은지(다운로드가 멈췄는지) 확인한다 |
| 10 | 터미널 3에서 변경 직전 시각을 출력하고 download 창을 다시 현재 시각이 포함되도록 바꾼다 (예: 13:00~16:00, 아래 한 줄을 그대로 입력한다): `date +%T; mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0714 -t 'emsp/db_manager/sqa_tester/req/update_records' -m '{"db":"edge_storage.db","table":"system_setting","records":[{"key":"auto_fw_update_download_start_time","value":"13:00"},{"key":"auto_fw_update_download_end_time","value":"16:00"}]}'` | | 출력 시각부터 30초 안에 터미널 1에 다운로드 재개 로그가 출력되는지 확인한다 |
| 11 | 터미널 3에서 다운로드 상태를 조회한다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0714 -t 'emsp/update_monitor/sqa_tester/req/get_firmware_download_status' -m '{}'` | | 응답의 `session_id`가 스텝 8과 같고, `downloaded_bytes`가 스텝 8 값보다 크게 이어지는지(0부터 다시 받지 않는지) 확인한다 |
| 12 | 다운로드가 끝날 때까지 기다린 뒤 터미널 3에서 다운로드 상태를 조회한다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0714 -t 'emsp/update_monitor/sqa_tester/req/get_firmware_download_status' -m '{}'` | | 응답 상태가 `ready_to_install`이고(execution 창 밖이라 설치 대기), 실패 기록이 없는지 확인한다 |
| 13 | Azure 포털에서 이 배포를 취소한다 | | |
| 14 | 터미널 3에서 창 값을 스텝 3에서 기록한 값으로 되돌린다 (키가 없었으면 기본값 02:00~05:30 / 02:00~07:00): `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0714 -t 'emsp/db_manager/sqa_tester/req/update_records' -m '{"db":"edge_storage.db","table":"system_setting","records":[{"key":"auto_fw_update_download_start_time","value":"02:00"},{"key":"auto_fw_update_download_end_time","value":"05:30"},{"key":"auto_fw_update_execution_start_time","value":"02:00"},{"key":"auto_fw_update_execution_end_time","value":"07:00"}]}'` | | |

## TC 3

| 항목 | 값 |
|---|---|
| 제목 | [AC GEN2][Software Update Lifecycle, Recovery & Audit Management][Scheduled Auto Update Window & Auto Update Flag] Execution Window 설치 시작 제한·설치 중 창 종료 확인 |
| 검증 REQ | Execution Window (TC-SID0714-GT-04, GT-05) |
| Level1 Category | Software Update Lifecycle, Recovery & Audit Management |
| Gen2 Project | ALL |
| Priority | High |
| Priority 근거 | 창 밖 설치 시작이나 설치 중 중단이 생기면 운영 시간에 재부팅되거나 업데이트가 깨짐 (주요 기능 오류, 재설치로 우회 가능하나 불편함 큼) |
| G2T | G2T-2922 |

| # | Action | Data | Expected Result |
|---|---|---|---|
| 1 | 터미널 1을 열고 장비에 SSH로 접속해 update_monitor 로그를 띄운다: `tail -f /edge/log/update_monitor/update_monitor.log` | | |
| 2 | 터미널 2를 열고 장비에 SSH로 접속해 응답을 구독한다: `mosquitto_sub -h localhost -V mqttv5 -F '%U %t %p' -t 'emsp/sqa_tester/+/res/#'` | | |
| 3 | 터미널 3을 열고 장비에 SSH로 접속해 현재 Auto Update 설정 값을 조회한다: `docker exec -it ac_system_gen2 sqlite3 /edge/db/edge_storage.db "SELECT key,value FROM system_setting WHERE key LIKE 'auto_fw_update%';"` | | 출력된 키와 값을 기록하고, `auto_fw_update_flag`가 없거나 `true`인지 확인한다 |
| 4 | 터미널 3에서 장비 현지 시각을 확인한다: `date` | | 출력 시각이 사이트 현지 시각인지 확인한다 |
| 5 | 터미널 3에서 download 창은 현재 시각이 포함되도록, execution 창은 현재 시각 밖으로 바꾼다 (예: 현재 14:10이면 download 13:00~16:00, execution 17:00~18:00): `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0714 -t 'emsp/db_manager/sqa_tester/req/update_records' -m '{"db":"edge_storage.db","table":"system_setting","records":[{"key":"auto_fw_update_download_start_time","value":"13:00"},{"key":"auto_fw_update_download_end_time","value":"16:00"},{"key":"auto_fw_update_execution_start_time","value":"17:00"},{"key":"auto_fw_update_execution_end_time","value":"18:00"}]}'` | | |
| 6 | PC 브라우저에서 Web HMI에 로그인해 `Device Versions` 화면에서 현재 EMS 버전을 확인한다 | | 현재 버전을 기록한다 |
| 7 | PC 브라우저에서 Azure IoT Hub 포털의 Device Update로 이동해 현재와 다른 버전의 Auto Update 배포를 이 장비 그룹에 시작한다 | | 터미널 1에 다운로드 시작 로그가 출력되는지 확인한다 |
| 8 | 다운로드가 끝난 뒤 10분 기다리고 터미널 3에서 다운로드 상태를 조회한다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0714 -t 'emsp/update_monitor/sqa_tester/req/get_firmware_download_status' -m '{}'` | | 터미널 2의 응답 상태가 `ready_to_install`로 유지되고, 10분 동안 터미널 1에 설치 시작 로그가 없는지 확인한다 |
| 9 | 터미널 3에서 변경 직전 시각을 출력하고 execution 창을 현재 시각이 포함되도록 바꾼다 (예: 13:00~16:00, 아래 한 줄을 그대로 입력한다): `date +%T; mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0714 -t 'emsp/db_manager/sqa_tester/req/update_records' -m '{"db":"edge_storage.db","table":"system_setting","records":[{"key":"auto_fw_update_execution_start_time","value":"13:00"},{"key":"auto_fw_update_execution_end_time","value":"16:00"}]}'` | | 출력 시각부터 30초 안에 터미널 1에 설치 시작 로그가 출력되는지 확인한다 |
| 10 | 설치가 진행 중일 때 터미널 3에서 execution 창을 현재 시각 밖으로 바꾼다 (예: 17:00~18:00): `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0714 -t 'emsp/db_manager/sqa_tester/req/update_records' -m '{"db":"edge_storage.db","table":"system_setting","records":[{"key":"auto_fw_update_execution_start_time","value":"17:00"},{"key":"auto_fw_update_execution_end_time","value":"18:00"}]}'` | | 터미널 1에 설치 중단·일시정지 로그가 출력되지 않고 설치가 계속되는지 확인한다 |
| 11 | 설치와 재부팅이 끝날 때까지 기다린 뒤 Azure 포털 배포 상태에서 이 장비의 결과를 확인한다 | | 결과 코드가 600(설치 완료)인지 확인한다 |
| 12 | Web HMI `Device Versions` 화면에서 EMS 버전을 확인한다 | | 버전이 배포한 버전으로 바뀌었는지 확인한다 |
| 13 | 터미널 3을 다시 열고 장비에 SSH로 접속해 창 값을 스텝 3에서 기록한 값으로 되돌린다 (키가 없었으면 기본값 02:00~05:30 / 02:00~07:00): `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0714 -t 'emsp/db_manager/sqa_tester/req/update_records' -m '{"db":"edge_storage.db","table":"system_setting","records":[{"key":"auto_fw_update_download_start_time","value":"02:00"},{"key":"auto_fw_update_download_end_time","value":"05:30"},{"key":"auto_fw_update_execution_start_time","value":"02:00"},{"key":"auto_fw_update_execution_end_time","value":"07:00"}]}'` | | |

## TC 4

| 항목 | 값 |
|---|---|
| 제목 | [AC GEN2][Software Update Lifecycle, Recovery & Audit Management][Scheduled Auto Update Window & Auto Update Flag] 비 Auto 업데이트 시간창 미적용 확인 |
| 검증 REQ | 기존 동작 보존 (TC-SID0714-GT-06) |
| Level1 Category | Software Update Lifecycle, Recovery & Audit Management |
| Gen2 Project | ALL |
| Priority | High |
| Priority 근거 | 시간창이 Push 업데이트까지 막으면 원격 긴급 업데이트를 할 수 없음 (주요 기능 오류, USB 업데이트로 우회 가능하나 불편함 큼) |
| G2T | G2T-2923 |

| # | Action | Data | Expected Result |
|---|---|---|---|
| 1 | 터미널 1을 열고 장비에 SSH로 접속해 update_monitor 로그를 띄운다: `tail -f /edge/log/update_monitor/update_monitor.log` | | |
| 2 | 터미널 2를 열고 장비에 SSH로 접속해 현재 Auto Update 설정 값을 조회한다: `docker exec -it ac_system_gen2 sqlite3 /edge/db/edge_storage.db "SELECT key,value FROM system_setting WHERE key LIKE 'auto_fw_update%';"` | | 출력된 키와 값을 기록한다 |
| 3 | 터미널 2에서 장비 현지 시각을 확인한다: `date` | | 출력 시각이 사이트 현지 시각인지 확인한다 |
| 4 | 터미널 2에서 download·execution 창을 현재 시각 밖으로 바꾼다 (예: 현재 14:10이면 download 16:00~17:00, execution 17:00~18:00): `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0714 -t 'emsp/db_manager/sqa_tester/req/update_records' -m '{"db":"edge_storage.db","table":"system_setting","records":[{"key":"auto_fw_update_download_start_time","value":"16:00"},{"key":"auto_fw_update_download_end_time","value":"17:00"},{"key":"auto_fw_update_execution_start_time","value":"17:00"},{"key":"auto_fw_update_execution_end_time","value":"18:00"}]}'` | | |
| 5 | PC 브라우저에서 Web HMI에 로그인해 `Device Versions` 화면에서 현재 EMS 버전을 확인한다 | | 현재 버전을 기록한다 |
| 6 | [확인 필요] 이 장비에 다른 버전의 Push 업데이트(`batch_update_request`)를 보낸다 (SRS에 실행 방법 없음) | | 터미널 1에 창 대기(`paused_out_of_window`) 로그가 출력되지 않고, 다운로드와 설치가 바로 시작되는지 확인한다 |
| 7 | 설치와 재부팅이 끝날 때까지 기다린 뒤 Web HMI `Device Versions` 화면에서 EMS 버전을 확인한다 | | 버전이 Push로 보낸 버전으로 바뀌었는지 확인한다 |
| 8 | 터미널 2를 다시 열고 장비에 SSH로 접속해 창 값을 스텝 2에서 기록한 값으로 되돌린다 (키가 없었으면 기본값 02:00~05:30 / 02:00~07:00): `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0714 -t 'emsp/db_manager/sqa_tester/req/update_records' -m '{"db":"edge_storage.db","table":"system_setting","records":[{"key":"auto_fw_update_download_start_time","value":"02:00"},{"key":"auto_fw_update_download_end_time","value":"05:30"},{"key":"auto_fw_update_execution_start_time","value":"02:00"},{"key":"auto_fw_update_execution_end_time","value":"07:00"}]}'` | | |

## TC 5

| 항목 | 값 |
|---|---|
| 제목 | [AC GEN2][Software Update Lifecycle, Recovery & Audit Management][Scheduled Auto Update Window & Auto Update Flag] 타임존 변경 시 시간창 재판정 확인 |
| 검증 REQ | 시간 준비 (TC-SID0714-TM-03) |
| Level1 Category | Software Update Lifecycle, Recovery & Audit Management |
| Gen2 Project | ALL |
| Priority | Medium |
| Priority 근거 | 타임존 변경이 반영되지 않으면 타임존을 바꾼 사이트만 업데이트 시각이 어긋남 (제한된 상황에서만 영향) |
| G2T | G2T-2924 |

| # | Action | Data | Expected Result |
|---|---|---|---|
| 1 | 터미널 1을 열고 장비에 SSH로 접속해 update_monitor 로그를 띄운다: `tail -f /edge/log/update_monitor/update_monitor.log` | | |
| 2 | 터미널 2를 열고 장비에 SSH로 접속해 응답을 구독한다: `mosquitto_sub -h localhost -V mqttv5 -F '%U %t %p' -t 'emsp/sqa_tester/+/res/#'` | | |
| 3 | 터미널 3을 열고 장비에 SSH로 접속해 현재 Auto Update 설정 값과 타임존을 조회한다: `docker exec -it ac_system_gen2 sqlite3 /edge/db/edge_storage.db "SELECT key,value FROM system_setting WHERE key LIKE 'auto_fw_update%' OR key='timezone';"` | | 출력된 키와 값(`timezone` 포함)을 기록한다 |
| 4 | 터미널 3에서 장비 현지 시각을 확인한다: `date` | | 출력 시각이 스텝 3 타임존의 현지 시각인지 확인한다 |
| 5 | 터미널 3에서 download 창은 현재 시각이 포함되고 1시간 안에 끝나도록, execution 창은 현재 시각 밖으로 바꾼다 (예: 현재 14:10이면 download 13:00~15:00, execution 17:00~18:00): `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0714 -t 'emsp/db_manager/sqa_tester/req/update_records' -m '{"db":"edge_storage.db","table":"system_setting","records":[{"key":"auto_fw_update_download_start_time","value":"13:00"},{"key":"auto_fw_update_download_end_time","value":"15:00"},{"key":"auto_fw_update_execution_start_time","value":"17:00"},{"key":"auto_fw_update_execution_end_time","value":"18:00"}]}'` | | |
| 6 | PC 브라우저에서 Azure IoT Hub 포털의 Device Update로 이동해 다운로드가 5분 이상 걸리는 크기의 Auto Update 배포를 이 장비 그룹에 시작한다 | | 터미널 1에 다운로드 시작 로그가 출력되는지 확인한다 |
| 7 | [확인 필요] 다운로드 중에 장비 타임존을 현지 시각이 download 창 밖이 되는 타임존으로 바꾼다 (예: America/Los_Angeles → America/New_York, +3시간. SRS에 변경 방법 없음) | | 터미널 1에 타임존 불일치 대기(`clock_or_timezone_not_ready`) 로그 뒤, 새 타임존 기준 창 밖 일시정지(`paused_out_of_window`) 로그가 출력되는지 확인한다 |
| 8 | 터미널 3에서 다운로드 상태를 조회한다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0714 -t 'emsp/update_monitor/sqa_tester/req/get_firmware_download_status' -m '{}'` | | 터미널 2의 응답 상태가 `paused_out_of_window`이고 `failed`가 아닌지 확인한다 |
| 9 | Azure 포털에서 이 배포를 취소한다 | | |
| 10 | [확인 필요] 장비 타임존을 스텝 3에서 기록한 값으로 되돌린다 (SRS에 변경 방법 없음) | | |
| 11 | 터미널 3에서 창 값을 스텝 3에서 기록한 값으로 되돌린다 (키가 없었으면 기본값 02:00~05:30 / 02:00~07:00): `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0714 -t 'emsp/db_manager/sqa_tester/req/update_records' -m '{"db":"edge_storage.db","table":"system_setting","records":[{"key":"auto_fw_update_download_start_time","value":"02:00"},{"key":"auto_fw_update_download_end_time","value":"05:30"},{"key":"auto_fw_update_execution_start_time","value":"02:00"},{"key":"auto_fw_update_execution_end_time","value":"07:00"}]}'` | | |

## SRS 보강 요청

| TC | 규칙 | 부족한 내용 | 필요한 보강 |
|---|---|---|---|
| | 대전제, 6 | 요구사항 ID(`REQ-SID0714-nn`), 검증 방법 표(시험 조건 / 확인 수단 / 수용 기준), 검증 방법 예시(명령어)가 없음. SRS 안 TC-SID0714-* 절차에도 명령어가 없음 | REQ ID와 검증 방법 예시 명령어 추가 |
| | 6-1 | 창 값(`auto_fw_update_*` system_setting)을 시험자가 바꾸는 방법이 없음 (Web HMI 없음, Cloud 미지원). TC는 `db_manager` `update_records`로 바꿈 | 이 방법으로 UM이 변경을 감지하는지 확인, 또는 공식 변경 방법 명시 |
| | 6 | Auto 배포(`auto_schedule` 표식, source `adu_script_*`)를 Azure 포털에서 만드는 방법과 시험용 패키지(다운로드가 수 분 걸리는 크기)가 없음 | Auto 배포 준비 절차 |
| | 6 | `get_firmware_download_status` 응답 필드 이름(상태·`session_id`·`downloaded_bytes`·`failure_class`)과 update_monitor 로그 문구(대기·일시정지·재개·설치 시작)가 없음 | 응답 예시와 로그 문구 |
| 2 | 6 | GT-03 수용 기준 "152 soak A 38회"가 개발 환경 기준이라 시험자가 판단할 수 없음 | 시험자용 수용 기준 (예: 일시정지·재개 1회) |
| 4 | 6 | Push(`batch_update_request`) 업데이트를 시험자가 보내는 방법이 없음 | Push 업데이트 실행 방법 |
| 5 | 6 | 장비 타임존(`timezone`)을 바꾸는 방법과 DB 키 위치가 없음 | 타임존 변경 방법 (Web HMI 경로 또는 명령어) |
