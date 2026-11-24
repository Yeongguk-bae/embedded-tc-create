# AGSRS-686 Force Charge/Discharge Control

| 항목 | 값 |
|---|---|
| SRS | AGSRS-686 [SRS][SID0607] Force Charge/Discharge Control |
| Epic | AGSRS-677 [SysRS][SID0607] Force Charge/Discharge |
| Feature | AGSRS-121 [SID0600]Energy Control |
| Test Case 필드 | Required |
| 기존 연결 TC | G2T-2815 (사용자 결정으로 중복 허용, 검토용 신규 TC 작성) |
| 상태 | 검토 중 |

> 사람이 직접 시험하는 흐름: 터미널 1 로그, 터미널 2 응답 구독, 터미널 3 상태 알림 구독, 터미널 4 `send_write_metric` 구독, 터미널 5 명령. 강제 충·방전 시작·중지·조회와 SoC 주입은 `mosquitto_pub`(SRS 검증 방법 예시, 해당 설정 화면 근거 없음). Engineer 모드·정책은 Web HMI(`docs/ui-paths.md`).
> Happy case만 작성 (REQ-01 범위 밖 target, REQ-11 SoC 미확인, 예외 제외).
> SoC 조건은 SRS 예시의 `telemetry` 주입으로 만든다.
> 강제 충·방전은 `MPU Operation CMD` Manual에서만 가능하다 (SELF_CONSUMPTION 불가, 리뷰 지적 2026-11-24).

## TC 1

| 항목 | 값 |
|---|---|
| 제목 | [AC GEN2][Energy Control][Force Charge/Discharge] Force Charge/Discharge Control |
| 검증 REQ | REQ-SID0607-01 ~ REQ-SID0607-10, REQ-SID0607-12 |
| Level1 Category | Energy Control |
| Gen2 Project | ALL |
| Priority | High |
| Priority 근거 | 강제 충·방전의 시작·종료·이전 제어 복귀 실패 시 주요 기능(에너지 제어) 오류, 수동 중지·Engineer 해제로 우회 가능하나 불편함 큼 |
| G2T | G2T-2871 |

| # | Action | Data | Expected Result |
|---|---|---|---|
| 1 | 터미널 1을 열고 장비에 SSH로 접속한다 | | |
| 2 | energy_dispatcher 로그를 띄운다: `journalctl -b -f --no-pager \| grep -a '\[ED\]'` | | |
| 3 | 터미널 2를 열고 장비에 SSH로 접속한다 | | |
| 4 | 응답을 구독한다: `mosquitto_sub -h localhost -V mqttv5 -F '%U %t %p' -t 'emsp/sqa_tester/+/res/#'` | | |
| 5 | 터미널 3을 열고 장비에 SSH로 접속한다 | | |
| 6 | 상태 알림을 구독한다: `mosquitto_sub -h localhost -V mqttv5 -F '%U %t %p' -t 'emsp/+/energy_dispatcher/noti/force_charge_discharge_status'` | | |
| 7 | 터미널 4를 열고 장비에 SSH로 접속한다 | | |
| 8 | MCU 송신 명령을 구독한다: `mosquitto_sub -h localhost -V mqttv5 -F '%U %t %p' -t 'emsp/device_manager/energy_dispatcher/req/send_write_metric'` | | |
| 9 | 터미널 5를 열고 장비에 SSH로 접속한다 | | |
| 10 | PC 브라우저에서 Web HMI에 로그인하고 `Configuration > Basic power control > Power Control`로 이동한다 | | |
| 11 | `MPU Operation CMD`를 Manual로 바꾸고 `Apply Changes`를 누른다 (강제 충·방전은 Manual에서만 가능, SELF_CONSUMPTION에서는 불가) | | |
| 12 | 터미널 5에서 배터리 SoC 40%를 주입한다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -t 'emsp/energy_dispatcher/sqa_tester/noti/telemetry' -m '[{"metricPath":"qcells_ess_g4/read/ESS1_SOC","value":40}]'` | | |
| 13 | 터미널 5에서 목표 SoC 60%로 강제 충·방전을 시작한다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-5001 -t 'emsp/energy_dispatcher/sqa_tester/req/set_force_charge_discharge_mode' -m '{"mode":true,"target_soc":60}'` | | 터미널 2에 `sqa-5001` 응답이 출력되고, 터미널 1에 `Force charge/discharge mode ENABLED, target_soc=60` 로그가 출력되는지 확인한다 |
| 14 | 터미널 3·4 출력을 확인한다 | | 터미널 3에 `force_charge_discharge_status` 알림이 1초마다 출력되고(상태 1 진행 중), 터미널 4의 `send_write_metric`에 `MPU_Operation_CMD` MANUAL, 배터리 충전 -3000 W가 담겨 있는지 확인한다 |
| 15 | 터미널 5에서 EnergyControl 상태를 조회한다: `sqlite3 /edge/db/edge_storage.db "SELECT key,value FROM persistent_state WHERE key='EnergyControl_Status';"` | | 상태 14(Engineer 모드)인지 확인한다 |
| 16 | 터미널 5에서 강제 충·방전 상태를 조회한다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-5004 -t 'emsp/energy_dispatcher/sqa_tester/req/get_force_charge_discharge_mode' -m '{}'` | | 터미널 2에 `sqa-5004` 응답이 출력되고, 사용 여부 `true`, 목표 SoC 60, 상태 1이 담겨 있는지 확인한다 |
| 17 | Web HMI에서 `Engineer Control Mode`를 Disable로 바꾸고 `Apply Changes`를 누른다 | | Engineer 해제 요청이 거부되어 `Engineer Control Mode`가 Enable로 유지되는지, 15번 명령 재실행 시 상태 14가 유지되는지 확인한다 |
| 18 | 터미널 5에서 진행 중 목표 SoC를 20%로 바꾼다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-5005 -t 'emsp/energy_dispatcher/sqa_tester/req/set_force_charge_discharge_mode' -m '{"mode":true,"target_soc":20}'` | | 터미널 1에 `updating target_soc` 로그가 출력되고, 터미널 3 알림의 목표 SoC가 20으로 바뀌며, 터미널 4의 `send_write_metric`에 배터리 방전 +3000 W가 담기는지 확인한다 |
| 19 | 터미널 5에서 배터리 SoC 20%를 주입한다 (목표 도달): `mosquitto_pub -h localhost -V mqttv5 -q 1 -t 'emsp/energy_dispatcher/sqa_tester/noti/telemetry' -m '[{"metricPath":"qcells_ess_g4/read/ESS1_SOC","value":20}]'` | | 터미널 1에 `Force charge/discharge COMPLETED` 로그가 출력되고, 터미널 3 알림의 상태가 2(완료)로 바뀌는지 확인한다 |
| 20 | 완료 후 2초 안에 Web HMI의 `Engineer Control Mode`를 새로고침해 확인한다 | | 강제 충·방전 전 제어로 돌아가 `Engineer Control Mode`가 Disable이고 `MPU Operation CMD`가 Manual로 유지되는지 확인한다 |
| 21 | 터미널 5에서 배터리 SoC 8%를 주입한다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -t 'emsp/energy_dispatcher/sqa_tester/noti/telemetry' -m '[{"metricPath":"qcells_ess_g4/read/ESS1_SOC","value":8}]'` | | |
| 22 | 터미널 5에서 목표 SoC 20%로 강제 충·방전을 시작한다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-5006 -t 'emsp/energy_dispatcher/sqa_tester/req/set_force_charge_discharge_mode' -m '{"mode":true,"target_soc":20}'` | | 터미널 4의 `send_write_metric`에 배터리 충전 -500 W가 담기는지 확인한다 |
| 23 | 터미널 5에서 강제 충·방전을 중지한다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-5003 -t 'emsp/energy_dispatcher/sqa_tester/req/set_force_charge_discharge_mode' -m '{"mode":false,"target_soc":60}'` | | 터미널 3 알림의 상태가 3(취소)으로 바뀌고, 강제 충·방전 전 제어로 돌아가는지 확인한다 |
| 24 | Web HMI에서 `Engineer Control Mode`를 Enable로 바꾸고 `Apply Changes`를 누른다 (사용자가 켠 Engineer 모드) | | |
| 25 | 터미널 5에서 배터리 SoC 40%를 주입한다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -t 'emsp/energy_dispatcher/sqa_tester/noti/telemetry' -m '[{"metricPath":"qcells_ess_g4/read/ESS1_SOC","value":40}]'` | | |
| 26 | 터미널 5에서 목표 SoC 60%로 강제 충·방전을 시작한다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-5007 -t 'emsp/energy_dispatcher/sqa_tester/req/set_force_charge_discharge_mode' -m '{"mode":true,"target_soc":60}'` | | |
| 27 | 터미널 5에서 배터리 SoC 60%를 주입한다 (목표 도달): `mosquitto_pub -h localhost -V mqttv5 -q 1 -t 'emsp/energy_dispatcher/sqa_tester/noti/telemetry' -m '[{"metricPath":"qcells_ess_g4/read/ESS1_SOC","value":60}]'` | | 터미널 3 알림의 상태가 2(완료)로 바뀌고, Web HMI에서 `Engineer Control Mode`가 Enable로 유지되는지 확인한다 |
| 28 | Web HMI에서 `Engineer Control Mode`를 Disable로 바꾸고 `Apply Changes`를 눌러 원상 복구한다 | | |
| 29 | 터미널 1~3에서 `Ctrl+C`로 로그·구독을 종료한다 (터미널 4도 동일) | | |

## SRS 보강 요청

| TC | 규칙 | 부족한 내용 | 필요한 보강 |
|---|---|---|---|
| 1 | 6 | 시작·중지·조회 성공 응답의 형식(`error_code` 등)과 기대 값이 없음 (REQ-01 `INVALID_REQUEST`만 있음) | 성공 응답 예시 |
| 1 | 6 | REQ-02 '상태 14'를 확인하는 방법이 없음 (Epic SRS의 `EnergyControl_Status` 조회 명령을 사용) | 이 SRS에 상태 14 확인 명령 |
| 1 | 6 | REQ-03 SoC 평균(ESS1~4)을 확인하는 시험·주입 예시가 없음 (실장치에서 SoC 조건을 만드는 방법 포함, 초안은 `telemetry` 주입) | 다중 ESS 평균 확인 방법, 실장치 SoC 조건 구성 방법 |
| 1 | 6 | REQ-07 '강제 충·방전 전 제어로 복귀'를 확인할 로그·값이 없음 (TOU 복귀는 TOU 등록 방법 없음, 초안은 `MPU Operation CMD` Manual 기준) | 복귀 확인 로그 문구·기대 값, TOU 스케줄 등록 방법 |
| 1 | 6 | REQ-08 진행 중 TOU·VPP·Storm Cover 스케줄 미실행 확인 방법(VPP dispatch 명령 등)이 없음 | VPP dispatch 등 스케줄 주입 방법 |
| 1 | 6 | REQ-12 취소·시작·완료 로그 중 취소 로그 문구가 없음 (시작·완료만 예시) | 취소 로그 문구 |
| 1 | 6 | REQ-09 `force_charge_discharge_status` 알림이 1초 간격인지 확인하는 기준(허용 오차)이 없음 | 간격 허용 오차 |

## 기존 TC 비교

- 기존 TC: G2T-2815 (사람 작성, 10스텝, 폴더 `/Gen2 - Embedded/Energy Control/Energy Dispatcher`, 중분류가 SRS Epic과 다름)

| # | 차이 | 내 TC | 기존 TC | 판단 |
|---|---|---|---|---|
| 1 | 중분류 | `Force Charge/Discharge` (SRS Epic 기준) | `Energy Dispatcher` | 내 TC (규칙 2) |
| 2 | 명령 | SRS 예시 명령을 스텝에 그대로 | 명령 없이 조건·결과만 | 내 TC (처음 보는 사람도 수행) |
| 3 | REQ-01 범위 밖 target / REQ-11 SoC 미확인 | 제외 (Happy case만) | 있음 | 규칙 9 |
| 4 | REQ-08 VPP dispatch | Engineer 해제 거부만 확인 | VPP dispatch 포함 | VPP 주입 방법 없음 (보강 요청) |
