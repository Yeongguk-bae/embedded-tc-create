# AGSRS-674 Monitoring Point Configuration

| 항목 | 값 |
|---|---|
| SRS | AGSRS-674 [SRS][SID1101] Monitoring Point Configuration |
| Epic | AGSRS-483 [SysRS][SID1101] Real-time Monitoring Data Query |
| Feature | AGSRS-482 [SID1100] Real-time monitor |
| Test Case 필드 | Required |
| 기존 연결 TC | G2T-2790 (사용자 결정으로 중복 허용, 신규 검토 TC 작성) |
| 상태 | 검토 중 |

> 조작 방식: Web HMI·`docs/ui-paths.md`에 근거가 없어 SRS 검증 방법 예시의 `mosquitto_pub`·로그로 확인한다 (6-1 근거 4). configuration 변경은 SRS에 "클라우드에서 수정한 configuration을 배포"라고만 있어 `[확인 필요]`로 둔다.
> Happy case만 작성하므로 SRS의 `예외` 행(SiteAggregator 2개)은 제외한다. REQ-09의 "SiteAggregator 없는 configuration" 조건도 제외하고 `networkType` 상시 존재만 확인한다.
> 터미널 3개: 터미널 1 로그, 터미널 2 응답 구독, 터미널 3 명령 발행.

## TC 1

| 항목 | 값 |
|---|---|
| 제목 | [AC GEN2][Real-time monitor][Real-time Monitoring Data Query] Monitoring Point Configuration |
| 검증 REQ | REQ-SID1101-06 ~ REQ-SID1101-10 |
| Level1 Category | Real-time monitor |
| Gen2 Project | ALL |
| Priority | Medium |
| Priority 근거 | 지표 구성이 configuration과 다르면 실시간 화면에 지표가 누락·잘못 표시되나 에너지 제어에는 영향 없음 (주요 기능 아닌 일반 기능 오류) |
| G2T | G2T-2863 |

| # | Action | Data | Expected Result |
|---|---|---|---|
| 1 | 터미널 1을 열고 장비에 SSH로 접속한다 | |  |
| 2 | realtime_monitor 로그를 띄운다: `journalctl -b -f --no-pager \| grep -a '\[RT\]'` | |  |
| 3 | 터미널 2를 열고 장비에 SSH로 접속한다 | |  |
| 4 | 응답을 구독한다: `mosquitto_sub -h localhost -V mqttv5 -F '%U %t %p' -t 'emsp/sqa_tester/+/res/#'` | |  |
| 5 | 터미널 3을 열고 장비에 SSH로 접속한다 | |  |
| 6 | 터미널 3에서 현재 configuration을 조회한다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0201 -t 'emsp/db_manager/sqa_tester/req/get_configuration_json' -m '{}'` | | 터미널 2에 configuration 응답이 출력되고, `deviceList` 중 `deviceType`이 `SiteAggregator`인 장치(여러 개면 첫 번째)의 `deviceMetricList`에서 `readingType.accumulationType`이 `Instantaneous`이고 `name`이 있는 지표 이름 목록을 확인한다 |
| 7 | 터미널 3에서 실시간 모니터링 데이터를 조회한다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0202 -t 'emsp/realtime_monitor/sqa_tester/req/get_realtime_monitoring_data' -m '{}'` | | 터미널 2 응답의 `points` 키가 6번에서 확인한 지표 이름 목록과 같고 `networkType`이 함께 있으며, 이름 없는 지표와 누적값 지표는 없는지 확인한다 |
| 8 | 지표 구성 생성 로그를 확인한다 (터미널 3): `journalctl -b --no-pager \| grep -a '\[RT\]' \| grep -a -e 'Refreshed instant metric map' -e 'Site JSON changed'` | | `Refreshed instant metric map: N metrics, M with calculation` 로그가 있고 N이 6번의 지표 수와 맞는지 확인한다 |
| 9 | [확인 필요] 클라우드에서 지표를 추가하고 다른 지표를 삭제한 configuration을 장비에 배포한다 (SRS에 절차 없음) | | 터미널 1에 `Site JSON changed, refreshing instant metric map`과 `Refreshed instant metric map: ...` 로그가 출력되는지 확인한다 |
| 10 | 터미널 3에서 실시간 모니터링 데이터를 다시 조회한다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0203 -t 'emsp/realtime_monitor/sqa_tester/req/get_realtime_monitoring_data' -m '{}'` | | realtime_monitor를 재시작하지 않았는데도 터미널 2 응답의 `points`에 추가한 지표가 나타나고 삭제한 지표가 사라졌으며 `networkType`은 그대로 있는지 확인한다 |
| 11 | [확인 필요] 클라우드에서 이름 없는 지표와 누적값(Accumulated) 지표를 추가한 configuration을 장비에 배포한다 (SRS에 절차 없음) | | 터미널 1에 `Site JSON changed, refreshing instant metric map` 로그가 출력되는지 확인한다 |
| 12 | 터미널 3에서 실시간 모니터링 데이터를 다시 조회한다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0204 -t 'emsp/realtime_monitor/sqa_tester/req/get_realtime_monitoring_data' -m '{}'` | | 터미널 2 응답의 `points`에 이름 없는 지표와 누적값 지표가 없는지 확인한다 |
| 13 | [확인 필요] 클라우드에서 configuration을 원래대로 되돌려 배포한다 (SRS에 절차 없음) | |  |
| 14 | 터미널 1, 2에서 `Ctrl+C`로 로그·구독을 종료한다 | |  |

## SRS 보강 요청

| TC | 규칙 | 부족한 내용 | 필요한 보강 |
|---|---|---|---|
| 1 | 6 | REQ-08·10 configuration 변경 방법이 "클라우드에서 수정한 configuration을 배포"뿐이며 수정 위치·절차·배포 방법이 없음 | configuration 수정·배포 절차 (또는 `changed_configuration` noti를 직접 발행하는 명령과 테스트용 configuration 파일) |
| 1 | 6 | REQ-10 "재시작 없이" 확인 방법(예: 프로세스 ID 비교)이 없음 | 재시작 여부 확인 명령 |
| 1 | 6 | 이름 없는 지표·누적값 지표를 추가하는 구체적 configuration 예시가 없음 | 추가할 지표 JSON 예시 |
| 1 | 6-1 | 확인 수단인 Web HMI·모바일 앱·Fleet Manager의 실시간 화면 경로가 없음 | 실시간 화면 경로 (초안은 조회 응답·로그로 확인) |

## 기존 TC 비교

- 기존 TC: G2T-2790 (폴더 `/Gen2 - Embedded`, 제목 `[AC GEN2][Real-time Monitoring Data Query] Monitoring Point Configuration`)

| # | 차이 | 내 TC | 기존 TC | 판단 |
|---|---|---|---|---|
| 1 | 스텝 내용 | 조회·비교·로그 명령을 단계별로 작성 | SRS 검증 표 문구 위주, 명령어는 마지막 스텝에 모음 | 내 TC (처음 보는 사람도 수행) |
| 2 | configuration 변경 | `[확인 필요]` (보강 요청) | 절차 없음 | 둘 다 미정 (보강 요청) |
