# AGSRS-691 Calculated Points and Precision

| 항목 | 값 |
|---|---|
| SRS | AGSRS-691 [SRS][SID1008] Calculated Points and Precision |
| Epic | AGSRS-219 [SysRS][SID1008] Telemetry foundation |
| Feature | AGSRS-214 [SID1000]Unified Edge Platform |
| Test Case 필드 | Required |
| 기존 연결 TC | G2T-2725 (사람 작성, SRS 검증 표 문장을 스텝으로 옮긴 형태, 폴더 `/Gen2 - Embedded`) |
| 상태 | 검토 중 |

> 사람이 직접 시험하는 흐름: 터미널 1에 보고 구독, 터미널 2에서 SRS 검증 방법 예시의 `mosquitto_pub`로 MI·외부 PV 전력 주입. Web HMI 설정 화면이 없어 SRS 예시를 따른다 (규칙 6-1 근거 4).
> Happy case만 작성: REQ-30(0으로 나누기·피연산자 부족 시 오류 로그)은 오류 케이스라 제외한다.
> 외부 PV 없는 경우는 MI만 먼저 주입하고, 이어서 MI·외부 PV를 함께 주입해 외부 PV 값이 합산되는 것을 확인한다 (외부 PV를 지우는 방법이 SRS에 없어 순서로 대응).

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
| 1 | 터미널 1을 열고 장비에 SSH로 접속한다 | | |
| 2 | 보고 값을 구독한다: `mosquitto_sub -h localhost -V mqttv5 -F '%U %p' -t 'emsp/+/energy_monitor/req/send_d2c_message' \| python3 -c "import sys,json;[print(l.split(' ',1)[0],*(lambda s:[s.get(k) for k in ('pv_200_W',)])(json.loads(json.loads(l.split(' ',1)[1])['message'])['site']['points']),flush=True) for l in sys.stdin]"` | | |
| 3 | 터미널 2를 열고 장비에 SSH로 접속한다 | | |
| 4 | 터미널 2에서 MI 전력만 주입한다 (외부 PV 값 없음): `mosquitto_pub -h localhost -V mqttv5 -q 1 -t 'emsp/energy_monitor/sqa_tester/noti/telemetry' -m '[{"metricPath":"qcells_mcu/read/PMU_Monitoring_Data_01/MI_Active_Power","value":1000,"periodMs":1000}]'` | | |
| 5 | 다음 보고가 나올 때까지 기다린다 | | 터미널 1의 `pv_200_W`가 MI 전력과 같은 1000인지 확인한다 |
| 6 | 터미널 2에서 MI 전력 1000, 외부 PV 전력 500을 주입한다: `mosquitto_pub -h localhost -V mqttv5 -q 1 -t 'emsp/energy_monitor/sqa_tester/noti/telemetry' -m '[{"metricPath":"qcells_mcu/read/PMU_Monitoring_Data_01/MI_Active_Power","value":1000,"periodMs":1000},{"metricPath":"qcells_mcu/read/PMU_Monitoring_Data_01/Ext_PV_Active_Power","value":500,"periodMs":1000}]'` | | |
| 7 | 다음 보고가 나올 때까지 기다린다 | | 터미널 1의 `pv_200_W`가 1500인지 확인한다 |
| 8 | [확인 필요] `tenMultiplier`가 -2인 지표에 1234.5678을 주입한다 (대상 지표·`metricPath`·설정 방법 없음) | | [확인 필요] 보고값이 1234.57인지 확인한다 |
| 9 | [확인 필요] `tenMultiplier`가 0인 지표에 1234.5678을 주입한다 | | [확인 필요] 보고값이 1235인지 확인한다 |
| 10 | 터미널 1에서 `Ctrl+C`로 구독을 종료한다 | | |

## SRS 보강 요청

| TC | 규칙 | 부족한 내용 | 필요한 보강 |
|---|---|---|---|
| 1 | 6 | REQ-31 `tenMultiplier` -2 / 0 시험 대상 지표, 주입 `metricPath`, `tenMultiplier` 설정(configuration 변경) 방법이 없음 | 대상 지표 이름, 주입 명령 예시, 설정 방법 |
| 1 | 6 | REQ-29 "외부 PV 값을 주지 않음" 시험은 이미 주입한 외부 PV 최신값이 남아 있으면 재현되지 않음 (초안은 MI만 먼저 주입하는 순서) | 외부 PV 값을 비우는 방법(또는 시험 순서) |
| 1 | 6 | 검증 방법 예시가 MI·외부 PV 주입 1회뿐이라 주입 값이 다음 보고까지 유효한지(주기 반복 필요 여부)가 불분명함 | 반복 주입 필요 여부 |
| 1 | 6 | REQ-30(0으로 나누기·피연산자 부족) 오류 케이스는 Happy case 범위가 아니라 제외함 (`Invalid calculation: division by zero` 로그 시험은 별도 필요 시 작성) | 필요 시 오류 케이스 TC 작성 여부 확인 |

## 기존 TC 비교

- 기존 TC: G2T-2725 (사람 작성, 폴더 `/Gen2 - Embedded`, 5스텝)

| # | 차이 | 내 TC | 기존 TC | 판단 |
|---|---|---|---|---|
| 1 | 내용 | 주입 명령·접속·종료까지 스텝화 | 검증 표 문장, 마지막 스텝에 예시 전체 | 내 TC (처음 보는 사람도 수행) |
| 2 | REQ-30 | 제외 (오류 케이스) | 포함 | 사용자 판단 필요 |
