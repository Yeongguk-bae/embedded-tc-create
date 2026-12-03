# AGSRS-679 Energy Policy Execution

| 항목 | 값 |
|---|---|
| SRS | AGSRS-679 [SRS][SID0601] Energy Policy Execution |
| Epic | AGSRS-341 [SysRS][SID0601] Energy Policy Operation |
| Feature | AGSRS-121 [SID0600]Energy Control |
| Test Case 필드 | Ready |
| 기존 연결 TC | G2T-2748 |
| 상태 | 업로드 완료 |

> SRS(수정일 2026-11-18) 기준. 사람이 직접 시험하는 흐름으로 단순화했다: 로그 하나를 띄워 두고 Web HMI에서 정책을 바꿀 때마다 로그를 본다.
> Web HMI에서 고를 수 없는 값(2)만 `mosquitto_pub`로 넣는다. 이전 안(TC 2개, 31스텝, MQTT 구독·DB 조회)은 git 이력 참고.

## TC 1

| 항목 | 값 |
|---|---|
| 제목 | [AC GEN2][Energy Control][Energy Policy Operation] Energy Policy Execution |
| 검증 REQ | REQ-SID0601-11 ~ REQ-SID0601-16 |
| Level1 Category | Energy Control |
| Gen2 Project | ALL |
| Priority | Highest |
| Priority 근거 | 에너지 정책 미실행 시 ESS 핵심 서비스(충·방전 제어) 불가, 모든 사용자 영향, 우회 불가 |
| G2T | G2T-2854 |

| # | Action | Data | Expected Result |
|---|---|---|---|
| 1 | 터미널 1을 열고 장비에 SSH로 접속해 energy_dispatcher 로그를 띄운다: `journalctl -b -f --no-pager \| grep -a '\[ED\]'` | |  |
| 2 | PC 브라우저에서 Web HMI에 로그인해 `Configuration > Basic power control > Power Control` 화면에서 `EMS Energy Policy`를 STANDBY로 바꾸고 `Apply Changes`를 누른다 | | 2초 안에 터미널 1에 `set_ems_energy_policy() energy policy: 0 notification sent`, `send_pcs_command() pcs_mode[...]`(NOP) 로그가 출력되는지 확인한다 |
| 3 | Battery 충방전 limit를 제한한다 (계통 수입·수출 5000 W 이내) | | |
| 4 | `EMS Energy Policy`를 SELF_CONSUMPTION로 바꾸고 `Apply Changes`를 누른다 | | 2초 안에 터미널 1에 `set_ems_energy_policy() energy policy: 1 notification sent`, `send_pcs_command() pcs_mode[...]`(AUTO) 로그가 출력되는지 확인한다<br>Web HMI `Monitoring > Site Info` 화면에서 PV 전력이 부하에 먼저 쓰이고, 남거나 모자란 전력을 배터리가 충·방전해 계통 수입·수출이 최소가 되는지 확인한다 |
| 5 | `EMS Energy Policy`를 MANUAL_CHARGE로 바꾸고 `Apply Changes`를 누른다 | | 2초 안에 터미널 1에 `set_ems_energy_policy() energy policy: 3 notification sent`, `send_pcs_command() pcs_mode[...]`(MANUAL) 로그가 출력되는지 확인한다<br>Web HMI `Monitoring > Site Info` 화면에서 배터리가 충전되는지 확인한다 |
| 6 | `EMS Energy Policy`를 MANUAL_DISCHARGE로 바꾸고 `Apply Changes`를 누른다 | | 2초 안에 터미널 1에 `set_ems_energy_policy() energy policy: 4 notification sent`, `send_pcs_command() pcs_mode[...]` 로그가 출력되는지 확인한다<br>Web HMI `Monitoring > Site Info` 화면에서 배터리가 방전되는지 확인한다 |
| 7 | `EMS Energy Policy`를 CHARGE_FROM_SOLAR로 바꾸고 `Apply Changes`를 누른다 | | 2초 안에 터미널 1에 `set_ems_energy_policy() energy policy: 6 notification sent`, `send_pcs_command() pcs_mode[...]` 로그가 출력되는지 확인한다<br>Web HMI `Monitoring > Site Info` 화면에서 배터리가 PV 전력으로만 충전되고, 계통 수입이 부하 전력(최대 2000 W)을 넘지 않는지 확인한다 |
| 8 | `EMS Energy Policy`를 CHARGE_FROM_SOLAR_AND_GRID로 바꾸고 `Apply Changes`를 누른다 | | 2초 안에 터미널 1에 `set_ems_energy_policy() energy policy: 7 notification sent`, `send_pcs_command() pcs_mode[...]` 로그가 출력되는지 확인한다<br>Web HMI `Monitoring > Site Info` 화면에서 배터리가 PV와 계통 전력으로 충전되는지 확인한다 |
| 9 | `EMS Energy Policy`를 그대로 두고 `Apply Changes`를 다시 누른다 | | 터미널 1에 `send_pcs_command()` 로그가 다시 출력되지 않는지 확인한다 |
| 10 | 터미널 2를 열고 장비에 SSH로 접속해 Web HMI에 없는 정책 값 2를 넣는다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-1101 -t 'emsp/energy_dispatcher/sqa_tester/req/update_energy_settings' -m '{"records":[{"key":"EMS_Energy_Policy","value":"2"}]}'` | | 터미널 1에 `set_ems_energy_policy() fail : wrong policy value (2)` 로그가 출력되는지 확인한다 |

## SRS 보강 요청

| 규칙 | 부족한 내용 | 필요한 보강 |
|---|---|---|

## 기존 TC 비교

> 아래 표는 단순화 전(TC 2개, 31스텝) 기준 비교. 단순화 후 G2T-2748과의 차이: 정책 5 제외, 변경마다 로그(`send_pcs_command`) 확인, 같은 정책 재적용 확인 방법(로그) 추가.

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
