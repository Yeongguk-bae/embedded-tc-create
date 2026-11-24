# AGSRS-495 Periodic Report Start/Stop Command Handling

| 항목 | 값 |
|---|---|
| SRS | AGSRS-495 [SRS][SID1102] Periodic Report Start/Stop Command Handling |
| Epic | AGSRS-493 [SysRS][SID1102] Periodic Real-time Monitoring Report to Cloud |
| Feature | AGSRS-482 [SID1100] Real-time monitor |
| Test Case 필드 | Required |
| 기존 연결 TC | G2T-2791 (사용자 결정으로 중복 허용, 신규 검토 TC 작성) |
| 상태 | 검토 중 |

> 조작 방식: 모바일 앱 / Fleet Manager 조작 절차가 SRS에 없고 `docs/ui-paths.md`에도 없어, SRS 검증 방법 예시의 `mosquitto_pub`·로그로 확인한다 (6-1 근거 4).
> Happy case만 작성하므로 REQ-SID1102-14(잘못된 요청 경고 로그)와 `예외` 행(`interval` 포함 start)은 제외한다.
> 터미널 4개: 터미널 1 로그, 터미널 2 응답 구독, 터미널 3 클라우드로 나가는 주기 보고 구독, 터미널 4 명령 발행.

## TC 1

| 항목 | 값 |
|---|---|
| 제목 | [AC GEN2][Real-time monitor][Periodic Real-time Monitoring Report to Cloud] Periodic Report Start/Stop Command Handling |
| 검증 REQ | REQ-SID1102-01 ~ REQ-SID1102-06 |
| Level1 Category | Real-time monitor |
| Gen2 Project | ALL |
| Priority | Medium |
| Priority 근거 | start/stop 처리 실패 시 모바일 앱·Fleet Manager 실시간 화면 갱신만 영향, 에너지 제어에는 영향 없음 (주요 기능 아닌 일반 기능 오류) |
| G2T | G2T-2862 |

| # | Action | Data | Expected Result |
|---|---|---|---|
| 1 | 터미널 1을 열고 장비에 SSH로 접속한다 | |  |
| 2 | realtime_monitor 로그를 띄운다: `journalctl -b -f --no-pager \| grep -a '\[RT\]'` | |  |
| 3 | 터미널 2를 열고 장비에 SSH로 접속한다 | |  |
| 4 | 응답을 구독한다: `mosquitto_sub -h localhost -V mqttv5 -F '%U %t %p' -t 'emsp/sqa_tester/+/res/#'` | |  |
| 5 | 터미널 3을 열고 장비에 SSH로 접속한다 | |  |
| 6 | 클라우드로 나가는 주기 보고를 구독한다: `mosquitto_sub -h localhost -V mqttv5 -F '%U %t %p' -t 'emsp/+/realtime_monitor/req/send_d2c_message'` | |  |
| 7 | 터미널 4를 열고 장비에 SSH로 접속한다 | |  |
| 8 | 터미널 4에서 주기 보고를 stop해 시작 상태를 정리한다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0401 -t 'emsp/realtime_monitor/sqa_tester/req/set_periodic_realtime_monitoring_data' -m '{"command":"stop"}'` | | 터미널 2에 `NONE` 응답이 출력되는지 확인한다 |
| 9 | 터미널 4에서 start를 보낸다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0402 -t 'emsp/realtime_monitor/sqa_tester/req/set_periodic_realtime_monitoring_data' -m '{"command":"start"}'` | | 터미널 2에 `NONE` 응답이 출력되고, 터미널 1에 `Periodic realtime monitoring (start): duration_minutes=15, interval_seconds=3` 후 3초마다 `Periodic : Generated ...` 로그가 출력되며, 터미널 3에 주기 보고가 3초 간격으로 출력되는지 확인한다 |
| 10 | 보고가 진행 중인 상태에서 터미널 4에서 start를 다시 보낸다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0403 -t 'emsp/realtime_monitor/sqa_tester/req/set_periodic_realtime_monitoring_data' -m '{"command":"start"}'` | | 터미널 2에 `NONE` 응답이 출력되고, 터미널 1에 새 `(start)` 로그 후 이전 보고의 `Periodic realtime monitoring thread finished` 로그가 출력되며, 이후 터미널 3의 보고가 3초에 한 건씩만 출력되는지 확인한다 |
| 11 | 터미널 4에서 stop을 보낸다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0404 -t 'emsp/realtime_monitor/sqa_tester/req/set_periodic_realtime_monitoring_data' -m '{"command":"stop"}'` | | 터미널 2에 `NONE` 응답이 출력되고, 터미널 1에 `[periodic_rt] stop ...` → `Periodic realtime monitoring thread finished` 로그가 출력되며, 이후 터미널 3에 보고가 출력되지 않는지 확인한다 |
| 12 | 보고가 없는 상태에서 터미널 4에서 stop을 다시 보낸다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0405 -t 'emsp/realtime_monitor/sqa_tester/req/set_periodic_realtime_monitoring_data' -m '{"command":"stop"}'` | | 터미널 2에 `NONE` 응답이 출력되고, 터미널 1에 `[periodic_rt] stop ...` 로그가 출력되며 오류 로그가 없는지 확인한다 |
| 13 | 터미널 4에서 대문자 START를 보낸다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0406 -t 'emsp/realtime_monitor/sqa_tester/req/set_periodic_realtime_monitoring_data' -m '{"command":"START"}'` | | 터미널 2에 `NONE` 응답이 출력되고, start와 같이 터미널 1에 `(start)` 로그, 터미널 3에 3초 간격 보고가 출력되는지 확인한다 |
| 14 | 터미널 4에서 대소문자가 섞인 Stop을 보낸다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0407 -t 'emsp/realtime_monitor/sqa_tester/req/set_periodic_realtime_monitoring_data' -m '{"command":"Stop"}'` | | 터미널 2에 `NONE` 응답이 출력되고, stop과 같이 터미널 1에 `[periodic_rt] stop ...` 로그가 출력되며 이후 터미널 3에 보고가 출력되지 않는지 확인한다 |
| 15 | 터미널 4에서 start 직후 stop을 연달아 보낸다 (아래 한 줄을 그대로 입력한다): `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0408 -t 'emsp/realtime_monitor/sqa_tester/req/set_periodic_realtime_monitoring_data' -m '{"command":"start"}'; mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0409 -t 'emsp/realtime_monitor/sqa_tester/req/set_periodic_realtime_monitoring_data' -m '{"command":"stop"}'` | | 터미널 2에 두 요청 모두 `NONE` 응답이 출력되고, 마지막 상태가 stop이라 터미널 3에 이후 보고가 출력되지 않는지 확인한다 |
| 16 | 터미널 1, 2, 3에서 `Ctrl+C`로 로그·구독을 종료한다 | |  |

## SRS 보강 요청

| TC | 규칙 | 부족한 내용 | 필요한 보강 |
|---|---|---|---|
| 1 | 6-1 | REQ-01·02·03·05·06 확인 수단인 모바일 앱 / Fleet Manager의 실시간 화면 진입·종료 조작 절차와 갱신 확인 방법이 없음 | 실시간 화면 진입 경로와 화면 갱신(약 3초) 확인 방법 (현재 초안은 MQTT 명령으로 대체) |
| 1 | 6 | REQ-06 start·stop을 "100 ms 이내" 연속 발행하는 방법이 검증 방법 예시에 없음 (`pub start; pub stop` 한 줄이 100 ms 이내라는 보장 없음) | 100 ms 이내 연속 발행을 보장하는 명령 또는 허용 지연 |

## 기존 TC 비교

- 기존 TC: G2T-2791 (폴더 `/Gen2 - Embedded`, 제목 `[AC GEN2][Real-time Monitoring Data Query] Periodic Report Start/Stop Command Handling`)

| # | 차이 | 내 TC | 기존 TC | 판단 |
|---|---|---|---|---|
| 1 | 스텝 내용 | 명령어·기대 로그·응답을 단계별로 작성 | SRS 검증 표 문구 위주 (명령어는 마지막 스텝에 CMD 형식만) | 내 TC (처음 보는 사람도 수행) |
| 2 | 제목 | Feature `Real-time monitor`, Epic `Periodic Real-time Monitoring Report to Cloud` | Epic 자리에 `Real-time Monitoring Data Query` (SRS의 실제 Epic은 SID1102) | 내 TC (규칙 2번) |
