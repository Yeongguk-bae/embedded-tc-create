# AGSRS-691 Calculated Points and Precision

| 항목 | 값 |
|---|---|
| SRS | AGSRS-691 [SRS][SID1008] Calculated Points and Precision |
| Epic | AGSRS-219 [SysRS][SID1008] Telemetry foundation |
| Feature | AGSRS-214 [SID1000]Unified Edge Platform |
| Test Case 필드 | Required |
| 기존 연결 TC | G2T-2725 (사람 작성, SRS 검증 표 문장을 스텝으로 옮긴 형태, 폴더 `/Gen2 - Embedded`) |
| 상태 | 검토 중 |

> 사람이 직접 시험하는 흐름: 터미널 1에 보고 구독, 터미널 2에 device_manager의 실측 MI·외부 PV 전력 구독. 실험실 실물 운전 기준이라 SRS 예시의 전력 주입 대신 실측 값과 보고 값을 비교한다 (SKILL 6-4, 리뷰 지적 2026-11-24).
> Happy case만 작성: REQ-30(0으로 나누기·피연산자 부족 시 오류 로그)은 오류 케이스라 제외한다.
> 외부 PV 유무는 실험실 구성을 따른다. 외부 PV가 없으면 `pv_200_W` = MI 전력을 확인한다.

## TC 1

| 항목 | 값 |
|---|---|
| 제목 | [AC GEN2][Unified Edge Platform][Telemetry foundation] Calculated Points and Precision |
| 검증 REQ | REQ-SID1008-29, REQ-SID1008-31 |
| Level1 Category | Unified Edge Platform |
| Gen2 Project | ALL |
| Priority | Medium |
| Priority 근거 | 계산 지표(`pv_200_W` 등)와 반올림 오류는 일부 지표 값만 틀리는 일반 기능 오류, 장치 제어에는 영향 없음 |
| G2T | G2T-2878 |

| # | Action | Data | Expected Result |
|---|---|---|---|
| 1 | 터미널 1을 열고 장비에 SSH로 접속한다 | |  |
| 2 | 보고 값을 구독한다: `mosquitto_sub -h localhost -V mqttv5 -F '%U %p' -t 'emsp/+/energy_monitor/req/send_d2c_message' \| python3 -c "import sys,json;[print(l.split(' ',1)[0],*(lambda s:[s.get(k) for k in ('pv_200_W',)])(json.loads(json.loads(l.split(' ',1)[1])['message'])['site']['points']),flush=True) for l in sys.stdin]"` | |  |
| 3 | 터미널 2를 열고 장비에 SSH로 접속한다 | |  |
| 4 | 실측 MI·외부 PV 전력을 구독한다: `mosquitto_sub -h localhost -V mqttv5 -t 'emsp/energy_monitor/device_manager/noti/telemetry' \| grep -oE '(MI|Ext_PV)_Active_Power"[^}]*'` | | 터미널 2에 `MI_Active_Power`(외부 PV가 있으면 `Ext_PV_Active_Power`도) 값이 출력되는지 확인한다 |
| 5 | MI가 발전 중인 상태에서 다음 보고가 나올 때까지 기다린다 | | 터미널 1의 `pv_200_W`가 터미널 2의 최신 `MI_Active_Power` + `Ext_PV_Active_Power`와 같은지 확인한다 (외부 PV 값이 없으면 `MI_Active_Power`와 같음) |
| 6 | [확인 필요] `tenMultiplier`가 -2인 지표의 보고를 확인한다 (대상 지표·설정 방법 SRS에 없음) | | [확인 필요] 보고값이 실측 값을 소수 둘째 자리로 반올림한 값인지 확인한다 |
| 7 | [확인 필요] `tenMultiplier`가 0인 지표의 보고를 확인한다 | | [확인 필요] 보고값이 실측 값을 정수로 반올림한 값인지 확인한다 |
| 8 | 터미널 1, 2에서 `Ctrl+C`로 구독을 종료한다 | |  |

## SRS 보강 요청

| TC | 규칙 | 부족한 내용 | 필요한 보강 |
|---|---|---|---|
| 1 | 6 | REQ-31 `tenMultiplier` -2 / 0 시험 대상 지표와 `tenMultiplier` 설정(configuration 변경) 방법이 없음 | 대상 지표 이름, 설정 방법 |
| 1 | 6 | REQ-29 "외부 PV 값을 주지 않음" 경우를 실물로 만드는 방법이 없음 (초안은 실험실 구성대로 확인) | 외부 PV 없는 조건 구성 방법 |
| 1 | 6 | REQ-30(0으로 나누기·피연산자 부족) 오류 케이스는 Happy case 범위가 아니라 제외함 (`Invalid calculation: division by zero` 로그 시험은 별도 필요 시 작성) | 필요 시 오류 케이스 TC 작성 여부 확인 |

## 기존 TC 비교

- 기존 TC: G2T-2725 (사람 작성, 폴더 `/Gen2 - Embedded`, 5스텝)

| # | 차이 | 내 TC | 기존 TC | 판단 |
|---|---|---|---|---|
| 1 | 내용 | 실측 구독 명령·접속·종료까지 스텝화 | 검증 표 문장, 마지막 스텝에 예시 전체 | 내 TC (처음 보는 사람도 수행) |
| 2 | REQ-30 | 제외 (오류 케이스) | 포함 | 사용자 판단 필요 |
