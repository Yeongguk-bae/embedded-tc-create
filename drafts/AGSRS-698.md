# AGSRS-698 Auto Attempt Lifecycle, Cancel, Result Codes and Targeted Downgrade Re-evaluation

| 항목 | 값 |
|---|---|
| SRS | AGSRS-698 [SRS][SID0714] Auto Attempt Lifecycle, Cancel, Result Codes and Targeted Downgrade Re-evaluation |
| Epic | AGSRS-695 [SysRS][SID0714] Scheduled Auto Update Window & Auto Update Flag |
| Feature | AGSRS-149 [SID0700] Software Update Lifecycle, Recovery & Audit Management |
| Test Case 필드 | Required |
| 기존 연결 TC | 없음 |
| 상태 | 검토 중 |

> 조작 방식: AGSRS-696과 같다. 창 값은 `db_manager` `update_records`(G2T-2884), Auto 배포는 Azure IoT Hub 포털 Device Update(G2T-2331), UM 상태·로그·IPC(`start_firmware_download` 등)는 G2T-2432를 따른다 (6-1 근거 1·4).
> Happy case만 작성한다: SRS의 TC-SID0714-AT-01(대기 상한 72시간, 시험 빌드 필요), AT-02(UM 무응답), AT-04(손상 sidecar), sidecar 쓰기 실패, 시도 만료(72시간 + 30분 대기)는 비정상 상황이거나 실물 장비에서 시간을 맞출 수 없어 제외한다. R11 UM 조합은 AGSRS-695 회귀 항목이라 제외한다.

## TC 1

| 항목 | 값 |
|---|---|
| 제목 | [AC GEN2][Software Update Lifecycle, Recovery & Audit Management][Scheduled Auto Update Window & Auto Update Flag] Auto 세션 다운로드 취소 확인 |
| 검증 REQ | 취소 (TC-SID0714-AT-03 취소 부분) |
| Level1 Category | Software Update Lifecycle, Recovery & Audit Management |
| Gen2 Project | ALL |
| Priority | Medium |
| Priority 근거 | 취소가 안 되면 대기 중인 Auto 업데이트를 멈출 수 없지만 Flag OFF로 대신 막을 수 있음 (주요 기능 아닌 일반 기능 오류) |
| G2T | G2T-2925 |

| # | Action | Data | Expected Result |
|---|---|---|---|
| 1 | 터미널 1을 열고 장비에 SSH로 접속해 update_monitor 로그를 띄운다: `tail -f /edge/log/update_monitor/update_monitor.log` | | |
| 2 | 터미널 2를 열고 장비에 SSH로 접속해 응답을 구독한다: `mosquitto_sub -h localhost -V mqttv5 -F '%U %t %p' -t 'emsp/sqa_tester/+/res/#'` | | |
| 3 | 터미널 3을 열고 장비에 SSH로 접속해 현재 Auto Update 설정 값을 조회한다: `docker exec -it ac_system_gen2 sqlite3 /edge/db/edge_storage.db "SELECT key,value FROM system_setting WHERE key LIKE 'auto_fw_update%';"` | | 출력된 키와 값을 기록하고, `auto_fw_update_flag`가 없거나 `true`인지 확인한다 |
| 4 | 터미널 3에서 장비 현지 시각을 확인한다: `date` | | 출력 시각이 사이트 현지 시각인지 확인한다 |
| 5 | 터미널 3에서 download 창은 현재 시각이 포함되도록, execution 창은 현재 시각 밖으로 바꾼다 (예: 현재 14:10이면 download 13:00~16:00, execution 17:00~18:00): `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0714 -t 'emsp/db_manager/sqa_tester/req/update_records' -m '{"db":"edge_storage.db","table":"system_setting","records":[{"key":"auto_fw_update_download_start_time","value":"13:00"},{"key":"auto_fw_update_download_end_time","value":"16:00"},{"key":"auto_fw_update_execution_start_time","value":"17:00"},{"key":"auto_fw_update_execution_end_time","value":"18:00"}]}'` | | |
| 6 | PC 브라우저에서 Azure IoT Hub 포털의 Device Update로 이동해 다운로드가 5분 이상 걸리는 크기의 Auto Update 배포를 이 장비 그룹에 시작한다 | | 터미널 1에 다운로드 시작 로그가 출력되는지 확인한다 |
| 7 | 터미널 3에서 download 창을 현재 시각 밖으로 바꿔 다운로드를 일시정지한다 (예: 16:00~17:00): `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0714 -t 'emsp/db_manager/sqa_tester/req/update_records' -m '{"db":"edge_storage.db","table":"system_setting","records":[{"key":"auto_fw_update_download_start_time","value":"16:00"},{"key":"auto_fw_update_download_end_time","value":"17:00"}]}'` | | 터미널 1에 `paused_out_of_window` 일시정지 로그가 출력되는지 확인한다 |
| 8 | 터미널 3에서 다운로드 상태를 조회한다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0714 -t 'emsp/update_monitor/sqa_tester/req/get_firmware_download_status' -m '{}'` | | 터미널 2의 응답 상태가 `paused_out_of_window`인지 확인하고 `session_id`를 기록한다 |
| 9 | [확인 필요] 터미널 3에서 스텝 8의 Auto 세션 다운로드를 취소한다 (payload는 SRS에 없음): `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0714 -t 'emsp/update_monitor/sqa_tester/req/cancel_firmware_download' -m '{"session_id":"<스텝 8 session_id>"}'` | | 터미널 2에 취소 성공 응답이 출력되고, 터미널 1에 `auto attempt cancelled` 로그가 출력되는지 확인한다 |
| 10 | 터미널 3에서 다운로드 상태를 조회한다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0714 -t 'emsp/update_monitor/sqa_tester/req/get_firmware_download_status' -m '{}'` | | 응답에서 스텝 8 세션이 `failed`(`auto attempt cancelled`)인지 확인한다 |
| 11 | [확인 필요] 터미널 3에서 수동 다운로드 세션을 시작한다 (manifest 준비 방법은 SRS에 없음): `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0714 -t 'emsp/update_monitor/sqa_tester/req/start_firmware_download' -m '{"session_id":"sqa-manual-0714","manifest_path":"<manifest.json>"}'` | | 터미널 1에 수동 세션 다운로드 시작 로그가 출력되는지 확인한다 |
| 12 | 터미널 3에서 수동 세션 다운로드 취소를 요청한다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0714 -t 'emsp/update_monitor/sqa_tester/req/cancel_firmware_download' -m '{"session_id":"sqa-manual-0714"}'` | | 터미널 2에 `not_auto_scoped` 응답이 출력되는지 확인한다 |
| 13 | 터미널 3에서 다운로드 상태를 조회한다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0714 -t 'emsp/update_monitor/sqa_tester/req/get_firmware_download_status' -m '{}'` | | 응답에서 `sqa-manual-0714` 세션이 취소되지 않고 다운로드를 계속하는지 확인한다 |
| 14 | 터미널 3에서 download·execution 창을 현재 시각이 포함되도록 바꾼다 (예: 13:00~16:00): `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0714 -t 'emsp/db_manager/sqa_tester/req/update_records' -m '{"db":"edge_storage.db","table":"system_setting","records":[{"key":"auto_fw_update_download_start_time","value":"13:00"},{"key":"auto_fw_update_download_end_time","value":"16:00"},{"key":"auto_fw_update_execution_start_time","value":"13:00"},{"key":"auto_fw_update_execution_end_time","value":"16:00"}]}'` | | |
| 15 | Azure 포털에서 현재와 다른 버전의 Auto Update 배포를 이 장비 그룹에 시작하고 설치가 시작될 때까지 기다린다 | | 터미널 1에 설치 시작 로그가 출력되는지 확인한다 |
| 16 | 설치가 진행 중일 때 터미널 3에서 다운로드 상태를 조회한다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0714 -t 'emsp/update_monitor/sqa_tester/req/get_firmware_download_status' -m '{}'` | | 터미널 2의 응답에서 설치 중인 세션의 `session_id`를 기록한다 |
| 17 | [확인 필요] 터미널 3에서 설치 중인 세션의 취소를 요청한다 (payload는 SRS에 없음): `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0714 -t 'emsp/update_monitor/sqa_tester/req/cancel_firmware_download' -m '{"session_id":"<스텝 16 session_id>"}'` | | 터미널 2에 `rejected` / `install_in_progress` 응답이 출력되고, 터미널 1에서 설치가 계속되는지 확인한다 |
| 18 | 설치와 재부팅이 끝날 때까지 기다린 뒤 Azure 포털 배포 상태에서 이 장비의 결과를 확인한다 | | 결과 코드가 600(설치 완료)인지 확인한다 |
| 19 | 터미널 3을 다시 열고 장비에 SSH로 접속해 창 값을 스텝 3에서 기록한 값으로 되돌린다 (키가 없었으면 기본값 02:00~05:30 / 02:00~07:00): `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0714 -t 'emsp/db_manager/sqa_tester/req/update_records' -m '{"db":"edge_storage.db","table":"system_setting","records":[{"key":"auto_fw_update_download_start_time","value":"02:00"},{"key":"auto_fw_update_download_end_time","value":"05:30"},{"key":"auto_fw_update_execution_start_time","value":"02:00"},{"key":"auto_fw_update_execution_end_time","value":"07:00"}]}'` | | |

## TC 2

| 항목 | 값 |
|---|---|
| 제목 | [AC GEN2][Software Update Lifecycle, Recovery & Audit Management][Scheduled Auto Update Window & Auto Update Flag] Auto 시도 결과 코드 확인 |
| 검증 REQ | 결과 코드, 취소(ADU cancel 800) |
| Level1 Category | Software Update Lifecycle, Recovery & Audit Management |
| Gen2 Project | ALL |
| Priority | Medium |
| Priority 근거 | 결과 코드가 틀리면 Azure 포털에서 업데이트 결과를 잘못 판단하지만 업데이트 동작 자체에는 영향 없음 (주요 기능 아닌 일반 기능 오류) |
| G2T | G2T-2926 |

| # | Action | Data | Expected Result |
|---|---|---|---|
| 1 | 터미널 1을 열고 장비에 SSH로 접속해 update_monitor 로그를 띄운다: `tail -f /edge/log/update_monitor/update_monitor.log` | | |
| 2 | 터미널 2를 열고 장비에 SSH로 접속해 현재 Auto Update 설정 값을 조회한다: `docker exec -it ac_system_gen2 sqlite3 /edge/db/edge_storage.db "SELECT key,value FROM system_setting WHERE key LIKE 'auto_fw_update%';"` | | 출력된 키와 값을 기록하고, `auto_fw_update_flag`가 없거나 `true`인지 확인한다 |
| 3 | 터미널 2에서 장비 현지 시각을 확인한다: `date` | | 출력 시각이 사이트 현지 시각인지 확인한다 |
| 4 | 터미널 2에서 download·execution 창을 현재 시각이 포함되도록 바꾼다 (예: 현재 14:10이면 13:00~16:00): `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0714 -t 'emsp/db_manager/sqa_tester/req/update_records' -m '{"db":"edge_storage.db","table":"system_setting","records":[{"key":"auto_fw_update_download_start_time","value":"13:00"},{"key":"auto_fw_update_download_end_time","value":"16:00"},{"key":"auto_fw_update_execution_start_time","value":"13:00"},{"key":"auto_fw_update_execution_end_time","value":"16:00"}]}'` | | |
| 5 | PC 브라우저에서 Web HMI에 로그인해 `Device Versions` 화면에서 현재 EMS 버전을 확인한다 | | 현재 버전을 기록한다 |
| 6 | PC 브라우저에서 Azure IoT Hub 포털의 Device Update로 이동해 현재와 다른 버전의 Auto Update 배포를 이 장비 그룹에 시작한다 | | 터미널 1에 다운로드·설치 시작 로그가 출력되는지 확인한다 |
| 7 | 설치와 재부팅이 끝날 때까지 기다린 뒤 Azure 포털 배포 상태에서 이 장비의 결과를 확인한다 | | 결과 코드가 600(설치 완료)이고, Web HMI `Device Versions`의 EMS 버전이 배포한 버전으로 바뀌었는지 확인한다 |
| 8 | Azure 포털에서 같은 배포를 다시 시작(Retry)한다 | | |
| 9 | 배포가 끝날 때까지 기다린 뒤 Azure 포털 배포 상태에서 이 장비의 결과를 확인한다 | | 결과 코드가 603 또는 900(이미 적용)이고, 다시 설치하지 않았는지(재부팅 없음) 확인한다 |
| 10 | 터미널 2를 다시 열고 장비에 SSH로 접속해 download·execution 창을 현재 시각 밖으로 바꾼다 (예: 16:00~17:00): `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0714 -t 'emsp/db_manager/sqa_tester/req/update_records' -m '{"db":"edge_storage.db","table":"system_setting","records":[{"key":"auto_fw_update_download_start_time","value":"16:00"},{"key":"auto_fw_update_download_end_time","value":"17:00"},{"key":"auto_fw_update_execution_start_time","value":"16:00"},{"key":"auto_fw_update_execution_end_time","value":"17:00"}]}'` | | |
| 11 | Azure 포털에서 다른 버전의 Auto Update 배포를 이 장비 그룹에 시작한다 | | 터미널 1에 창 밖 대기 로그가 출력되는지 확인한다 |
| 12 | Azure 포털에서 이 배포를 취소한다 | | 터미널 1에 ADU cancel 처리 로그가 출력되는지 확인한다 |
| 13 | 배포가 끝날 때까지 기다린 뒤 Azure 포털 배포 상태에서 이 장비의 결과를 확인한다 | | 결과 코드가 800(ADU cancel)인지 확인한다 |
| 14 | 터미널 2에서 창 값을 스텝 2에서 기록한 값으로 되돌린다 (키가 없었으면 기본값 02:00~05:30 / 02:00~07:00): `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0714 -t 'emsp/db_manager/sqa_tester/req/update_records' -m '{"db":"edge_storage.db","table":"system_setting","records":[{"key":"auto_fw_update_download_start_time","value":"02:00"},{"key":"auto_fw_update_download_end_time","value":"05:30"},{"key":"auto_fw_update_execution_start_time","value":"02:00"},{"key":"auto_fw_update_execution_end_time","value":"07:00"}]}'` | | |

## TC 3

| 항목 | 값 |
|---|---|
| 제목 | [AC GEN2][Software Update Lifecycle, Recovery & Audit Management][Scheduled Auto Update Window & Auto Update Flag] Targeted 설치 후 Auto 재평가 확인 |
| 검증 REQ | Targeted Downgrade 재평가 신호 (TC-SID0714-TD-01) |
| Level1 Category | Software Update Lifecycle, Recovery & Audit Management |
| Gen2 Project | ALL |
| Priority | Medium |
| Priority 근거 | 재평가가 안 되면 Targeted로 낮춘 장비가 같은 Auto 버전을 다시 받지 못하지만 Push·Targeted로 올릴 수 있음 (제한된 상황에서만 영향) |
| G2T | G2T-2927 |

| # | Action | Data | Expected Result |
|---|---|---|---|
| 1 | 터미널 1을 열고 장비에 SSH로 접속해 update_monitor 로그를 띄운다: `tail -f /edge/log/update_monitor/update_monitor.log` | | |
| 2 | 터미널 2를 열고 장비에 SSH로 접속해 응답을 구독한다: `mosquitto_sub -h localhost -V mqttv5 -F '%U %t %p' -t 'emsp/sqa_tester/+/res/#'` | | |
| 3 | 터미널 3을 열고 장비에 SSH로 접속해 현재 Auto Update 설정 값을 조회한다: `docker exec -it ac_system_gen2 sqlite3 /edge/db/edge_storage.db "SELECT key,value FROM system_setting WHERE key LIKE 'auto_fw_update%';"` | | 출력된 키와 값을 기록하고, `auto_fw_update_flag`가 없거나 `true`인지 확인한다 |
| 4 | 터미널 3에서 장비 현지 시각을 확인한다: `date` | | 출력 시각이 사이트 현지 시각인지 확인한다 |
| 5 | 터미널 3에서 download·execution 창을 현재 시각이 포함되도록 바꾼다 (예: 현재 14:10이면 13:00~16:00): `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0714 -t 'emsp/db_manager/sqa_tester/req/update_records' -m '{"db":"edge_storage.db","table":"system_setting","records":[{"key":"auto_fw_update_download_start_time","value":"13:00"},{"key":"auto_fw_update_download_end_time","value":"16:00"},{"key":"auto_fw_update_execution_start_time","value":"13:00"},{"key":"auto_fw_update_execution_end_time","value":"16:00"}]}'` | | |
| 6 | PC 브라우저에서 Azure IoT Hub 포털의 Device Update로 이동해 새 버전(V2)의 Auto Update 배포를 이 장비 그룹에 시작하고 설치와 재부팅이 끝날 때까지 기다린다 | | Azure 포털 결과 코드가 600이고, Web HMI `Device Versions`의 EMS 버전이 V2인지 확인한다 |
| 7 | [확인 필요] 이 장비에 이전 버전(V1)을 Targeted 업데이트로 설치하고 재부팅이 끝날 때까지 기다린다 (SRS에 실행 방법 없음) | | Web HMI `Device Versions`의 EMS 버전이 V1인지 확인한다 |
| 8 | 재부팅으로 끊긴 터미널 1·2를 다시 연다. 터미널 1은 장비에 SSH로 접속해 update_monitor 로그를 띄운다: `tail -f /edge/log/update_monitor/update_monitor.log` | | |
| 9 | 터미널 2를 열고 장비에 SSH로 접속해 응답을 구독한다: `mosquitto_sub -h localhost -V mqttv5 -F '%U %t %p' -t 'emsp/sqa_tester/+/res/#'` | | |
| 10 | 터미널 3을 열고 장비에 SSH로 접속해 Auto Update 일정을 조회한다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0714 -t 'emsp/update_monitor/sqa_tester/req/get_auto_update_schedule' -m '{}'` | | 터미널 2의 응답에 `last_nonauto_install_ms`가 있고, 값이 스텝 7 설치 완료 시각(epoch ms)인지 확인한다 |
| 11 | Azure 포털에서 스텝 6의 V2 Auto Update 배포를 다시 시작(Retry)한다 | | [확인 필요] Auto 적용 마커 무효화 로그가 출력되고(로그 위치·문구는 SRS에 없음), 다운로드·설치가 다시 시작되는지 확인한다 |
| 12 | 설치와 재부팅이 끝날 때까지 기다린 뒤 Azure 포털 배포 상태에서 이 장비의 결과를 확인한다 | | 결과 코드가 600이고 603·900(이미 적용으로 건너뜀)이 아닌지 확인한다 |
| 13 | Web HMI `Device Versions` 화면에서 EMS 버전을 확인한다 | | EMS 버전이 V2로 다시 설치되었는지 확인한다 |
| 14 | 터미널 3을 다시 열고 장비에 SSH로 접속해 창 값을 스텝 3에서 기록한 값으로 되돌린다 (키가 없었으면 기본값 02:00~05:30 / 02:00~07:00): `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0714 -t 'emsp/db_manager/sqa_tester/req/update_records' -m '{"db":"edge_storage.db","table":"system_setting","records":[{"key":"auto_fw_update_download_start_time","value":"02:00"},{"key":"auto_fw_update_download_end_time","value":"05:30"},{"key":"auto_fw_update_execution_start_time","value":"02:00"},{"key":"auto_fw_update_execution_end_time","value":"07:00"}]}'` | | |

## SRS 보강 요청

| TC | 규칙 | 부족한 내용 | 필요한 보강 |
|---|---|---|---|
| | 대전제, 6 | 요구사항 ID(`REQ-SID0714-nn`), 검증 방법 표(시험 조건 / 확인 수단 / 수용 기준), 검증 방법 예시(명령어)가 없음. SRS 안 TC-SID0714-* 절차에도 명령어가 없음 | REQ ID와 검증 방법 예시 명령어 추가 |
| | 6-1 | 창 값(`auto_fw_update_*` system_setting)을 시험자가 바꾸는 방법이 없음 (Web HMI 없음, Cloud 미지원). TC는 `db_manager` `update_records`로 바꿈 | 이 방법으로 UM이 변경을 감지하는지 확인, 또는 공식 변경 방법 명시 |
| | 6 | Auto 배포(`auto_schedule` 표식, source `adu_script_*`)를 Azure 포털에서 만드는 방법과 시험용 패키지·버전(V1·V2)이 없음. 결과 코드(600·603·900·800, `0 / 0x3201000x`)를 확인하는 위치(Azure 포털 resultCode·extendedResultCode 여부)가 없음 | Auto 배포 준비 절차와 결과 코드 확인 위치 |
| 1 | 6 | `cancel_firmware_download` 요청 payload·응답 형식, 수동 세션(`start_firmware_download`) 시작에 필요한 manifest 준비 방법이 없음 | 요청·응답 예시와 수동 세션 준비 방법 |
| 1 | 6 | 시도 만료(`accepted + max_total_seconds + 30분`)와 대기 상한(AT-01)은 72시간 이상 걸리거나 시험 빌드가 필요해 실물 장비에서 시험할 수 없음 | 설정으로 상한을 줄이는 방법 등 실물 시험 방법 |
| 3 | 6 | Targeted 업데이트를 시험자가 실행하는 방법과, Auto 적용 마커 무효화 로그의 위치·문구(R12 스크립트 로그)가 없음 | Targeted 실행 방법과 확인할 로그 |
