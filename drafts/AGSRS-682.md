# AGSRS-682 Control Command Delivery to MCU

| 항목 | 값 |
|---|---|
| SRS | AGSRS-682 [SRS][SID0601] Control Command Delivery to MCU |
| Epic | AGSRS-341 [SysRS][SID0601] Energy Policy Operation |
| Feature | AGSRS-121 [SID0600]Energy Control |
| Test Case 필드 | Required |
| 기존 연결 TC | G2T-2814 (사용자 결정으로 중복 허용, 검토용 신규 TC 작성) |
| 상태 | 검토 중 |

> 사람이 직접 시험하는 흐름: 터미널 1 로그, 터미널 2 `send_write_metric` 구독, 터미널 3 명령. 정책 변경은 Web HMI(`docs/ui-paths.md`), MCU 준비·CAN 상태 주입은 `mosquitto_pub`(SRS 검증 방법 예시, UI 근거 없음).
> Happy case만 작성 (SRS 예외 '잘못된 state 9'는 제외).

## TC 1

| 항목 | 값 |
|---|---|
| 제목 | [AC GEN2][Energy Control][Energy Policy Operation] Control Command Delivery to MCU |
| 검증 REQ | REQ-SID0601-40 ~ REQ-SID0601-44 |
| Level1 Category | Energy Control |
| Gen2 Project | ALL |
| Priority | High |
| Priority 근거 | MCU로 운전 명령이 전달·재전송되지 않으면 주요 기능(에너지 제어) 오류, 재부팅 등으로 우회 가능하나 불편함 큼 |
| G2T | G2T-2870 |

| # | Action | Data | Expected Result |
|---|---|---|---|
| 1 | 터미널 1을 열고 장비에 SSH로 접속한다 | | |
| 2 | energy_dispatcher 로그를 띄운다: `journalctl -b -f --no-pager \| grep -a '\[ED\]'` | | |
| 3 | 터미널 2를 열고 장비에 SSH로 접속한다 | | |
| 4 | MCU 송신 명령을 구독한다: `mosquitto_sub -h localhost -V mqttv5 -F '%U %t %p' -t 'emsp/device_manager/energy_dispatcher/req/send_write_metric'` | | |
| 5 | 터미널 3을 열고 장비에 SSH로 접속한다 | | |
| 6 | [확인 필요] 장비를 재기동한다 (SRS에 재기동 방법·MCU 준비 전 시점을 잡는 방법 없음) | | |
| 7 | 재기동 직후 PC 브라우저에서 Web HMI에 로그인하고 `Configuration > Basic power control > Power Control`로 이동한다 | | |
| 8 | Battery 충방전 limit를 제한한다 (계통 수입·수출 5000 W 이내, SKILL 6-5) | | |
| 9 | `EMS Energy Policy`를 MANUAL_CHARGE로 바꾸고 `Apply Changes`를 누른다 | | 터미널 2에 `send_write_metric`이 출력되지 않는지 확인한다 (MCU 준비 전) |
| 10 | 터미널 3에서 MCU 준비 완료를 알린다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -t 'emsp/energy_dispatcher/sqa_tester/noti/mcu_setup_sequence_notification' -m '{"state":4}'` | | 터미널 2에 현재 운전 명령·제어 데이터(`MPU_Operation_CMD`, `PMU_Control_Data_01`)의 `send_write_metric`이 바로 출력되고, 터미널 1에 재송신 사유 로그가 남는지 확인한다 [확인 필요: 사유 로그 문구] |
| 11 | 터미널 3에서 CAN 장치 LOST를 알린다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -t 'emsp/energy_dispatcher/sqa_tester/noti/can_device_heartbeat_changed' -m '{"pcs":[{"pcs_index":1,"state":2}],"bpu":[],"bms":[]}'` | | |
| 12 | 터미널 3에서 CAN 장치 ALIVE 복구를 알린다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -t 'emsp/energy_dispatcher/sqa_tester/noti/can_device_heartbeat_changed' -m '{"pcs":[{"pcs_index":1,"state":1}],"bpu":[],"bms":[]}'` | | 터미널 2에 `send_write_metric`이 다시 출력되고, 터미널 1에 `CAN device heartbeat recovered` 로그가 남는지 확인한다 |
| 13 | 실장치의 CAN 케이블을 분리한다 | | |
| 14 | 분리했던 CAN 케이블을 다시 연결한다 | | 터미널 2에 `send_write_metric`이 다시 출력되고, 터미널 1에 `CAN device reconnected` 로그가 남는지 확인한다 |
| 15 | 터미널 1, 2에서 `Ctrl+C`로 로그·구독을 종료한다 | | |

## SRS 보강 요청

| TC | 규칙 | 부족한 내용 | 필요한 보강 |
|---|---|---|---|
| 1 | 6 | REQ-40 '기동 직후 MCU 준비 전'을 만드는 방법(재기동 방법, 준비 전 시점)이 없음 | 재기동 방법과 MCU 준비 전에 정책을 바꾸는 절차 |
| 1 | 6 | REQ-40 MCU 연결(QcellsSPI) 확인 방법이 없음 | QcellsSPI 연결 확인 방법(로그·MQTT) |
| 1 | 6 | REQ-41·44 재송신 사유 로그 문구가 없음 (REQ-42·43만 문구 있음) | MCU 준비 완료(state 4) 재송신 사유 로그 문구 |
| 1 | 6 | REQ-42 CAN 분리·재연결 시 어떤 장치(PCS/BPU/BMS)·CAN 포트 케이블을 대상으로 하는지 없음 | 시험 대상 CAN 케이블 위치 |
| 1 | 6 | REQ-42 QcellsSPI 재연결 시험 방법이 없음 | QcellsSPI 끊김·복구 시험 방법 |
| 1 | 6 | REQ-43 LOST→ALIVE는 LOST 발행만으로 재송신이 없다는 점·bpu/bms 케이스가 예시에 없음 | 필요 시 BPU·BMS 주입 예시 |

## 기존 TC 비교

- 기존 TC: G2T-2814 (사람 작성, 6스텝, 폴더 `/Gen2 - Embedded/Energy Control/Energy Policy Operation`)

| # | 차이 | 내 TC | 기존 TC | 판단 |
|---|---|---|---|---|
| 1 | 구독·로그 터미널 | 터미널 1·2·3 접속·종료까지 단계별 | 구독 1스텝 | 내 TC (처음 보는 사람도 수행) |
| 2 | REQ-40 준비 전 | `[확인 필요]` 재기동 + Web HMI 정책 변경 | "방법 확인 필요" | 둘 다 미정 (보강 요청) |
| 3 | REQ-44 사유 로그 | 각 재송신 스텝에서 확인 | 5번 스텝 "확인 필요" | 문구 미정 (보강 요청) |
| 4 | 예외 state 9 | 제외 (Happy case만) | 있음 | 규칙 9 |
