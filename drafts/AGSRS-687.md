# AGSRS-687 Telemetry Point Definition

| 항목 | 값 |
|---|---|
| SRS | AGSRS-687 [SRS][SID1008] Telemetry Point Definition |
| Epic | AGSRS-219 [SysRS][SID1008] Telemetry foundation |
| Feature | AGSRS-214 [SID1000]Unified Edge Platform |
| Test Case 필드 | Required |
| 기존 연결 TC | G2T-2746 |
| 상태 | 검토 중 |

> 기존 TC(G2T-2746)가 있으나 사용자 결정으로 검토용 신규 TC를 별도 작성한다 (중복 허용). 기존 TC는 SRS 문구를 그대로 옮긴 형태라 복사하지 않고 SRS 검증 방법 기준으로 작성했다.
> 조작 방식: Web HMI·`docs/ui-paths.md`에 configuration 배포·지표 변경 화면 근거가 없어 SRS 검증 방법 예시(로그·MQTT 구독)를 그대로 쓴다. configuration을 바꾸는 시험(REQ-01·04·06)은 방법이 없어 `[확인 필요]`.

## TC 1

| 항목 | 값 |
|---|---|
| 제목 | [AC GEN2][Unified Edge Platform][Telemetry foundation] Telemetry Point Definition |
| 검증 REQ | REQ-SID1008-01 ~ REQ-SID1008-07 |
| Level1 Category | Unified Edge Platform |
| Gen2 Project | ALL |
| Priority | High |
| Priority 근거 | 보고 대상·site/devices 분류가 틀리면 클라우드 텔레메트리 주요 기능 오류, 에너지 제어에는 영향 없고 configuration 수정으로 우회 가능하나 불편함 큼 |
| G2T | G2T-2872 |

| # | Action | Data | Expected Result |
|---|---|---|---|
| 1 | 터미널 1을 열고 장비에 SSH로 접속한다 | | |
| 2 | energy_monitor 지표 목록 로그를 확인한다: `journalctl -b --no-pager \| grep -a '\[ET\]' \| grep -a -e 'Cached' -e 'metric timers' -e 'Device Count'` | | `Cached N telemetry metric path(s), M DB-backed metric path(s)` 로그가 출력되고 처리할 측정 경로 수(N)와 DB 지표 수(M)가 표시되는지 확인한다 |
| 3 | 터미널 2를 열고 장비에 SSH로 접속한다 | | |
| 4 | 보고 메시지를 한 번 받아 사이트·장치별 지표 키를 출력한다: `mosquitto_sub -h localhost -V mqttv5 -C 1 -t 'emsp/+/energy_monitor/req/send_d2c_message' \| python3 -c "import sys,json; m=json.loads(json.loads(sys.stdin.read())['message']); print(json.dumps({'site':list(m.get('site',{}).get('points',{})), 'ext':list(m.get('site',{}).get('extendedPoints',{})), 'devices':[(d['assetId'],list(d['points'])) for d in m.get('devices',[])]}, indent=1))"` | | 사이트 지표는 `site`의 `points`/`ext`(extendedPoints)에, 장치 지표는 `devices`에 장치(`assetId`)별로 나뉘어 출력되는지 확인한다. MI가 2대면 MI별 `pv_701_*` 지표가 각각 따로 출력되는지 확인한다 |
| 5 | [확인 필요] `telemetryPeriod`가 0인 지표를 넣은 configuration을 배포한다 (배포 방법 SRS에 없음) | | [확인 필요] 터미널 2에서 4번 명령을 다시 실행하면 해당 지표만 출력되지 않고 나머지는 출력되는지 확인한다 |
| 6 | [확인 필요] 장치 지표 하나를 `extendedTelemetry` true로 바꾼 configuration을 배포한다 (배포 방법 SRS에 없음) | | [확인 필요] 터미널 2에서 4번 명령을 다시 실행하면 해당 장치 지표가 `devices`에 출력되지 않는지 확인한다 |
| 7 | [확인 필요] `SiteAggregator`가 2개인 configuration을 배포한다 (배포 방법 SRS에 없음) | | [확인 필요] 터미널 1에서 2번 명령을 다시 실행하면 두 번째 `SiteAggregator` 경고 로그가 출력되고, 터미널 2의 4번 명령 결과에 두 번째 `SiteAggregator`의 지표가 없는지 확인한다 |
| 8 | 두 터미널을 닫는다 | | |

## SRS 보강 요청

| TC | 규칙 | 부족한 내용 | 필요한 보강 |
|---|---|---|---|
| 1 | 6 | REQ-01·04·06 시험에 쓰는 configuration(`telemetryPeriod` 0 지표, `extendedTelemetry` true 장치 지표, `SiteAggregator` 2개)을 배포·변경하는 방법(화면·명령·파일)이 없음 | configuration 배포 절차와 시험용 configuration 값 예시 |
| 1 | 6 | REQ-01·04 시험 대상 지표의 이름(`rid`)이 없어 무엇이 사라지는지 쓸 수 없음 | 시험에 쓸 지표 `rid` 예시 |
| 1 | 6 | REQ-06 두 번째 `SiteAggregator` 경고 로그의 문구가 없음 (REQ-07만 문구 있음) | 기대 경고 로그 문구 |
| 1 | 6 | REQ-02·03·05 검증 방법 표의 `모바일 앱 / Fleet Manager` 확인 시 볼 화면·항목이 없어 MQTT 구독으로만 확인함 | 모바일 앱·Fleet Manager 확인 경로(필요 시) |
| 1 | 6 | REQ-05 MI 2대 환경(장비 구성) 준비 방법이 없음 | MI 2대 연결 조건 |
