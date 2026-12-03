# AGSRS-344 Energy Settings Query and Update

| 항목 | 값 |
|---|---|
| SRS | AGSRS-344 [SRS][SID0601] Energy Settings Query and Update |
| Epic | AGSRS-341 [SysRS][SID0601] Energy Policy Operation |
| Feature | AGSRS-121 [SID0600]Energy Control |
| Test Case 필드 | Required |
| 기존 연결 TC | G2T-2793 (사용자 결정으로 중복 허용, 검토용 신규 TC 작성) |
| 상태 | 업로드 완료 |

> 사람이 직접 시험하는 흐름: 터미널 1 로그, 터미널 2 응답 구독, 터미널 3 명령·DB 조회. 설정 변경은 Web HMI(`docs/ui-paths.md`)와 `mosquitto_pub`(SRS 검증 방법 예시)로 각각 수행한다. 클라우드 `changeOperationMode`는 모바일 앱/Fleet Manager 조작 경로 근거가 없어 `[확인 필요]`.
> Happy case만 작성 (REQ-03 rejected_keys, REQ-04 대상 키 없음, REQ-05 형식 오류, REQ-07 정책 로드 전 조회, 범위 밖 값, 강제 충·방전 중 예외는 제외).

## TC 1

| 항목 | 값 |
|---|---|
| 제목 | [AC GEN2][Energy Control][Energy Policy Operation] Energy Settings Query and Update |
| 검증 REQ | REQ-SID0601-01, 02, 06, 08, 09, 10 |
| Level1 Category | Energy Control |
| Gen2 Project | ALL |
| Priority | High |
| Priority 근거 | 설정 변경·조회가 안 되면 WebHMI·클라우드 에너지 설정 전체가 영향받는 주요 기능 오류, 우회 경로 제한적 |
| G2T | G2T-2860 |

| # | Action | Data | Expected Result |
|---|---|---|---|
| 1 | 터미널 1을 열고 장비에 SSH로 접속해 energy_dispatcher 로그를 띄운다: `journalctl -b -f --no-pager \| grep -a '\[ED\]'` | | |
| 2 | 터미널 2를 열고 장비에 SSH로 접속해 응답을 구독한다: `mosquitto_sub -h localhost -V mqttv5 -F '%U %t %p' -t 'emsp/sqa_tester/+/res/#'` | | |
| 3 | PC 브라우저에서 Web HMI에 로그인해 Battery 충방전 limit를 제한한다 (계통 수입·수출 5000 W 이내) | | |
| 4 | Web HMI `Configuration > Basic power control > Power Control` 화면에서 `EMS Energy Policy`를 MANUAL_CHARGE로 바꾸고 `Apply Changes`를 누른다 | | 터미널 1에 `Update energy settings` 요청·적용 결과 로그가 남는지 확인한다 |
| 5 | 터미널 3을 열고 장비에 SSH로 접속해 DB 값을 확인한다: `docker exec -it ac_system_gen2 sqlite3 /edge/db/edge_storage.db "SELECT key,value FROM system_setting WHERE key IN ('EMS_Energy_Policy','Grid_Ex_P_Limit');"` | | `EMS_Energy_Policy` 값이 3(MANUAL_CHARGE)인지 확인한다 |
| 6 | 터미널 3에서 문자열 값과 숫자 값을 섞어 설정을 변경한다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-1001 -t 'emsp/energy_dispatcher/sqa_tester/req/update_energy_settings' -m '{"records":[{"key":"EMS_Energy_Policy","value":"1"},{"key":"Grid_Ex_P_Limit","value":5000}]}'` | | 터미널 2에 `NONE`과 `processed_keys`(`EMS_Energy_Policy`, `Grid_Ex_P_Limit`) 응답이 출력되고, 터미널 1에 `Update energy settings`, `set_energy_policy in EnergyDataStore: 1` 로그가 출력되는지 확인한다 |
| 7 | 터미널 3에서 DB 값을 확인한다: `docker exec -it ac_system_gen2 sqlite3 /edge/db/edge_storage.db "SELECT key,value FROM system_setting WHERE key IN ('EMS_Energy_Policy','Grid_Ex_P_Limit');"` | | `EMS_Energy_Policy`가 1, `Grid_Ex_P_Limit`가 5000으로 저장되었는지 확인한다 |
| 8 | 터미널 3에서 정책을 숫자 값으로 변경한다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-1006 -t 'emsp/energy_dispatcher/sqa_tester/req/update_energy_settings' -m '{"records":[{"key":"EMS_Energy_Policy","value":3}]}'` | | 터미널 2에 `NONE` 응답이 출력되는지 확인한다 |
| 9 | 터미널 3에서 DB 값을 확인한다: `docker exec -it ac_system_gen2 sqlite3 /edge/db/edge_storage.db "SELECT key,value FROM system_setting WHERE key IN ('EMS_Energy_Policy','Grid_Ex_P_Limit');"` | | `EMS_Energy_Policy`가 3으로 저장되었는지 확인한다 |
| 10 | 터미널 3에서 설정을 조회한다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-1004 -t 'emsp/energy_dispatcher/sqa_tester/req/get_energy_settings' -m '{"keys":["EMS_Energy_Policy","ESS_Operating_Mode"]}'` | | 터미널 2에 `sqa-1004` 응답이 출력되고, 응답의 `EMS_Energy_Policy`, `ESS_Operating_Mode` 값이 DB 값과 같은지 확인한다 |
| 11 | 터미널 3에서 DB 값을 확인한다: `docker exec -it ac_system_gen2 sqlite3 /edge/db/edge_storage.db "SELECT key,value FROM system_setting WHERE key IN ('EMS_Energy_Policy','ESS_Operating_Mode');"` | | 10번 응답 값과 같은지 확인한다 |
| 12 | Web HMI에서 `Configuration > Basic power control > Power Control` 화면을 새로고침한다 | | `EMS Energy Policy`가 11번 DB 값(MANUAL_CHARGE)과 같게 표시되는지 확인한다 |
| 13 | 터미널 3에서 DB를 직접 변경한다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-1005 -t 'emsp/db_manager/sqa_tester/req/update_records' -m '{"db":"edge_storage.db","table":"system_setting","records":[{"key":"EMS_Energy_Policy","value":"1"}]}'` | | 터미널 1에 `Energy Policy changed, refreshing energy control mode` 로그가 출력되고, Web HMI·MQTT 변경 때와 같은 방식으로 운전에 반영되는지 확인한다 |
| 14 | [확인 필요] 모바일 앱 또는 Fleet Manager에서 운전 모드를 변경한다 (`changeOperationMode`, 조작 경로 없음) | | [확인 필요] `MPU_Operation_CMD`, `Engineer_Control_Mode` 등이 변경한 값으로 바뀌고 터미널 1에 요청·결과 로그가 남는지 확인한다 |

## SRS 보강 요청

| TC | 규칙 | 부족한 내용 | 필요한 보강 |
|---|---|---|---|
| 1 | 6 | REQ-10·08 모바일 앱 / Fleet Manager에서 `changeOperationMode`(운전 모드 변경)를 하는 화면 경로가 없음 | 모바일 앱·Fleet Manager 조작 경로와 모드별 기대 DB 값 |
| 1 | 6 | REQ-08 '세 경우 운전 결과가 같음'을 비교하는 기준(어떤 운전 결과를 어떻게 확인하는지)이 없음 | 비교할 운전 결과(로그·MQTT·DB)와 기대 값 |
| 1 | 6 | REQ-09 요청·적용 결과 로그 문구가 `Update energy settings` 외 없음 (Web HMI 변경 시 로그 문구 포함) | 요청·결과 로그 문구 |
| 1 | 6 | REQ-06 `get_energy_settings` 전체(26개 키) 조회 응답 확인 예시가 없음 | 전체 조회 요청·기대 응답 예시 |
| 1 | 6 | REQ-02 숫자 값 예시가 `Grid_Ex_P_Limit` 하나뿐이고 키별 허용 범위(register map)가 SRS에 없음 | 키별 허용 최소·최대값 표 |

## 기존 TC 비교

- 기존 TC: G2T-2793 (사람 작성, 11스텝, 폴더 `/Gen2 - Embedded/Energy Control/Energy Dispatcher`, 중분류가 SRS Epic과 다름)

| # | 차이 | 내 TC | 기존 TC | 판단 |
|---|---|---|---|---|
| 1 | 중분류 | `Energy Policy Operation` (SRS Epic 기준) | `Energy Dispatcher` | 내 TC (규칙 2) |
| 2 | 명령·확인 | SRS 예시 명령·DB 조회를 스텝에 그대로 | SRS 표를 그대로 옮김, 명령 없음 | 내 TC (처음 보는 사람도 수행) |
| 3 | REQ-03·04·05·07·예외 | 제외 (Happy case만) | 있음 | 규칙 9 |
| 4 | REQ-10 클라우드 | `[확인 필요]` | 있음, 경로 없음 | 둘 다 미정 (보강 요청) |
