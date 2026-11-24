# AGSRS-675 Monitoring Point Values

| 항목 | 값 |
|---|---|
| SRS | AGSRS-675 [SRS][SID1101] Monitoring Point Values |
| Epic | AGSRS-483 [SysRS][SID1101] Real-time Monitoring Data Query |
| Feature | AGSRS-482 [SID1100] Real-time monitor |
| Test Case 필드 | Required |
| 기존 연결 TC | G2T-2789 (사용자 결정으로 중복 허용, 신규 검토 TC 작성) |
| 상태 | 검토 중 |

> 조작 방식: Web HMI·`docs/ui-paths.md`에 근거가 없어 SRS 검증 방법 예시의 `mosquitto_pub`·로그로 확인한다 (6-1 근거 4). 값 확인은 조회 요청(`get_realtime_monitoring_data`) 응답으로 한다.
> Happy case만 작성하므로 REQ-SID1101-18(오류 로그)과 `예외` 행(값 미주입 기동, 항목 누락, 배열 value, 장치 연결 끊김)은 제외한다.
> TC 1·3은 실험실 실물 운전 기준이다. TC 1은 측정값을 주입하지 않고 device_manager 실측 telemetry와 조회 응답을 비교하고, TC 3은 `network_info` 주입 대신 네트워크를 실제로 전환한다 (SKILL 6-4, 리뷰 지적 2026-11-24).
> 시험 조건이 달라 3개 TC로 나눈다: TC 1 장치 측정값·계산식, TC 2 시스템 상태 DB 값, TC 3 `networkType`. 공통으로 터미널 1 로그, 터미널 2 응답 구독, 터미널 3 명령 발행.

## TC 1

| 항목 | 값 |
|---|---|
| 제목 | [AC GEN2][Real-time monitor][Real-time Monitoring Data Query] Telemetry 측정값·계산식 반영 확인 |
| 검증 REQ | REQ-SID1101-11, REQ-SID1101-13, REQ-SID1101-16 |
| Level1 Category | Real-time monitor |
| Gen2 Project | ALL |
| Priority | Medium |
| Priority 근거 | 측정값·계산 지표가 틀리면 실시간 화면의 값이 부정확하나 에너지 제어에는 영향 없음 (주요 기능 아닌 일반 기능 오류) |
| G2T | G2T-2864 |

| # | Action | Data | Expected Result |
|---|---|---|---|
| 1 | 터미널 1을 열고 장비에 SSH로 접속한다 | |  |
| 2 | realtime_monitor 로그를 띄운다: `journalctl -b -f --no-pager \| grep -a '\[RT\]'` | |  |
| 3 | 터미널 2를 열고 장비에 SSH로 접속한다 | |  |
| 4 | 응답을 구독한다: `mosquitto_sub -h localhost -V mqttv5 -F '%U %t %p' -t 'emsp/sqa_tester/+/res/#'` | |  |
| 5 | 터미널 3을 열고 장비에 SSH로 접속한다 | |  |
| 6 | 실측 부하·MI·외부 PV 전력을 구독한다: `mosquitto_sub -h localhost -V mqttv5 -t 'emsp/realtime_monitor/device_manager/noti/telemetry' \| grep -oE '(Tot_Load|MI|Ext_PV)_Active_Power"[^}]*'` | | 터미널 3에 실측 값이 출력되는지 확인한다 |
| 7 | 터미널 4를 열고 장비에 SSH로 접속한다 | |  |
| 8 | 터미널 4에서 조회 요청을 보낸다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0301 -t 'emsp/realtime_monitor/sqa_tester/req/get_realtime_monitoring_data' -m '{}'` | | 터미널 2 응답의 `points.load_200_W`가 터미널 3의 최신(2초 안) `Tot_Load_Active_Power`와 같은지, `points.pv_200_W`가 `MI_Active_Power` + `Ext_PV_Active_Power`, `points.extpv_200_W`가 `Ext_PV_Active_Power`(없으면 0)와 같은지 확인한다 |
| 9 | 터미널 4에서 조회 응답 로그의 마지막 줄을 확인한다: `journalctl -b --no-pager \| grep -a '\[RT\]' \| grep -a 'GET : Generated' \| tail -1` | | 로그의 모든 `points` 값이 숫자(number)인지 확인한다 (상태 지표 포함) |
| 10 | 터미널 1~3에서 `Ctrl+C`로 로그·구독을 종료한다 | |  |

## TC 2

| 항목 | 값 |
|---|---|
| 제목 | [AC GEN2][Real-time monitor][Real-time Monitoring Data Query] 시스템 상태 DB 값 반영 확인 |
| 검증 REQ | REQ-SID1101-12 |
| Level1 Category | Real-time monitor |
| Gen2 Project | ALL |
| Priority | Medium |
| Priority 근거 | DB 상태 값이 반영되지 않으면 실시간 화면의 상태 표시가 틀리나 에너지 제어에는 영향 없음 (주요 기능 아닌 일반 기능 오류) |
| G2T | G2T-2865 |

| # | Action | Data | Expected Result |
|---|---|---|---|
| 1 | 터미널 1을 열고 장비에 SSH로 접속한다 | |  |
| 2 | realtime_monitor 로그를 띄운다: `journalctl -b -f --no-pager \| grep -a '\[RT\]'` | |  |
| 3 | 터미널 2를 열고 장비에 SSH로 접속한다 | |  |
| 4 | 응답을 구독한다: `mosquitto_sub -h localhost -V mqttv5 -F '%U %t %p' -t 'emsp/sqa_tester/+/res/#'` | |  |
| 5 | 터미널 3을 열고 장비에 SSH로 접속한다 | |  |
| 6 | 터미널 3에서 현재 DB 값을 확인한다: `sqlite3 /edge/db/edge_storage.db "SELECT key,value FROM persistent_state WHERE key='emmc_life_avg';"` | | `emmc_life_avg`의 현재 값이 출력되는지 확인한다 (원래 값으로 되돌릴 때 쓰므로 적어 둔다) |
| 7 | 터미널 3에서 DB 값을 7로 바꾼다 (sqlite3로 직접 고치면 변경 알림이 나가지 않으므로 db_manager 요청을 쓴다): `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0302 -t 'emsp/db_manager/sqa_tester/req/update_records' -m '{"db":"edge_storage.db","table":"persistent_state","records":[{"key":"emmc_life_avg","value":"7"}]}'` | |  |
| 8 | 터미널 3에서 조회 요청을 보낸다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0303 -t 'emsp/realtime_monitor/sqa_tester/req/get_realtime_monitoring_data' -m '{}'` | | 터미널 2 응답의 `points.eMMC_Life`가 7인지 확인한다 |
| 9 | 터미널 3에서 DB 값을 6번에서 적어 둔 원래 값으로 되돌린다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0304 -t 'emsp/db_manager/sqa_tester/req/update_records' -m '{"db":"edge_storage.db","table":"persistent_state","records":[{"key":"emmc_life_avg","value":"<원래 값>"}]}'` | |  |
| 10 | 터미널 1, 2에서 `Ctrl+C`로 로그·구독을 종료한다 | |  |

## TC 3

| 항목 | 값 |
|---|---|
| 제목 | [AC GEN2][Real-time monitor][Real-time Monitoring Data Query] networkType 값 확인 |
| 검증 REQ | REQ-SID1101-14, REQ-SID1101-15 |
| Level1 Category | Real-time monitor |
| Gen2 Project | ALL |
| Priority | Medium |
| Priority 근거 | 네트워크 종류 표시가 틀려도 실시간 화면의 표시 정보만 틀리고 서비스 이용·에너지 제어에는 지장 없음 (Low에 가까우나 모든 보고에 공통 포함되는 지표라 Medium) |
| G2T | G2T-2866 |

| # | Action | Data | Expected Result |
|---|---|---|---|
| 1 | 터미널 1을 열고 장비에 SSH로 접속한다 | |  |
| 2 | realtime_monitor 로그를 띄운다: `journalctl -b -f --no-pager \| grep -a '\[RT\]'` | |  |
| 3 | 터미널 2를 열고 장비에 SSH로 접속한다 | |  |
| 4 | 응답을 구독한다: `mosquitto_sub -h localhost -V mqttv5 -F '%U %t %p' -t 'emsp/sqa_tester/+/res/#'` | |  |
| 5 | 터미널 3을 장비 콘솔(시리얼 등 네트워크와 무관한 접속)로 연다 [확인 필요: 네트워크 전환 중 접속 방법] | |  |
| 6 | [확인 필요] 장비 네트워크를 Ethernet으로 연결한다 (전환 방법 SRS에 없음) | | 터미널 1에 `Network info: ethernet` 로그가 출력되는지 확인한다 |
| 7 | 터미널 3에서 조회 요청을 보낸다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0304 -t 'emsp/realtime_monitor/sqa_tester/req/get_realtime_monitoring_data' -m '{}'` | | 터미널 2 응답의 `points.networkType`이 0인지 확인한다 |
| 8 | [확인 필요] 장비 네트워크를 Wi-Fi로 전환한다 | | 터미널 1에 `Network info: wifi` 로그가 출력되는지 확인한다 |
| 9 | 터미널 3에서 조회 요청을 보낸다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0305 -t 'emsp/realtime_monitor/sqa_tester/req/get_realtime_monitoring_data' -m '{}'` | | 터미널 2 응답의 `points.networkType`이 1인지 확인한다 |
| 10 | [확인 필요] 장비 네트워크를 LTE로 전환한다 | | 터미널 1에 `Network info: cellular` 로그가 출력되는지 확인한다 |
| 11 | 터미널 3에서 조회 요청을 보낸다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0306 -t 'emsp/realtime_monitor/sqa_tester/req/get_realtime_monitoring_data' -m '{}'` | | 터미널 2 응답의 `points.networkType`이 2인지 확인한다 |
| 12 | [확인 필요] 장비의 모든 네트워크 연결을 끊는다 | | 터미널 1에 `Network info: none` 로그가 출력되는지 확인한다 |
| 13 | 터미널 3에서 조회 요청을 보낸다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0307 -t 'emsp/realtime_monitor/sqa_tester/req/get_realtime_monitoring_data' -m '{}'` | | 터미널 2 응답의 `points.networkType`이 -1인지 확인한다 |
| 14 | 장비 네트워크를 시험 전 연결로 되돌린다 | |  |
| 15 | 터미널 1, 2에서 `Ctrl+C`로 로그·구독을 종료한다 | |  |

## SRS 보강 요청

| TC | 규칙 | 부족한 내용 | 필요한 보강 |
|---|---|---|---|
| 1 | 6 | REQ-11 "2초 안에 반영" 시간 측정 방법이 없음 (실측 값 변화 후 조회를 사람이 수동으로 보내면 2초 측정이 어려움) | 측정 방법 또는 판정 기준 |
| 1 | 6 | REQ-16 "모든 지표 값이 숫자"를 로그 한 줄에서 확인하는 판정 방법이 없음 | 자동 판정 명령 또는 확인 기준 |
| 2 | 6 | 시험 후 DB 값 복구가 SRS에 없음 (초안은 원래 값으로 되돌리는 스텝 추가) | 복구 방법 확인 |
| 3 | 6 | REQ-14·15 실장치 네트워크 전환(Ethernet → Wi-Fi → LTE → 연결 없음) 방법과 전환 중 장비 접속 방법이 없음 (SRS 예시는 `network_info` 주입) | 전환 절차 (Web HMI 설정 경로 등), 전환 중 접속 방법 |
| 1~3 | 6-1 | 확인 수단인 Web HMI·모바일 앱·Fleet Manager의 실시간 화면 경로가 없음 | 실시간 화면 경로 (초안은 조회 응답·로그로 확인) |

## 기존 TC 비교

- 기존 TC: G2T-2789 (폴더 `/Gen2 - Embedded`, 제목 `[AC GEN2][Real-time Monitoring Data Query] Monitoring Point Values`)

| # | 차이 | 내 TC | 기존 TC | 판단 |
|---|---|---|---|---|
| 1 | 구성 | 시험 조건별 3개 TC로 분리 (규칙 1) | TC 1개, 스텝에 SRS 표 문구와 명령어 코드 블록을 나열 | 내 TC |
| 2 | 스텝 내용 | 명령어·기대값을 1스텝 1명령으로 작성 | 명령어가 마지막 스텝에 한꺼번에 있음 | 내 TC (처음 보는 사람도 수행) |
