# AGSRS-686 Force Charge/Discharge Control

| 항목 | 값 |
|---|---|
| SRS | AGSRS-686 [SRS][SID0607] Force Charge/Discharge Control |
| Epic | AGSRS-677 [SysRS][SID0607] Force Charge/Discharge |
| Feature | AGSRS-121 [SID0600]Energy Control |
| Test Case 필드 | Required |
| 기존 연결 TC | G2T-2815 (사용자 결정으로 중복 허용, 검토용 신규 TC 작성) |
| 상태 | 업로드 완료 |

> 사람이 직접 시험하는 흐름: 터미널 1 로그, 터미널 2 응답 구독, 터미널 3 상태 알림 구독, 터미널 4 `send_write_metric` 구독, 터미널 5 명령. 강제 충·방전 시작·중지·조회는 `mosquitto_pub`(SRS 검증 방법 예시, 해당 설정 화면 근거 없음). Engineer 모드·정책은 Web HMI(`docs/ui-paths.md`).
> Happy case만 작성 (REQ-01 범위 밖 target, REQ-11 SoC 미확인, 예외 제외).
> REQ-02의 SoC 10% 미만(-500 W)·90% 초과(+500 W) 구간은 실물 배터리에서 히스테리시스에 걸려 시험에 적합하지 않아 제외한다. SoC는 충전에 시간이 오래 걸리므로 한 번에 10% 이내로만 움직인다 (리뷰 지적 2026-11-24).
> 시험 장비는 실물 배터리라 SoC를 주입할 수 없다 (`telemetry` SoC 주입은 SRS 예시대로 배터리 미연결·시뮬레이터 전용). SoC 조건은 실제 SoC를 맞추거나 도달할 때까지 기다린다 (리뷰 지적 2026-11-24).
> 시작 전 제어 두 경우를 확인한다 (리뷰 지적 2026-11-24). ① Engineer Enable + `MPU Operation CMD` Manual(사용자 수동 제어) → 끝나면 수동 제어 유지 (10~25번). ② `EMS Energy Policy` Time of Use → 시작 시 Engineer 모드(상태 14)로 바뀌고, 끝나면 Time of Use(상태 5)로 복귀 (26~33번).
> REQ-08 진행 중 VPP·Storm Cover 스케줄 미실행은 별도 TC에서 확인하므로 이 TC에서는 다루지 않는다 (스케줄 발생 방법은 EWP-2748, 리뷰 지적 2026-11-24).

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
| 10 | 배터리 SoC를 40%로 맞춘다 (실물 배터리라 SoC 주입 불가, 6-2 수동 제어로 충·방전해 맞춘다) | | 배터리 SoC가 40%인지 확인한다 |
| 11 | PC 브라우저에서 Web HMI에 로그인하고 `Configuration > Basic power control > Power Control`로 이동한다 | |  |
| 12 | `Engineer Control Mode`를 Enable로 바꾸고 `Apply Changes`를 누른다 (`MPU Operation CMD` 변경 조건) | |  |
| 13 | `MPU Operation CMD`를 Manual로 바꾼다 | |  |
| 14 | `Power Control Point`를 Battery로 바꾼다 | |  |
| 15 | `Battery Target Power`에 -3000을 입력하고 `Apply Changes`를 누른다 (강제 충·방전 전 제어: 배터리 충전 3000 W) | | 터미널 4의 `send_write_metric`에 `MPU_Operation_CMD` MANUAL, 배터리 충전 -3000 W가 담기는지 확인한다 |
| 16 | 터미널 5에서 목표 SoC 45%로 강제 충·방전을 시작한다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-5001 -t 'emsp/energy_dispatcher/sqa_tester/req/set_force_charge_discharge_mode' -m '{"mode":true,"target_soc":45}'` | | 터미널 2에 `sqa-5001` 응답이 출력되고, 터미널 1에 `Force charge/discharge mode ENABLED, target_soc=45` 로그가 출력되는지 확인한다 |
| 17 | 터미널 3·4 출력을 확인한다 | | 터미널 3에 `force_charge_discharge_status` 알림이 1초마다 출력되고(상태 1 진행 중), 터미널 4의 `send_write_metric`에 `MPU_Operation_CMD` MANUAL, 배터리 충전 -3000 W가 담겨 있고, 터미널 1에 `Invalid SOC data` 경고가 없는지 확인한다 |
| 18 | 터미널 5에서 EnergyControl 상태를 조회한다: `sqlite3 /edge/db/edge_storage.db "SELECT key,value FROM persistent_state WHERE key='EnergyControl_Status';"` | | 상태 14(Engineer 모드)인지 확인한다 |
| 19 | 터미널 5에서 강제 충·방전 상태를 조회한다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-5004 -t 'emsp/energy_dispatcher/sqa_tester/req/get_force_charge_discharge_mode' -m '{}'` | | 터미널 2에 `sqa-5004` 응답이 출력되고, 사용 여부 `true`, 목표 SoC 45, 상태 1이 담겨 있는지 확인한다 |
| 20 | Web HMI에서 `Engineer Control Mode`를 Disable로 바꾸고 `Apply Changes`를 누른다 | | Engineer 해제 요청이 거부되어 `Engineer Control Mode`가 Enable로 유지되는지, 18번 명령 재실행 시 상태 14가 유지되는지 확인한다 |
| 21 | 터미널 5에서 진행 중 목표 SoC를 35%로 바꾼다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-5005 -t 'emsp/energy_dispatcher/sqa_tester/req/set_force_charge_discharge_mode' -m '{"mode":true,"target_soc":35}'` | | 터미널 1에 `updating target_soc` 로그가 출력되고, 터미널 3 알림의 목표 SoC가 35로 바뀌며, 터미널 4의 `send_write_metric`에 배터리 방전 +3000 W가 담기는지 확인한다 |
| 22 | 배터리 SoC가 35%에 도달할 때까지 기다린다 (방전 +3000 W 진행) | | 터미널 1에 `Force charge/discharge COMPLETED` 로그가 출력되고, 터미널 3 알림의 상태가 2(완료)로 바뀌는지 확인한다 |
| 23 | 완료 후 2초 안에 Web HMI 화면을 새로고침해 확인한다 | | 강제 충·방전 전 제어로 돌아가 터미널 4의 `send_write_metric`이 배터리 방전 +3000 W에서 충전 -3000 W로 바뀌고, Web HMI의 `Engineer Control Mode` Enable, `MPU Operation CMD` Manual, `Power Control Point` Battery, `Battery Target Power` -3000이 유지되는지 확인한다 |
| 24 | 터미널 5에서 목표 SoC 30%로 강제 충·방전을 시작한다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-5006 -t 'emsp/energy_dispatcher/sqa_tester/req/set_force_charge_discharge_mode' -m '{"mode":true,"target_soc":30}'` | | 터미널 4의 `send_write_metric`에 배터리 방전 +3000 W가 담기는지 확인한다 |
| 25 | 터미널 5에서 강제 충·방전을 중지한다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-5003 -t 'emsp/energy_dispatcher/sqa_tester/req/set_force_charge_discharge_mode' -m '{"mode":false,"target_soc":60}'` | | 터미널 3 알림의 상태가 3(취소)으로 바뀌고, 터미널 4의 `send_write_metric`이 방전 +3000 W에서 강제 충·방전 전 제어인 충전 -3000 W로 바뀌며, 터미널 1에 `CANCELED` 로그가 출력되는지 확인한다 |
| 26 | Web HMI에서 `Engineer Control Mode`를 Disable로 바꾸고 `Apply Changes`를 누른다 (수동 제어 종료) | |  |
| 27 | Battery 충방전 limit를 제한한다 (계통 수입·수출 5000 W 이내, SKILL 6-5) | | |
| 28 | `EMS Energy Policy`를 Time of Use로 바꾸고 `Apply Changes`를 누른다 | | Web HMI의 `EMS Energy Policy`가 Time of Use로 표시되는지 확인하고, 18번 명령의 상태가 5(Time of Use, Energy Policy 값)인지 확인하고, 터미널 4의 `send_write_metric` 값을 기록한다 |
| 29 | 터미널 5에서 목표 SoC 38%로 강제 충·방전을 시작한다 (현재 SoC 약 35%): `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-5007 -t 'emsp/energy_dispatcher/sqa_tester/req/set_force_charge_discharge_mode' -m '{"mode":true,"target_soc":38}'` | | 터미널 2에 `sqa-5007` 응답이 출력되고, 터미널 1에 `Force charge/discharge mode ENABLED, target_soc=38` 로그가 출력되는지 확인한다 |
| 30 | 터미널 5에서 EnergyControl 상태를 조회한다: `sqlite3 /edge/db/edge_storage.db "SELECT key,value FROM persistent_state WHERE key='EnergyControl_Status';"` | | 상태 14(Engineer 모드)로 바뀌었는지 확인한다 |
| 31 | 배터리 SoC가 38%에 도달할 때까지 기다린다 | | 터미널 1에 `Force charge/discharge COMPLETED` 로그가 출력되고, 터미널 3 알림의 상태가 2(완료)로 바뀌는지 확인한다 |
| 32 | 완료 후 2초 안에 18번 명령을 다시 실행하고 Web HMI 화면을 새로고침한다 | | 상태가 5(Time of Use)로, 터미널 4의 `send_write_metric`이 28번에서 기록한 값으로 돌아오고, Web HMI의 `EMS Energy Policy`가 Time of Use, `Engineer Control Mode`가 Disable인지 확인한다 |
| 33 | 터미널 1~4에서 `Ctrl+C`로 로그·구독을 종료한다 | |  |

## SRS 보강 요청

| TC | 규칙 | 부족한 내용 | 필요한 보강 |
|---|---|---|---|

## 기존 TC 비교

- 기존 TC: G2T-2815 (사람 작성, 10스텝, 폴더 `/Gen2 - Embedded/Energy Control/Energy Dispatcher`, 중분류가 SRS Epic과 다름)

| # | 차이 | 내 TC | 기존 TC | 판단 |
|---|---|---|---|---|
| 1 | 중분류 | `Force Charge/Discharge` (SRS Epic 기준) | `Energy Dispatcher` | 내 TC (규칙 2) |
| 2 | 명령 | SRS 예시 명령을 스텝에 그대로 | 명령 없이 조건·결과만 | 내 TC (처음 보는 사람도 수행) |
| 3 | REQ-01 범위 밖 target / REQ-11 SoC 미확인 | 제외 (Happy case만) | 있음 | 규칙 9 |
| 4 | REQ-08 VPP·Storm Cover 미실행 | Engineer 해제 거부만 확인 | VPP dispatch 포함 | VPP·Storm Cover는 별도 TC에서 확인 (리뷰 지적 2026-11-24) |
