# AGSRS-683 Energy Control During Software Update

| 항목 | 값 |
|---|---|
| SRS | AGSRS-683 [SRS][SID0601] Energy Control During Software Update |
| Epic | AGSRS-341 [SysRS][SID0601] Energy Policy Operation |
| Feature | AGSRS-121 [SID0600]Energy Control |
| Test Case 필드 | Required |
| 기존 연결 TC | G2T-2818 |
| 상태 | 검토 중 |

> 사람이 직접 시험하는 흐름: 터미널 1 로그, 터미널 2 응답 구독, 터미널 3 명령. 정책·Engineer 설정은 Web HMI, 업데이트 신호는 `mosquitto_pub`(SRS 검증 방법 예시).
> REQ-46은 SRS 검증 표의 VPP 대신 Web HMI로 켤 수 있는 Engineer로 확인한다 (REQ-46에 Engineer 포함, 개발 테스트 EWP-3078도 Engineer·Pre-PTO 사용).

## TC 1

| 항목 | 값 |
|---|---|
| 제목 | [AC GEN2][Energy Control][Energy Policy Operation] Energy Control During Software Update |
| 검증 REQ | REQ-SID0601-45 ~ REQ-SID0601-52 |
| Level1 Category | Energy Control |
| Gen2 Project | ALL |
| Priority | High |
| Priority 근거 | 업데이트 중 정지·업데이트 후 복귀 실패 시 주요 기능(에너지 제어) 오류, 재부팅·수동 재설정으로 우회 가능하나 불편함 큼 |
| G2T | G2T-2856 |

| # | Action | Data | Expected Result |
|---|---|---|---|
| 1 | 터미널 1을 열고 장비에 SSH로 접속한다 | |  |
| 2 | energy_dispatcher 로그를 띄운다: `journalctl -b -f --no-pager \| grep -a '\[ED\]'` | |  |
| 3 | 터미널 2를 열고 장비에 SSH로 접속한다 | |  |
| 4 | 응답을 구독한다: `mosquitto_sub -h localhost -V mqttv5 -F '%U %t %p' -t 'emsp/sqa_tester/+/res/#'` | |  |
| 5 | 터미널 3을 열고 장비에 SSH로 접속한다 | |  |
| 6 | PC 브라우저에서 Web HMI에 로그인하고 `Configuration > Basic power control > Power Control`로 이동한다 | |  |
| 7 | Battery 충방전 limit를 제한한다 (계통 수입·수출 5000 W 이내, SKILL 6-5) | | |
| 8 | `EMS Energy Policy`를 SELF_CONSUMPTION로 바꾸고 `Apply Changes`를 누른다 | | 터미널 1에 `send_pcs_command() pcs_mode[...]`(AUTO) 로그가 출력되는지 확인한다 |
| 9 | 터미널 3에서 업데이트 준비 확인을 보낸다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-1701 -t 'emsp/energy_dispatcher/sqa_tester/req/app_ready_status' -m '{"trigger_type":"sqa","metadata":{}}'` | | 터미널 1에 `Sending NOP command to MCU...`, `Energy scheduler stopped`, `Update readiness check PASSED` 로그가 출력되고, 터미널 2에 `"is_ready":true` 응답이 출력되는지 확인한다 |
| 10 | 터미널 3에서 같은 명령을 한 번 더 보낸다 (방향키 `↑` 후 `Enter`) | | 터미널 2에 `"is_ready":false`와 `reason`(사유)이 담긴 응답이 출력되는지 확인한다 |
| 11 | Web HMI에서 `EMS Energy Policy`를 MANUAL_CHARGE로 바꾸고 `Apply Changes`를 누른다 | | 터미널 1에 `UPDATE IN PROGRESS - Ignoring PCS command change` 로그가 출력되고 `send_pcs_command()` 로그는 출력되지 않는지 확인한다 |
| 12 | Web HMI에서 `EMS Energy Policy`를 SELF_CONSUMPTION로 바꾸고 `Apply Changes`를 누른다 | |  |
| 13 | [확인 필요] 터미널 3에서 `update_start`(`ack_required:true`)를 보낸다 (SRS에 명령 없음) | | [확인 필요] ACK가 송신되는지 확인한다 |
| 14 | 터미널 3에서 업데이트 종료 알림을 보낸다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -t 'emsp/energy_dispatcher/sqa_tester/noti/update_end' -m '{"trigger_type":"sqa","result":"success"}'` | | 터미널 1에 `UPDATE_END received - restoring normal operation`, `Energy scheduler restarted` 로그와 2초 안에 `send_pcs_command() pcs_mode[...]`(AUTO) 로그가 출력되는지 확인한다 |
| 15 | Web HMI에서 `Engineer Control Mode`를 Enable로 바꾸고 `Apply Changes`를 누른다 | |  |
| 16 | 터미널 3에서 업데이트 준비 확인을 보낸다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-1701 -t 'emsp/energy_dispatcher/sqa_tester/req/app_ready_status' -m '{"trigger_type":"sqa","metadata":{}}'` | | 터미널 2에 `"is_ready":true` 응답이 출력되고, `warnings`에 Engineer 제어가 들어 있는지 확인한다 |
| 17 | 터미널 3에서 업데이트 종료 알림을 보낸다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -t 'emsp/energy_dispatcher/sqa_tester/noti/update_end' -m '{"trigger_type":"sqa","result":"success"}'` | | 터미널 1에 `UPDATE_END received - restoring normal operation` 로그가 출력되는지 확인한다 |
| 18 | Web HMI에서 `Engineer Control Mode`를 Disable로 바꾸고 `Apply Changes`를 누른다 | |  |
| 19 | 터미널 3에서 업데이트 준비 확인을 보낸다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-1701 -t 'emsp/energy_dispatcher/sqa_tester/req/app_ready_status' -m '{"trigger_type":"sqa","metadata":{}}'` | | 터미널 1에 `Sending NOP command to MCU...`, `Energy scheduler stopped`, `Update readiness check PASSED` 로그가 출력되고, 터미널 2에 `"is_ready":true` 응답이 출력되는지 확인한다 |
| 20 | 종료 알림을 보내지 않고 30분 기다린다 | | 30분 뒤 터미널 1에 업데이트 모드 해제 로그, `Energy scheduler restarted`, `send_pcs_command() pcs_mode[...]`(AUTO) 로그가 출력되는지 확인한다 |
| 21 | 터미널 1, 2에서 `Ctrl+C`로 로그·구독을 종료한다 | |  |

## TC 2

| 항목 | 값 |
|---|---|
| 제목 | [AC GEN2][Energy Control][Energy Policy Operation] 실제 SW 업데이트 중 PCS 정지·복귀 확인 |
| 검증 REQ | SRS 검증 방법 표 '전체' (실제 SW 업데이트) |
| Level1 Category | Energy Control |
| Gen2 Project | ALL |
| Priority | High |
| Priority 근거 | 실제 업데이트 후 PCS 복귀 실패 시 주요 기능(에너지 제어) 오류, 재부팅·수동 재설정으로 우회 가능하나 불편함 큼 |
| G2T | G2T-2857 |

| # | Action | Data | Expected Result |
|---|---|---|---|
| 1 | 터미널 1을 열고 장비에 SSH로 접속한다 | |  |
| 2 | energy_dispatcher 로그를 띄운다: `journalctl -b -f --no-pager \| grep -a '\[ED\]'` | |  |
| 3 | PC 브라우저에서 Web HMI에 로그인하고 `Configuration > Basic power control > Power Control`로 이동한다 | |  |
| 4 | Battery 충방전 limit를 제한한다 (계통 수입·수출 5000 W 이내, SKILL 6-5) | | |
| 5 | `EMS Energy Policy`를 SELF_CONSUMPTION로 바꾸고 `Apply Changes`를 누른다 | | 터미널 1에 `send_pcs_command() pcs_mode[...]`(AUTO) 로그가 출력되는지 확인한다 |
| 6 | [확인 필요] Web HMI의 SW 업데이트 화면으로 이동한다 (경로 미수집) | |  |
| 7 | [확인 필요] 업데이트할 SW를 선택하고 업데이트를 시작한다 | | 터미널 1에 `Sending NOP command to MCU...`, `Energy scheduler stopped` 로그가 출력되는지 확인한다 |
| 8 | 업데이트가 끝날 때까지 기다린다 | | 업데이트가 끝나면 터미널 1에 `UPDATE_END received - restoring normal operation`, `Energy scheduler restarted`, `send_pcs_command() pcs_mode[...]`(AUTO) 로그가 출력되는지 확인한다 |
| 9 | 터미널 1에서 `Ctrl+C`로 로그를 종료한다 | |  |

## SRS 보강 요청

| TC | 규칙 | 부족한 내용 | 필요한 보강 |
|---|---|---|---|
| 1 | 6 | REQ-49 `update_start`(`ack_required`) 발행 명령과 ACK가 나가는 토픽·형식이 검증 방법 예시에 없음 | 발행 명령어 예시와 ACK 확인 방법(구독 토픽·기대 메시지) |
| 1 | 6 | REQ-46 검증 표는 VPP 적용 중 시험인데 VPP를 켜는 방법이 없음 | VPP 적용 방법, 또는 Engineer로 시험해도 되는지 (초안은 Engineer) |
| 1 | 6 | REQ-50 "활성 TOU 구간 중" 조건을 만드는 방법이 없음 | TOU 스케줄 등록 방법 (초안은 정책 운전 경우만 확인) |
| 1 | 6 | REQ-51·52 업데이트 모드 해제(30분 자동 해제 포함) 로그 문구가 없음 | 기대 로그 문구 |

## 기존 TC 비교

- 기존 TC: G2T-2818 (사람 작성, 6스텝, 폴더 `/Gen2 - Embedded/Energy Control/Energy Policy Operation`, 제목 동일)

| # | 차이 | 내 TC | 기존 TC | 판단 |
|---|---|---|---|---|
| 1 | 준비 확인·종료 알림 | SRS 예시 명령을 스텝에 그대로 | 30분 스텝에만 명령, 나머지는 "MQTT로 발행" | 내 TC (처음 보는 사람도 수행) |
| 2 | REQ-48 업데이트 중 정책 변경 | Web HMI에서 변경 → 무시 로그 | 없음 | 내 TC |
| 3 | REQ-50 `update_end` 후 2초 안 복귀 | 로그로 확인 | 없음 | 내 TC |
| 4 | REQ-46 적용 중 제어 | Engineer (Web HMI) | VPP (켜는 방법 없음) | 확인 필요 (보강 요청) |
| 5 | REQ-49 ACK | `[확인 필요]` | Data "확인 필요" | 둘 다 미정 (보강 요청) |
| 6 | 실제 SW 업데이트 | 별도 TC 2 | 1스텝 | 조건이 크게 달라 분리 (규칙 1) |
