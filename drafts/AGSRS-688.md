# AGSRS-688 Source Data Collection

| 항목 | 값 |
|---|---|
| SRS | AGSRS-688 [SRS][SID1008] Source Data Collection |
| Epic | AGSRS-219 [SysRS][SID1008] Telemetry foundation |
| Feature | AGSRS-214 [SID1000]Unified Edge Platform |
| Test Case 필드 | Required |
| 기존 연결 TC | G2T-2728 |
| 상태 | 검토 중 |

> 기존 TC(G2T-2728)가 있으나 사용자 결정으로 검토용 신규 TC를 별도 작성한다 (중복 허용). 기존 TC는 SRS 문구를 그대로 옮긴 형태라 복사하지 않았다.
> 사람이 직접 시험하는 흐름: 터미널 1 로그, 터미널 2 보고 구독, 터미널 3 주입. 조작 근거는 SRS 검증 방법 예시(`mosquitto_pub`, MQTT 구독, 로그)뿐이다 (Web HMI 화면 근거 없음).

## TC 1

| 항목 | 값 |
|---|---|
| 제목 | [AC GEN2][Unified Edge Platform][Telemetry foundation] Source Data Collection |
| 검증 REQ | REQ-SID1008-08 ~ REQ-SID1008-15 |
| Level1 Category | Unified Edge Platform |
| Gen2 Project | ALL |
| Priority | High |
| Priority 근거 | 입력 측정값·DB 값 처리가 틀리면 보고 값 전체가 부정확해지는 주요 기능 오류, 에너지 제어에는 영향 없으나 우회 불가 |
| G2T | G2T-2873 |

| # | Action | Data | Expected Result |
|---|---|---|---|
| 1 | 터미널 1을 열고 장비에 SSH로 접속한다 | | |
| 2 | energy_monitor 로그를 띄운다: `journalctl -b -f --no-pager \| grep -a '\[ET\]'` | | |
| 3 | 터미널 2를 열고 장비에 SSH로 접속한다 | | |
| 4 | 보고 메시지를 구독한다: `mosquitto_sub -h localhost -V mqttv5 -F '%U %p' -t 'emsp/+/energy_monitor/req/send_d2c_message'` | | |
| 5 | 터미널 3을 열고 장비에 SSH로 접속한다 | | |
| 6 | 숫자가 아닌 값(`"abc"`)을 주입한다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -t 'emsp/energy_monitor/sqa_tester/noti/telemetry' -m '[{"metricPath":"qcells_mcu/read/PMU_Monitoring_Data_01/Grid_Active_Power","value":"abc","periodMs":1000}]'` | | 터미널 2의 다음 보고에서 해당 지표가 0 기준으로 계산되는지 확인한다 |
| 7 | 배열이 아닌 메시지를 주입한다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -t 'emsp/energy_monitor/sqa_tester/noti/telemetry' -m '{"metricPath":"x","value":1}'` | | 터미널 1에 `Invalid telemetry message format - expected array of metrics` 오류 로그가 출력되는지 확인한다 |
| 8 | DB 지표를 변경한다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-7001 -t 'emsp/db_manager/sqa_tester/req/update_records' -m '{"db":"edge_storage.db","table":"persistent_state","records":[{"key":"EnergyControl_Status","value":"12"}]}'` | | 터미널 2의 다음 보고에서 `energyControl` 값이 변경되는지 확인한다 |
| 9 | [확인 필요] 지표에 없는 경로를 `[{"metricPath":..,"value":..}]` 배열 형태로 주입한다 (명령 SRS에 없음) | | [확인 필요] 터미널 2의 보고 내용이 달라지지 않는지 확인한다 |
| 10 | [확인 필요] `periodMs` 없이 측정값을 주입한다 (명령·확인 대상 지표 SRS에 없음) | | [확인 필요] 에너지 적분 결과가 `periodMs` 1000으로 계산한 값과 같은지 확인한다 |
| 11 | [확인 필요] `qcells_mpu/other_data/...` 지표를 넣은 configuration을 배포한다 (배포 방법 SRS에 없음) | | [확인 필요] 터미널 1에 `Unsupported DB-backed groupId` 경고 로그가 출력되는지 확인한다 |
| 12 | [확인 필요] 장비에서 장치 연결을 분리한다 (분리 방법·보관 기간 SRS에 없음) | | [확인 필요] 보관 기간이 지나면 해당 값이 터미널 2의 보고 계산에 쓰이지 않는지 확인한다 |
| 13 | [확인 필요] energy_monitor를 재기동하고 configuration 수신 전에 실측 telemetry가 들어오는지 본다 (재기동 절차 SRS에 없음) | | [확인 필요] 터미널 1에 `Configuration not loaded yet, skipping telemetry` 경고 로그가 출력되는지 확인한다 |
| 14 | 터미널 1, 2에서 `Ctrl+C`로 로그·구독을 종료한다 | | |

## SRS 보강 요청

| TC | 규칙 | 부족한 내용 | 필요한 보강 |
|---|---|---|---|
| 1 | 6 | REQ-08 지표에 없는 경로 주입 명령이 검증 방법 예시에 없음 (예시의 `x` 경로는 배열이 아닌 REQ-11용) | 배열 형태의 미사용 경로 주입 명령 예시 |
| 1 | 6 | REQ-09·10 주입한 `Grid_Active_Power`가 어느 보고 지표(`rid`)로 나오는지와 `null` 주입 명령, `periodMs` 없는 주입 명령이 없음 | 확인할 지표 `rid`, 주입 명령, 기대 값 |
| 1 | 6 | REQ-10 에너지 적분으로 확인하는 구체적 방법(지표·기대 값)이 없음 | 확인 대상 에너지 지표와 기대 값 계산 방법 |
| 1 | 6 | REQ-12 `EnergyControl_Status` 값 `12`가 `energyControl`에 어떤 값으로 보고되는지(기대 값)가 없고, 참·거짓·숫자 문자열 변환 확인 방법이 없음 | 기대 `energyControl` 값, 변환 케이스별 주입 예시 |
| 1 | 6 | REQ-13·15 configuration 배포 방법, 기동 직후(configuration 수신 전) 주입 시점을 만드는 재기동 절차가 없음 | configuration 배포 절차, energy_monitor 재기동 절차 |
| 1 | 6 | REQ-14 장치 분리 방법, 보관 기간(지표 중 가장 긴 보고 주기) 값, 확인할 지표가 없음 | 분리 절차, 시험용 보고 주기, 기대 동작 |
| 1 | 6 | REQ-12·14 `모바일 앱 / Fleet Manager` 확인 화면 경로가 없어 MQTT 구독으로만 확인함 | 모바일 앱·Fleet Manager 확인 경로(필요 시) |
