# AGSRS-494 Real-time Monitoring Data Query Response

| 항목 | 값 |
|---|---|
| SRS | AGSRS-494 [SRS][SID1101] Real-time Monitoring Data Query Response |
| Epic | AGSRS-483 [SysRS][SID1101] Real-time Monitoring Data Query |
| Feature | AGSRS-482 [SID1100] Real-time monitor |
| Test Case 필드 | Required |
| 기존 연결 TC | G2T-2792 (사용자 결정으로 중복 허용, 신규 검토 TC 작성) |
| 상태 | 검토 중 |

> 조작 방식: Web HMI 실시간 화면 경로 근거가 없어(`docs/ui-paths.md`에 없음, 기존 TC도 SRS 문구 그대로) SRS 검증 방법 예시의 `mosquitto_pub`·로그로 확인한다 (6-1 근거 4). Web HMI 화면 확인은 경로 미수집이라 `[확인 필요]`로 둔다.
> Happy case만 작성하므로 SRS의 `예외` 행(configuration 수신 전 요청, payload `{"x":1}` 요청)은 제외한다.

## TC 1

| 항목 | 값 |
|---|---|
| 제목 | [AC GEN2][Real-time monitor][Real-time Monitoring Data Query] Real-time Monitoring Data Query Response |
| 검증 REQ | REQ-SID1101-01 ~ REQ-SID1101-05, REQ-SID1101-17 |
| Level1 Category | Real-time monitor |
| Gen2 Project | ALL |
| Priority | Medium |
| Priority 근거 | 조회 응답 실패 시 Web HMI 실시간 화면만 영향, 에너지 제어·다른 화면에는 영향 없음 (주요 기능 아닌 일반 기능 오류) |
| G2T | G2T-2861 |

| # | Action | Data | Expected Result |
|---|---|---|---|
| 1 | 터미널 1을 열고 장비에 SSH로 접속한다 | |  |
| 2 | realtime_monitor 로그를 띄운다: `journalctl -b -f --no-pager \| grep -a '\[RT\]'` | |  |
| 3 | 터미널 2를 열고 장비에 SSH로 접속한다 | |  |
| 4 | 응답을 구독한다: `mosquitto_sub -h localhost -V mqttv5 -F '%U %t %p' -t 'emsp/sqa_tester/+/res/#'` | |  |
| 5 | 터미널 3을 열고 장비에 SSH로 접속한다 | |  |
| 6 | 터미널 3에서 발행 직전 시각을 기록하고 조회 요청을 보낸다 (아래 한 줄을 그대로 입력한다): `date +%s.%N; mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-0101 -t 'emsp/realtime_monitor/sqa_tester/req/get_realtime_monitoring_data' -m '{}'` | | 터미널 2에 `emsp/sqa_tester/realtime_monitor/res/get_realtime_monitoring_data` 응답이 출력되고, 응답 수신 시각과 터미널 3에 출력된 발행 직전 시각의 차이가 1초 이내인지 확인한다 |
| 7 | 터미널 2의 응답 내용을 확인한다 | | 응답에 `"error_code":"NONE"`이 있고, payload에 `eventTime`과 `points`가 있으며, `points`가 지표 이름과 값의 객체(`networkType` 등)인지 확인한다 |
| 8 | 터미널 2의 `eventTime`을 확인한다 | | `eventTime`이 `YYYY-MM-DDTHH:MM:SSZ` 형식(UTC)이고 요청 시각과 ±2초 이내인지 확인한다 |
| 9 | 터미널 1의 로그를 확인한다 | | `GET : Generated realtime monitoring data: {...}` 로그에 응답 데이터 전체가 남아 있는지 확인한다 |
| 10 | [확인 필요] PC 브라우저에서 Web HMI에 로그인하고 실시간 모니터링 화면으로 이동한다 (경로 미수집) | | 지표 이름과 값이 표시되고, 값이 터미널 1 로그의 응답 값과 같으며, 오류 표시가 없는지 확인한다 |
| 11 | 터미널 1, 2에서 `Ctrl+C`로 로그·구독을 종료한다 | |  |

## SRS 보강 요청

| TC | 규칙 | 부족한 내용 | 필요한 보강 |
|---|---|---|---|
| 1 | 6-1 | REQ-01·02·04·05 확인 수단인 Web HMI 실시간 화면의 진입 경로(메뉴 이름)와 표시 항목이 없음 | Web HMI 실시간 화면 경로 (`docs/ui-paths.md`에 추가) |
| 1 | 6 | REQ-03 `eventTime`과 요청 시각 ±2초 비교 방법이 없음 (검증 방법 예시의 `date +%s.%N`은 UTC 문자열이 아닌 epoch 초) | 비교 방법 (예: `date -u +%Y-%m-%dT%H:%M:%SZ` 병행) |

## 기존 TC 비교

- 기존 TC: G2T-2792 (폴더 `/Gen2 - Embedded`, 제목 `[AC GEN2][Real-time Monitoring Data Query] Real-time Monitoring Data Query Response`)

| # | 차이 | 내 TC | 기존 TC | 판단 |
|---|---|---|---|---|
| 1 | 스텝 내용 | 터미널 구성·명령어·기대 로그를 단계별로 작성 | SRS 검증 표 문구를 그대로 옮김 (명령어 없음) | 내 TC (처음 보는 사람도 수행) |
| 2 | 제목 중분류 | Epic 이름 `Real-time Monitoring Data Query`, 대분류 `Real-time monitor` | 대분류 없이 Epic 이름만 | 내 TC (규칙 2번) |
