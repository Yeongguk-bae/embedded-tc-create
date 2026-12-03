# AGSRS-692 Periodic Telemetry Report

| 항목 | 값 |
|---|---|
| SRS | AGSRS-692 [SRS][SID1008] Periodic Telemetry Report |
| Epic | AGSRS-219 [SysRS][SID1008] Telemetry foundation |
| Feature | AGSRS-214 [SID1000]Unified Edge Platform |
| Test Case 필드 | Required |
| 기존 연결 TC | G2T-2723 (사람 작성, 제목 `[Unified Edge Platform][NEW] Periodic Telemetry Report`, SRS 문장을 스텝으로 옮긴 형태, 폴더 `/Gen2 - Embedded`) |
| 상태 | 업로드 완료 |

> 사람이 직접 시험하는 흐름: 터미널 1에 `send_d2c_message` 보고를 구독하고, 터미널 2에서 로그를 본다. 조작할 설정 화면이 없는 관찰형 시험이다 (규칙 6-1 근거 4, SRS 예시 명령).
> SRS 예시의 여러 줄 Python 필터는 장비 셸에 `python3`가 없어 `grep -oE` 한 줄로 바꿨다 (출력: 보고마다 수신 시각 줄 + `version`·`oem`·`assetId` 줄. 지표 수는 보고 원문 1건으로 확인).
> Happy case만 작성: REQ-38(클라우드 단절 후 재전송 없음)과 REQ-40(부하 시험 경고)은 예외·부하 케이스라 제외한다.

## TC 1

| 항목 | 값 |
|---|---|
| 제목 | [AC GEN2][Unified Edge Platform][Telemetry foundation] 보고 주기 정각 보고·묶음 전송·누락 없음 확인 |
| 검증 REQ | REQ-SID1008-32, REQ-SID1008-33, REQ-SID1008-34 |
| Level1 Category | Unified Edge Platform |
| Gen2 Project | ALL |
| Priority | High |
| Priority 근거 | 주기 보고가 어긋나거나 빠지면 클라우드에 텔레메트리가 들어오지 않는 주요 기능 오류, 우회 불가 |
| G2T | G2T-2879 |

| # | Action | Data | Expected Result |
|---|---|---|---|
| 1 | 터미널 1을 열고 장비에 SSH로 접속해 보고를 구독한다: `mosquitto_sub -h localhost -V mqttv5 -F '%U %p' -t 'emsp/+/energy_monitor/req/send_d2c_message' \| grep -oE '^[0-9.]+\|version[^,]*\|oem[^,]*\|assetId[^,]*'` | | |
| 2 | [확인 필요] 터미널 2를 열고 장비에 SSH로 접속해 energy_monitor를 재시작하고 시작 시각을 기록한다 (재시작 방법 없음) | | |
| 3 | 2분 기다린 뒤 터미널 2에서 다음 보고 메시지 1건의 원문을 출력하고 `site`의 `points`에 있는 지표 수를 세어 기록한다: `mosquitto_sub -h localhost -V mqttv5 -C 1 -t 'emsp/+/energy_monitor/req/send_d2c_message'` | | 터미널 1에 시작 후 60초, 120초에 보고(수신 시각 줄과 `version`·`oem`·`assetId` 줄)가 출력되는지 확인한다 |
| 4 | 시작 후 900초 보고 직전(약 14분 30초)까지 기다린 뒤 터미널 2에서 다음 보고 메시지 1건의 원문을 출력한다: `mosquitto_sub -h localhost -V mqttv5 -C 1 -t 'emsp/+/energy_monitor/req/send_d2c_message'` | | 900초 시점 보고 원문의 `site` `points` 지표 수가 3번 스텝에서 센 지표 수보다 많은지 확인한다 (60초·900초 지표가 한 메시지로 전송)<br>[확인 필요] 60초 지표와 900초 지표가 함께 들어 있는지 지표별 주기로 확인하는 방법 |
| 5 | 시작 후 1시간이 될 때까지 기다린다 | | 시작 후 1시간 동안 터미널 1에 수신 시각 줄이 60초 간격으로 빠짐없이 60건 출력되는지 확인한다 |

## TC 2

| 항목 | 값 |
|---|---|
| 제목 | [AC GEN2][Unified Edge Platform][Telemetry foundation] 보고 메시지 형식·값·로그 확인 |
| 검증 REQ | REQ-SID1008-35, REQ-SID1008-36, REQ-SID1008-37, REQ-SID1008-39 |
| Level1 Category | Unified Edge Platform |
| Gen2 Project | ALL |
| Priority | High |
| Priority 근거 | 메시지 형식·필드 오류는 클라우드가 텔레메트리를 해석하지 못하는 주요 기능 오류, 우회 불가 |
| G2T | G2T-2880 |

| # | Action | Data | Expected Result |
|---|---|---|---|
| 1 | 터미널 1을 열고 장비에 SSH로 접속해 보고 로그를 띄운다: `journalctl -b -f --no-pager \| grep -a '\[ET\]' \| grep -a -e 'Site instant' -e 'Payload' -e 'processing took'` | | |
| 2 | 터미널 2를 열고 장비에 SSH로 접속해 보고 메시지 1건을 출력한다: `mosquitto_sub -h localhost -V mqttv5 -C 1 -t 'emsp/+/energy_monitor/req/send_d2c_message'` | | 출력에 `"message_type":"ReportCommonTelemetry"`가 있는지 확인한다<br>`message` 안에 `type`(`CommonTelemetryDto`), `sendTimestamp`·`sourceTimestamp`(UTC, 초 단위, 예: `2026-11-05T01:23:00Z`), `version`, `oem`, `site`(`assetId`, `points`)가 있는지 확인한다<br>`points` 값이 모두 숫자인지 확인한다 |
| 3 | 터미널 1 로그를 확인한다 | | 보고 때마다 `Site instant: {...}` 또는 `Payload<N>` 로그가 출력되는지 확인한다 |
| 4 | 터미널 2에서 보고를 구독한다: `mosquitto_sub -h localhost -V mqttv5 -F '%U %p' -t 'emsp/+/energy_monitor/req/send_d2c_message' \| grep -oE '^[0-9.]+\|version[^,]*\|oem[^,]*\|assetId[^,]*'` | | 보고마다 `version` 줄과 `oem` 줄이 출력되는지 확인한다 ([확인 필요] 기대값: `commonTelemetryVer`·system_setting `oem` 현재 값 확인 방법)<br>보고마다 출력되는 `assetId` 줄 중 첫 줄(site)을 뺀 장치 `assetId` 줄 수가 지표가 있는 장치 수와 같은지 확인한다 ([확인 필요] 기준 값 확인 방법) |
| 5 | [확인 필요] 측정값이 없는 지표를 만들고 다음 보고의 값을 확인한다 (방법 없음) | | [확인 필요] 값이 0으로 보고되는지 확인한다 |
| 6 | [확인 필요] 지표가 없는 장치를 만들고 다음 보고를 확인한다 (방법 없음) | | [확인 필요] 해당 장치가 `devices`에 없는지 확인한다 |
| 7 | PC 브라우저에서 Fleet Manager에 로그인해 시험 장비 사이트를 열고 `Site Energy` 탭과 `Energy Statistics` 탭을 차례로 연다 | | `Site Energy` 탭에 실시간 Energy Flow(PV·Load·Battery·Grid 전력)가, `Energy Statistics` 탭에 시간별 그래프가 출력되는지 확인한다 |

## SRS 보강 요청

| TC | 규칙 | 부족한 내용 | 필요한 보강 |
|---|---|---|---|
| 1 | 6 | REQ-32 "energy_monitor 재시작" 방법과 시작 시각 확인 방법이 없음 | 재시작·시작 시각 확인 명령 |
| 1 | 6 | REQ-33 한 메시지에 60초·900초 지표가 함께 있는지 구분하려면 지표별 보고 주기를 알아야 하는데 검증 방법 예시는 지표 수만 출력함 | 주기별 지표 목록 확인 방법 |
| 2 | 6 | REQ-35 `version`·`oem`의 기대값(`commonTelemetryVer`, system_setting `oem`)을 확인하는 방법이 없음 | 현재 설정값 조회 명령 |
| 2 | 6 | REQ-36 값 없는 지표, REQ-37 지표 없는 장치 상태를 만드는 방법이 없음 | 재현 방법(configuration, 장치 구성) |
| 1~2 | 9 | REQ-38(클라우드 단절 후 재전송 없음), REQ-40(1100 ms 초과 경고)은 예외·부하 케이스라 Happy case 범위가 아니어서 제외함 | 필요 시 별도 TC 작성 여부 확인 |
| 2 | 6 | REQ-40 처리 시간 1100 ms 초과 경고를 확인할 부하 시험 방법(부하 생성 방법·조건)이 없음 | 부하 시험 방법 |

## 기존 TC 비교

- 기존 TC: G2T-2723 (사람 작성, 폴더 `/Gen2 - Embedded`, 제목 중분류가 `[NEW]`로 표준 형식과 다름)

| # | 차이 | 내 TC | 기존 TC | 판단 |
|---|---|---|---|---|
| 1 | 내용 | 구독·로그 명령과 기대 형식을 스텝화 | SRS 검증 표 문장 + 예시 | 내 TC (처음 보는 사람도 수행) |
| 2 | 구성 | 주기 / 형식·로그 2개 TC | 1개 TC | 시험 조건이 달라 분리 (규칙 1) |
| 3 | REQ-38·40 | 제외 (예외·부하) | 포함 | 사용자 판단 필요 |
