# AGSRS-676 Periodic Report Transmission

| 항목 | 값 |
|---|---|
| SRS | AGSRS-676 [SRS][SID1102] Periodic Report Transmission |
| Epic | AGSRS-493 [SysRS][SID1102] Periodic Real-time Monitoring Report to Cloud |
| Feature | AGSRS-482 [SID1100] Real-time monitor |
| Test Case 필드 | Required |
| 기존 연결 TC | G2T-2747 (사용자 결정으로 중복 허용, 신규 검토 TC 작성) |
| 상태 | 검토 중 |

> 조작 방식: 모바일 앱 / Fleet Manager 조작 절차와 Web HMI 실시간 화면 경로 근거가 없어 SRS 검증 방법 예시의 `mosquitto_pub`·로그로 확인한다 (6-1 근거 4).
> Happy case만 작성하므로 `예외` 행(보고 중 realtime_monitor 재시작)은 제외한다.
> 시험 조건이 달라 3개 TC로 나눈다: TC 1 전송 간격·형식·stop 중지·로그, TC 2 15분 자동 종료(약 16분 소요), TC 3 realtime_monitor 종료 시 중지.
> 터미널 3개: 터미널 1 로그, 터미널 2 클라우드로 나가는 주기 보고 구독, 터미널 3 명령 발행. 형식 비교(REQ-09)에는 응답 구독 터미널이 필요해 TC 1에서 터미널 4를 쓴다.

## TC 1

| 항목 | 값 |
|---|---|
| 제목 | [AC GEN2][Real-time monitor][Periodic Real-time Monitoring Report to Cloud] Periodic Report 즉시·3초 간격 전송 및 stop 중지 확인 |
| 검증 REQ | REQ-SID1102-07, 08, 09, 11, 13(stop), 15 |
| Level1 Category | Real-time monitor |
| Gen2 Project | ALL |
| Priority | Medium |
| Priority 근거 | 주기 보고 전송이 틀리면 모바일 앱·Fleet Manager 실시간 화면만 영향, 에너지 제어에는 영향 없음 (주요 기능 아닌 일반 기능 오류) |
| G2T | G2T-2867 |

| # | Action | Data | Expected Result |
|---|---|---|---|
| 1 | 터미널 1을 열고 장비에 SSH로 접속한다 | |  |
| 2 | realtime_monitor 로그를 띄운다: `journalctl -b -f --no-pager \| grep -a '\[RT\]'` | |  |
| 3 | 터미널 2를 열고 장비에 SSH로 접속한다 | |  |
| 4 | 클라우드로 나가는 주기 보고를 구독한다: `mosquitto_sub -h localhost -V mqttv5 -F '%U %t %p' -t 'emsp/+/realtime_monitor/req/send_d2c_message'` | |  |
| 5 | 터미널 3을 열고 장비에 SSH로 접속한다 | |  |
| 6 | 터미널 3에서 발행 직전 시각을 기록하고 start를 보낸다 (아래 한 줄을 그대로 입력한다): `date +%s.%N; mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0501 -t 'emsp/realtime_monitor/sqa_tester/req/set_periodic_realtime_monitoring_data' -m '{"command":"start"}'` | | 터미널 2의 첫 보고 수신 시각과 터미널 3에 출력된 발행 직전 시각의 차이가 1초 이내이고, 이후 보고 간격이 3초 ± 1초인지 확인한다 |
| 7 | 터미널 2의 보고 내용을 확인한다 | | 보고 payload의 `message_type`이 `ReportRealtimeTelemetry`인지 확인한다 |
| 8 | 터미널 1의 로그를 확인한다 | | 3초마다 `Periodic : Generated realtime monitoring data: {...}` 로그에 보고 데이터 전체가 남는지 확인한다 |
| 9 | 터미널 4를 열고 장비에 SSH로 접속한다 | |  |
| 10 | 터미널 4에서 응답을 구독한다: `mosquitto_sub -h localhost -V mqttv5 -F '%U %t %p' -t 'emsp/sqa_tester/+/res/#'` | |  |
| 11 | 터미널 3에서 조회 요청을 보낸다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0502 -t 'emsp/realtime_monitor/sqa_tester/req/get_realtime_monitoring_data' -m '{}'` | | 터미널 4 응답의 `eventTime`·`points` 형식이 터미널 2 보고의 `message`(데이터 문자열)와 같은 형식인지 확인한다 |
| 12 | 터미널 3에서 stop을 보낸다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0503 -t 'emsp/realtime_monitor/sqa_tester/req/set_periodic_realtime_monitoring_data' -m '{"command":"stop"}'` | | 터미널 2에 stop 이후 보고가 출력되지 않는지 확인한다 |
| 13 | 종료 로그를 확인한다 (터미널 3): `journalctl -b --no-pager \| grep -a '\[RT\]' \| grep -a 'thread finished'` | | `Periodic realtime monitoring thread finished` 로그가 있는지 확인한다 |
| 14 | 터미널 1, 2, 4에서 `Ctrl+C`로 로그·구독을 종료한다 | |  |

## TC 2

| 항목 | 값 |
|---|---|
| 제목 | [AC GEN2][Real-time monitor][Periodic Real-time Monitoring Report to Cloud] Periodic Report 15분 후 자동 종료 확인 |
| 검증 REQ | REQ-SID1102-10, REQ-SID1102-13(15분 만료) |
| Level1 Category | Real-time monitor |
| Gen2 Project | ALL |
| Priority | Medium |
| Priority 근거 | 15분 후 종료되지 않으면 불필요한 보고가 계속되나 실시간 화면 외 서비스 이용에는 지장 없음 (주요 기능 아닌 일반 기능 오류) |
| G2T | G2T-2868 |

| # | Action | Data | Expected Result |
|---|---|---|---|
| 1 | 터미널 1을 열고 장비에 SSH로 접속한다 | |  |
| 2 | realtime_monitor 로그를 띄운다: `journalctl -b -f --no-pager \| grep -a '\[RT\]'` | |  |
| 3 | 터미널 2를 열고 장비에 SSH로 접속한다 | |  |
| 4 | 클라우드로 나가는 주기 보고를 구독한다: `mosquitto_sub -h localhost -V mqttv5 -F '%U %t %p' -t 'emsp/+/realtime_monitor/req/send_d2c_message'` | |  |
| 5 | 터미널 3을 열고 장비에 SSH로 접속한다 | |  |
| 6 | 터미널 3에서 발행 직전 시각을 기록하고 start를 보낸다 (아래 한 줄을 그대로 입력한다): `date +%s.%N; mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0504 -t 'emsp/realtime_monitor/sqa_tester/req/set_periodic_realtime_monitoring_data' -m '{"command":"start"}'` | | 터미널 2에 주기 보고가 출력되기 시작하는지 확인한다 |
| 7 | start 후 16분 동안 아무 명령도 보내지 않고 기다린다 | | 터미널 2의 마지막 보고 시각이 start 발행 시각으로부터 15분 이하이고 그 이후 보고가 없는지 확인한다 |
| 8 | 터미널 1의 로그를 확인한다 | | 15분 경과 시점에 `Periodic realtime monitoring thread finished` 로그가 출력되는지 확인한다 |
| 9 | 터미널 1, 2에서 `Ctrl+C`로 로그·구독을 종료한다 | |  |

## TC 3

| 항목 | 값 |
|---|---|
| 제목 | [AC GEN2][Real-time monitor][Periodic Real-time Monitoring Report to Cloud] realtime_monitor 종료 시 Periodic Report 중지 확인 |
| 검증 REQ | REQ-SID1102-12, REQ-SID1102-13(앱 종료) |
| Level1 Category | Real-time monitor |
| Gen2 Project | ALL |
| Priority | Medium |
| Priority 근거 | 앱 종료 후에도 보고가 남으면 비정상이나 실시간 화면 외 서비스 이용에는 지장 없음 (주요 기능 아닌 일반 기능 오류) |
| G2T | G2T-2869 |

| # | Action | Data | Expected Result |
|---|---|---|---|
| 1 | 터미널 1을 열고 장비에 SSH로 접속한다 | |  |
| 2 | realtime_monitor 로그를 띄운다: `journalctl -b -f --no-pager \| grep -a '\[RT\]'` | |  |
| 3 | 터미널 2를 열고 장비에 SSH로 접속한다 | |  |
| 4 | 클라우드로 나가는 주기 보고를 구독한다: `mosquitto_sub -h localhost -V mqttv5 -F '%U %t %p' -t 'emsp/+/realtime_monitor/req/send_d2c_message'` | |  |
| 5 | 터미널 3을 열고 장비에 SSH로 접속한다 | |  |
| 6 | 터미널 3에서 start를 보낸다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0505 -t 'emsp/realtime_monitor/sqa_tester/req/set_periodic_realtime_monitoring_data' -m '{"command":"start"}'` | | 터미널 2에 주기 보고가 3초 간격으로 출력되는지 확인한다 |
| 7 | [확인 필요] 터미널 3에서 realtime_monitor를 종료한다 (SRS에 종료 명령 없음) | | 종료 이후 터미널 2에 보고가 출력되지 않고, 터미널 1에 주기 보고 종료 로그가 출력되는지 확인한다 |
| 8 | [확인 필요] realtime_monitor를 다시 시작한다 (SRS에 시작 명령 없음) | |  |
| 9 | 터미널 1, 2에서 `Ctrl+C`로 로그·구독을 종료한다 | |  |

## SRS 보강 요청

| TC | 규칙 | 부족한 내용 | 필요한 보강 |
|---|---|---|---|
| 3 | 6 | REQ-12 realtime_monitor를 종료하는 명령과 종료 후 복구(재시작) 명령이 없음 | 종료·재시작 명령 (예: `systemctl stop/start` 서비스 이름) |
| 3 | 6 | 앱 종료 시 주기 보고 종료 로그의 문구가 없음 (REQ-13) | 기대 로그 문구 |
| 1 | 6 | REQ-08 `message_type` 확인용 payload 예시(보고 한 건의 실제 출력 형식)가 없음 | 보고 payload 예시 |
| 1 | 6-1 | 확인 수단인 모바일 앱 / Fleet Manager 실시간 화면 진입과 Web HMI 비교(REQ-09) 절차·경로가 없음 | 실시간 화면 경로 (초안은 MQTT·로그로 확인) |
| 2 | 6 | REQ-10 "15분 이하"의 상대 시각 비교 방법이 없음 (`date +%s.%N`은 epoch 초라 보고 시각 `%U`와 형식이 다름) | 시각 비교 방법 (예: `%U` 형식에 맞춘 기록 방법) |

## 기존 TC 비교

- 기존 TC: G2T-2747 (폴더 `/Gen2 - Embedded`, 제목 `[AC GEN2][Real-time monitor][Periodic Report] Periodic Report Transmission`)

| # | 차이 | 내 TC | 기존 TC | 판단 |
|---|---|---|---|---|
| 1 | 구성 | 시험 조건별 3개 TC로 분리 (15분 대기·앱 종료는 따로) | TC 1개, SRS 문구 위주 | 내 TC (규칙 1) |
| 2 | 스텝 내용 | 명령어·기대 로그를 단계별로 작성 | 명령어 없음 | 내 TC (처음 보는 사람도 수행) |
| 3 | 제목 중분류 | Epic 이름 `Periodic Real-time Monitoring Report to Cloud` | `Periodic Report` | 내 TC (규칙 2번) |
