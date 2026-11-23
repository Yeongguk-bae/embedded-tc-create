# AGSRS-679 Energy Policy Execution

| 항목 | 값 |
|---|---|
| SRS | AGSRS-679 [SRS][SID0601] Energy Policy Execution |
| Epic | AGSRS-341 [SysRS][SID0601] Energy Policy Operation |
| Feature | AGSRS-121 [SID0600]Energy Control |
| Test Case 필드 | Ready |
| 기존 연결 TC | G2T-2748 |
| 상태 | 검토 중 |

> SRS(수정일 2026-11-18) 기준 초안. 정책 변경 방법은 같은 폴더의 기존 TC G2T-2748을 따라 **Web HMI**로 바꿨다 (규칙 6-1). Web HMI에서 고를 수 없는 값(2, 8)만 `mosquitto_pub`로 넣는다.
> 처음엔 SRS만 보고 `mosquitto_pub`로 썼다. 비교는 맨 아래 **기존 TC 비교** 참고.
> `[추론]` = SRS 내용을 조합해 추론한 부분, `[확인 필요]` = SRS에 없어 채울 수 없는 부분.

## TC 1

| 항목 | 값 |
|---|---|
| 제목 | [AC GEN2][Energy Control][Energy Policy Operation] Energy Policy별 MCU 명령 전송 확인 |
| 검증 REQ | REQ-SID0601-11, REQ-SID0601-12, REQ-SID0601-14, REQ-SID0601-16 |
| Level1 Category | Energy Control |
| Gen2 Project | ALL |
| G2T | G2T-2854 |

| # | Action | Data | Expected Result |
|---|---|---|---|
| 1 | 터미널 1을 열고 장비에 SSH로 접속한다 | |  |
| 2 | 터미널 1에서 energy_dispatcher 로그를 띄운다: `journalctl -b -f --no-pager \| grep -a '\[ED\]'` | |  |
| 3 | 터미널 2를 열고 장비에 SSH로 접속한다 | |  |
| 4 | 터미널 2에서 MCU로 나가는 명령을 구독한다: `mosquitto_sub -h localhost -V mqttv5 -F '%U %t %p' -t 'emsp/device_manager/energy_dispatcher/req/send_write_metric'` | |  |
| 5 | 터미널 3을 열고 장비에 SSH로 접속한다 | |  |
| 6 | 터미널 3에서 현재 제어 상태를 확인한다: `sqlite3 /edge/db/edge_storage.db "SELECT key,value FROM persistent_state WHERE key='EnergyControl_Status';"` | | [추론] Engineer·Pre-PTO·Storm Cover·VPP 제어가 없는 상태인지 확인한다<br>[확인 필요] 이 상태를 나타내는 `EnergyControl_Status` 값 |
| 7 | 터미널 3에서 정책 알림을 구독한다: `mosquitto_sub -h localhost -V mqttv5 -F '%U %t %p' -t 'emsp/realtime_monitor/energy_dispatcher/noti/energy_policy_notification'` | |  |
| 8 | PC 브라우저에서 Web HMI에 로그인한다 | |  |
| 9 | Web HMI에서 `Configuration > Basic power control > Power Control`로 이동해 `Operation Mode`의 `EMS Energy Policy` 현재 값을 기록해 둔다 | | 현재 Energy Policy가 표시되는지 확인한다 |
| 10 | (준비) `EMS Energy Policy`를 Charge from Solar and Grid(7)로 바꾸고 `Apply Changes`를 누른다 (현재 값이 7이면 생략) | |  |
| 11 | `EMS Energy Policy`를 Standby(0)로 바꾸고 `Apply Changes`를 누른다 | | 터미널 2: 2초 안에 `MPU_Operation_CMD` value `0`(NOP)이 나가는지 확인한다<br>[확인 필요] 강제 한도 해제를 확인할 항목·값<br>터미널 3: `energy_policy_notification`에 정책 값 `0`이 오는지 확인한다<br>터미널 1: `set_ems_energy_policy() energy policy: 0 notification sent`, `send_pcs_command() pcs_mode[...]` 로그를 확인한다 |
| 12 | `EMS Energy Policy`를 Self Consumption(1)으로 바꾸고 `Apply Changes`를 누른다 | | 터미널 2: 2초 안에 `MPU_Operation_CMD` value `1`(AUTO)이 나가는지 확인한다<br>[확인 필요] 강제 한도 해제를 확인할 항목·값<br>터미널 3: `energy_policy_notification`에 정책 값 `1`이 오는지 확인한다<br>터미널 1: `set_ems_energy_policy() energy policy: 1 notification sent`, `send_pcs_command() pcs_mode[...]` 로그를 확인한다 |
| 13 | `EMS Energy Policy`를 Manual Charge(3)로 바꾸고 `Apply Changes`를 누른다 | | 터미널 2: 2초 안에 `MPU_Operation_CMD` value `2`(MANUAL), `PMU_Control_Data_01`의 `Power_Control_Point` `0`, `Battery_Target_Power` `-23000`이 나가는지 확인한다<br>[확인 필요] PV 한도 38400 W를 나타내는 항목 이름<br>터미널 3: `energy_policy_notification`에 정책 값 `3`이 오는지 확인한다<br>터미널 1: `set_ems_energy_policy() energy policy: 3 notification sent`, `send_pcs_command() pcs_mode[...]` 로그를 확인한다<br>Web HMI: 배터리가 충전 중인지 확인한다 |
| 14 | `EMS Energy Policy`를 Manual Discharge(4)로 바꾸고 `Apply Changes`를 누른다 | | 터미널 2: 2초 안에 `PMU_Control_Data_01`이 인버터 기준, 시스템 목표 `+38400`으로 나가는지 확인한다<br>[추론] 운전 명령이 이미 MANUAL이므로 `MPU_Operation_CMD`는 다시 나가지 않는다 (REQ-SID0601-13)<br>[확인 필요] 인버터 기준 `Power_Control_Point` 값, 시스템 목표 항목 이름<br>터미널 3: `energy_policy_notification`에 정책 값 `4`이 오는지 확인한다<br>터미널 1: `set_ems_energy_policy() energy policy: 4 notification sent`, `send_pcs_command() pcs_mode[...]` 로그를 확인한다<br>Web HMI: 배터리가 방전 중인지 확인한다 |
| 15 | `EMS Energy Policy`를 Charge from Solar(6)로 바꾸고 `Apply Changes`를 누른다 | | 터미널 2: 2초 안에 `PMU_Control_Data_01`의 `Power_Control_Point` `0`, `Battery_Target_Power` `-23000`이 나가는지 확인한다<br>[추론] `MPU_Operation_CMD`는 다시 나가지 않는다 (MANUAL 유지)<br>[확인 필요] 계통 → ESS 전력 0(계통 충전 차단)을 나타내는 항목 이름<br>터미널 3: `energy_policy_notification`에 정책 값 `6`이 오는지 확인한다<br>터미널 1: `set_ems_energy_policy() energy policy: 6 notification sent`, `send_pcs_command() pcs_mode[...]` 로그를 확인한다<br>Web HMI: 배터리가 PV로만 충전되고 계통에서 충전하지 않는지 확인한다 |
| 16 | `EMS Energy Policy`를 Charge from Solar and Grid(7)로 바꾸고 `Apply Changes`를 누른다 | | 터미널 2: 2초 안에 `PMU_Control_Data_01`의 `Power_Control_Point` `0`, `Battery_Target_Power` `-23000`이 나가는지 확인한다<br>[추론] `MPU_Operation_CMD`는 다시 나가지 않는다 (MANUAL 유지)<br>[확인 필요] PV 한도 38400 W를 나타내는 항목 이름<br>터미널 3: `energy_policy_notification`에 정책 값 `7`이 오는지 확인한다<br>터미널 1: `set_ems_energy_policy() energy policy: 7 notification sent`, `send_pcs_command() pcs_mode[...]` 로그를 확인한다<br>Web HMI: 배터리가 충전 중인지 확인한다 |
| 17 | `EMS Energy Policy`를 9번 스텝에서 기록한 값으로 되돌리고 `Apply Changes`를 누른다 | |  |
| 18 | 터미널 1~3에서 `Ctrl+C`로 로그·구독을 종료한다 | |  |

## TC 2

| 항목 | 값 |
|---|---|
| 제목 | [AC GEN2][Energy Control][Energy Policy Operation] 동일·미정의 Energy Policy 처리 확인 |
| 검증 REQ | REQ-SID0601-13, REQ-SID0601-15 |
| Level1 Category | Energy Control |
| Gen2 Project | ALL |
| G2T | G2T-2855 |

| # | Action | Data | Expected Result |
|---|---|---|---|
| 1 | 터미널 1을 열고 장비에 SSH로 접속한다 | |  |
| 2 | 터미널 1에서 energy_dispatcher 로그를 띄운다: `journalctl -b -f --no-pager \| grep -a '\[ED\]'` | |  |
| 3 | 터미널 2를 열고 장비에 SSH로 접속한다 | |  |
| 4 | 터미널 2에서 MCU로 나가는 명령을 구독한다: `mosquitto_sub -h localhost -V mqttv5 -F '%U %t %p' -t 'emsp/device_manager/energy_dispatcher/req/send_write_metric'` | |  |
| 5 | PC 브라우저에서 Web HMI에 로그인한다 | |  |
| 6 | Web HMI에서 `Configuration > Basic power control > Power Control`로 이동해 `Operation Mode`의 `EMS Energy Policy` 현재 값을 기록해 둔다 | | 현재 Energy Policy가 표시되는지 확인한다 |
| 7 | (준비) `EMS Energy Policy`를 Manual Charge(3)로 바꾸고 `Apply Changes`를 누른다 (현재 값이 3이면 생략) | |  |
| 8 | `EMS Energy Policy`를 현재와 같은 Manual Charge(3)로 두고 `Apply Changes`를 누른다 | | 터미널 2: `MPU_Operation_CMD`가 다시 나가지 않는지 확인한다 |
| 9 | 터미널 3을 열고 장비에 SSH로 접속한다 | |  |
| 10 | 터미널 3에서 Web HMI에서 고를 수 없는 정책 값 2를 넣는다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-1101 -t 'emsp/energy_dispatcher/sqa_tester/req/update_energy_settings' -m '{"records":[{"key":"EMS_Energy_Policy","value":"2"}]}'` | | Web HMI: Energy Policy가 Manual Charge(3) 그대로인지 확인한다<br>터미널 2: 명령 변화가 없는지 확인한다<br>터미널 1: `set_ems_energy_policy() fail : wrong policy value (2)` 로그를 확인한다 |
| 11 | 터미널 3에서 정책 값 8을 넣는다: 10번 명령에서 `"value":"2"`를 `"value":"8"`로 바꿔 실행한다 | | Web HMI: Energy Policy가 Manual Charge(3) 그대로인지 확인한다<br>터미널 2: 명령 변화가 없는지 확인한다<br>[추론] 터미널 1: `set_ems_energy_policy() fail : wrong policy value (8)` 로그를 확인한다 |
| 12 | `EMS Energy Policy`를 6번 스텝에서 기록한 값으로 되돌리고 `Apply Changes`를 누른다 | |  |
| 13 | 터미널 1·2에서 `Ctrl+C`로 로그·구독을 종료한다 | |  |

## SRS 보강 요청

| 규칙 | 부족한 내용 | 필요한 보강 |
|---|---|---|
| 6 (스텝) | REQ-11 표의 "인버터 기준", "시스템 +38400 W", "PV 한도 38400 W", "계통 → ESS 0", "강제 한도 해제"가 `PMU_Control_Data_01`의 어느 항목·값인지 없음 (예시는 정책 3만 있음) | 정책별 기대 `PMU_Control_Data_01` 항목·값 (정책 0, 1, 4, 6, 7) |
| 6 (스텝) | 다른 제어(Engineer, Pre-PTO, Storm Cover, VPP)가 없는 상태를 확인하는 방법 없음 | `EnergyControl_Status` 기대 값 또는 확인 명령 |
| 6 (스텝) | "실장치 충·방전 방향 일치"를 WebHMI 어디서 보는지 없음 | WebHMI 화면 경로·표시 항목 |

## 기존 TC 비교

- 기존 TC: G2T-2748 `[AC GEN2][Energy Control][Energy Policy Operation] Energy Policy Execution` (3스텝, 폴더 `/Gen2 - Embedded/Energy Control/Energy Policy Operation`)
- 수정일: SRS 2026-11-18 15:20 / 기존 TC 2026-11-18 22:06 (PST). 같은 날 SRS 최신화 직후 TC도 손봤으므로 둘 다 최신에 가깝다.

| # | 차이 | 내 TC (SRS 기준) | 기존 TC | 판단 | 근거 |
|---|---|---|---|---|---|
| 1 | 정책 변경 방법 | `mosquitto_pub` (SRS 검증 방법 예시) | WebHMI `Configuration > Basic power control > Energy Policy` (실제 화면: `Power Control` 탭 > `Operation Mode` > `EMS Energy Policy`) | **기존 TC가 맞음 → 반영** | 실제 화면 경로는 SRS에 없는 정보(실행해 본 흔적). 규칙 6-1에 따라 Web HMI로 고쳤다 |
| 2 | 정책 변경 후 DB 확인 | 시작할 때만 확인 | 변경 후 `EMS_Energy_Policy` 확인 | **기존 TC가 맞음** | 설정이 실제로 저장됐는지 보는 확인 수단으로 유효 |
| 3 | REQ-11 운전 명령·목표값 | 정책별 `MPU_Operation_CMD`·`PMU_Control_Data_01` 값과 충·방전 방향 확인 | 확인 안 함 (정책 변경·알림만) | **내 TC가 맞음** | REQ-11의 핵심(표의 명령·목표값이 MCU로 나감)이 기존 TC에 없음. 단, 정책 3 외 값은 SRS에도 없어 `[확인 필요]` |
| 4 | REQ-12 2초 | MCU 명령이 2초 안에 나가는지 | "정책이 2초 이내 변경" (DB) | **내 TC가 맞음** | SRS 기준은 "2초 안에 MCU에 새 명령" |
| 5 | 대상 정책 | 0, 1, 3, 4, 6, 7 | 0, 1, 3, 4, **5**, 6, 7 | **내 TC가 맞음** | SRS 검증 방법 표가 5를 빼고, Time of Use는 SID0602(AGSRS-685) 소관 |
| 6 | REQ-16 적용 로그 | 정책·명령 로그 확인 | 오류 로그만 확인 | **내 TC가 맞음** | SRS REQ-16 |
| 7 | REQ-13 같은 정책 재설정 | 구독 터미널로 `MPU_Operation_CMD` 미전송 확인 | 기대 결과는 같으나 확인 방법 없음 | **내 TC가 맞음** (기대 결과는 같음) | 미전송은 `send_write_metric` 구독 없이 볼 수 없음 |
| 8 | REQ-15 미정의 값 | 2와 8 `[추론]` | 2만 | **확인 필요** | REQ는 "2, 8 이상", 검증 방법 표는 2만. 8은 경계값 성격이라 Happy case 원칙(9번)과 충돌할 수 있음 |
| 9 | MANUAL → MANUAL 전환 (정책 3→4→6→7) | `MPU_Operation_CMD`가 다시 나가지 않는다고 `[추론]` | 언급 없음 | **확인 필요** | REQ-13에서 추론했을 뿐 SRS에 명시되지 않음. 실제 동작 확인 필요 |
| 10 | 스텝 상세도 | SSH·터미널·구독·종료·원복까지 1스텝 1명령 (31스텝 → Web HMI 반영 후 31스텝) | 3스텝, 7개 정책을 1스텝에 묶음 | **내 TC가 규칙에 맞음** | 작성 규칙 6 (Action 빠짐없이, 처음 보는 사람도). 다만 실행자가 숙련자면 기존 TC가 더 빠름 |
| 11 | TC 구성 | 2개로 분리 (정상 전환 / 동일·미정의 값) | 1개 (SRS 이름) | **둘 다 허용** | 규칙 1·2 모두 허용. 선호 문제 |
| 12 | Gen2 Project | `ALL` (임시 기본값) | `TPO` | **기존 TC가 맞음** | 사람이 정한 값. Gen2 Project 결정 규칙이 아직 없음 |
| 13 | Precondition | 없음 (규칙 7) | 없음 | 같음 | |

### 정리
- 기존 TC는 **정책이 바뀌는지**(설정·알림)를 본다. SRS AGSRS-679의 핵심인 **MCU로 나가는 명령·목표값**(REQ-11, 12, 16)은 빠져 있다.
- 내 TC는 SRS를 따랐지만 **WebHMI 경로·DB 확인은 기존 TC가 더 실용적**이고, 정책별 목표값 항목 이름 등 SRS에 없는 값은 `[확인 필요]`로 남아 있어 그대로는 업로드 불가.
- 합친 안: 정책 변경은 기존 TC의 WebHMI 경로로, 확인은 내 TC의 MQTT 구독·로그 + 기존 TC의 DB 확인으로, 미정의 값(2)만 `mosquitto_pub`로.
