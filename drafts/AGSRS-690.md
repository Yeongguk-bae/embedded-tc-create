# AGSRS-690 Energy Accumulation

| 항목 | 값 |
|---|---|
| SRS | AGSRS-690 [SRS][SID1008] Energy Accumulation |
| Epic | AGSRS-219 [SysRS][SID1008] Telemetry foundation |
| Feature | AGSRS-214 [SID1000]Unified Edge Platform |
| Test Case 필드 | Required |
| 기존 연결 TC | G2T-2726 (사람 작성, SRS 검증 표 문장을 스텝으로 옮긴 형태, 명령어 없음, 폴더 `/Gen2 - Embedded`) |
| 상태 | 검토 중 |

> 사람이 직접 시험하는 흐름: 터미널 1은 `send_d2c_message` 보고 구독, 터미널 2는 SRS 검증 방법 예시의 전력 주입 루프. Web HMI 설정 화면이 없는 기능이라 조작은 SRS 예시(`mosquitto_pub`)를 따른다 (규칙 6-1 근거 4).
> SRS 예시의 여러 줄 Python 필터는 터미널에 그대로 붙여 넣기 어려워 한 줄로 바꿨다 (출력 항목은 동일).
> Happy case만 작성: 정상 누적(REQ-21·22·25·26)과 SRS가 정상 동작으로 정의한 REQ-23·24·27·28(명령 미비)을 다룬다.

## TC 1

| 항목 | 값 |
|---|---|
| 제목 | [AC GEN2][Unified Edge Platform][Telemetry foundation] 전력 지표 Wh 누적과 DeltaData 초기화 확인 |
| 검증 REQ | REQ-SID1008-21, REQ-SID1008-22, REQ-SID1008-26 |
| Level1 Category | Unified Edge Platform |
| Gen2 Project | ALL |
| Priority | High |
| Priority 근거 | 에너지 누적값이 틀리면 모바일 앱·Fleet Manager의 에너지 데이터가 모두 잘못 표시되는 주요 기능 오류, 우회 불가 |
| G2T | G2T-2875 |

| # | Action | Data | Expected Result |
|---|---|---|---|
| 1 | 터미널 1을 열고 장비에 SSH로 접속한다 | | |
| 2 | 보고 값을 구독한다: `mosquitto_sub -h localhost -V mqttv5 -F '%U %p' -t 'emsp/+/energy_monitor/req/send_d2c_message' \| python3 -c "import sys,json;[print(l.split(' ',1)[0],*(lambda s:[s.get(k) for k in ('grid_200_DailyWhImp','grid_200_IncWhImp','grid_200_DailyWhExp')])(json.loads(json.loads(l.split(' ',1)[1])['message'])['site']['points']),flush=True) for l in sys.stdin]"` | | |
| 3 | 터미널 2를 열고 장비에 SSH로 접속한다 | | |
| 4 | [확인 필요] 장치 분리·시뮬레이터 환경을 만든다 (SRS에 방법 없음) | | |
| 5 | 터미널 2에서 계통 수입 1200 W를 1초 간격으로 주입한다: `while true; do mosquitto_pub -h localhost -V mqttv5 -q 1 -t 'emsp/energy_monitor/sqa_tester/noti/telemetry' -m '[{"metricPath":"qcells_mcu/read/PMU_Monitoring_Data_01/Grid_Active_Power","value":1200,"periodMs":1000}]'; sleep 1; done` | | |
| 6 | 터미널 1에 출력된 첫 줄의 `grid_200_DailyWhImp` 값을 기록한다 | | |
| 7 | 10분 기다린다 | | 60초 주기마다 터미널 1에 줄이 출력되고, 매 보고의 `grid_200_IncWhImp`가 약 20.0인지 확인한다 (보고 직후 0으로 돌아가 다음 구간 증분만 나옴)<br>매 보고마다 `grid_200_DailyWhImp`가 약 20씩 늘고, 10분 뒤 스텝 6 값보다 200 Wh(±1%) 늘었는지 확인한다 |
| 8 | 터미널 2에서 `Ctrl+C`로 주입을 종료한다 | | |
| 9 | 터미널 1에서 `Ctrl+C`로 구독을 종료한다 | | |

## TC 2

| 항목 | 값 |
|---|---|
| 제목 | [AC GEN2][Unified Edge Platform][Telemetry foundation] 계통 수출 시 Export 누적 확인 |
| 검증 REQ | REQ-SID1008-25 |
| Level1 Category | Unified Edge Platform |
| Gen2 Project | ALL |
| Priority | Medium |
| Priority 근거 | 수출 방향 누적 오류는 수출 에너지 값만 틀리는 제한된 상황의 일반 기능 오류 |
| G2T | G2T-2876 |

| # | Action | Data | Expected Result |
|---|---|---|---|
| 1 | 터미널 1을 열고 장비에 SSH로 접속한다 | | |
| 2 | 보고 값을 구독한다: `mosquitto_sub -h localhost -V mqttv5 -F '%U %p' -t 'emsp/+/energy_monitor/req/send_d2c_message' \| python3 -c "import sys,json;[print(l.split(' ',1)[0],*(lambda s:[s.get(k) for k in ('grid_200_DailyWhImp','grid_200_IncWhImp','grid_200_DailyWhExp')])(json.loads(json.loads(l.split(' ',1)[1])['message'])['site']['points']),flush=True) for l in sys.stdin]"` | | |
| 3 | 터미널 2를 열고 장비에 SSH로 접속한다 | | |
| 4 | 터미널 1에 출력된 첫 줄의 `grid_200_DailyWhImp`, `grid_200_DailyWhExp` 값을 기록한다 | | |
| 5 | [확인 필요] 터미널 2에서 계통 수출 1200 W를 1초 간격으로 주입한다: `while true; do mosquitto_pub -h localhost -V mqttv5 -q 1 -t 'emsp/energy_monitor/sqa_tester/noti/telemetry' -m '[{"metricPath":"qcells_mcu/read/PMU_Monitoring_Data_01/Grid_Active_Power","value":-1200,"periodMs":1000}]'; sleep 1; done` (수출 부호 `-1200`은 SRS에 없음) | | |
| 6 | 3분 기다린다 | | `grid_200_DailyWhExp`가 스텝 4 값보다 늘고 `grid_200_DailyWhImp`는 변하지 않는지 확인한다 |
| 7 | 터미널 2에서 `Ctrl+C`로 주입을 종료한다 | | |
| 8 | 터미널 1에서 `Ctrl+C`로 구독을 종료한다 | | |

## TC 3

| 항목 | 값 |
|---|---|
| 제목 | [AC GEN2][Unified Edge Platform][Telemetry foundation] Wh 증분·다중 지표·보고값 반올림 누적 확인 |
| 검증 REQ | REQ-SID1008-23, REQ-SID1008-24, REQ-SID1008-27, REQ-SID1008-28 |
| Level1 Category | Unified Edge Platform |
| Gen2 Project | ALL |
| Priority | Medium |
| Priority 근거 | MI Wh 증분·동일 원본 지표·반올림은 일부 장치·설정에서만 영향을 주는 일반 기능 오류 |
| G2T | G2T-2877 |

| # | Action | Data | Expected Result |
|---|---|---|---|
| 1 | 터미널 1을 열고 장비에 SSH로 접속한다 | | |
| 2 | 보고 값을 구독한다: `mosquitto_sub -h localhost -V mqttv5 -F '%U %p' -t 'emsp/+/energy_monitor/req/send_d2c_message'` | | |
| 3 | [확인 필요] MI 증분(`watt_min`)을 수집 주기 2회 주입한다 (SRS에 주입 명령 없음) | | [확인 필요] `pv_701_DailyWhAbs` 증가분이 받은 `watt_min` ÷ 60의 합과 같은지 확인한다 |
| 4 | [확인 필요] 같은 원본을 쓰는 `Positive`/`Negative` 지표가 있는 configuration을 적용하고 충전·방전 운전을 한다 (적용·주입 방법 없음) | | [확인 필요] 두 지표 모두 증가하는지 확인한다 |
| 5 | [확인 필요] 장치를 분리하고 보관 기간을 기다린다 (분리 방법·보관 기간 없음) | | [확인 필요] 누적 증가가 멈추는지 확인한다 |
| 6 | [확인 필요] `tenMultiplier`를 -2로 설정하고 1234.5678을 주입한다 (대상 지표·설정 방법 없음) | | [확인 필요] 보고값이 1234.57이고 누적 오차가 없는지 확인한다 |
| 7 | 터미널 1에서 `Ctrl+C`로 구독을 종료한다 | | |

## SRS 보강 요청

| TC | 규칙 | 부족한 내용 | 필요한 보강 |
|---|---|---|---|
| 1 | 6 | "장치 분리·시뮬레이터 환경"을 만드는 방법이 없음 (실장비에서 주입한 값이 실제 측정값과 섞일 수 있음) | 주입 전제 환경 구성 방법 |
| 1 | 6 | REQ-21의 배터리 전력(`periodMs` 250) 시험 주입 명령·`metricPath`·확인 지표 이름이 없음 (초안은 계통 수입만) | 배터리 전력 주입 예시와 확인 지표 이름 |
| 2 | 6 | REQ-25 계통 수출 주입 값의 부호(예: -1200)와 `grid_200_DailyWhExp`와 연결되는 `metricPath`가 예시에 없음 | 수출 주입 명령 예시 |
| 3 | 6 | REQ-23 MI 증분 샘플(`watt_min`) 주입 명령과 `metricPath`가 없음 | MI 주입 예시 |
| 3 | 6 | REQ-24 `Positive`/`Negative` 쌍 configuration 적용 방법과 지표 이름이 없음 | configuration 적용 방법, 확인 지표 이름 |
| 3 | 6 | REQ-27 장치 분리 방법과 "보관 기간" 값이 없음 | 분리 방법, 보관 기간(초) |
| 3 | 6 | REQ-28 `tenMultiplier` 변경 방법과 대상 지표가 없음 | configuration 변경 방법, 대상 지표 |

## 기존 TC 비교

- 기존 TC: G2T-2726 (사람 작성, 폴더 `/Gen2 - Embedded`, 8스텝)

| # | 차이 | 내 TC | 기존 TC | 판단 |
|---|---|---|---|---|
| 1 | 내용 | 명령어·기대 수치(20 Wh/보고)를 스텝에 적음 | SRS 검증 표 문장을 그대로 옮김, 명령어 없음 | 내 TC (처음 보는 사람도 수행) |
| 2 | 구성 | 전력 누적 / 수출 / 증분·다중·반올림 3개 TC | 1개 TC | 시험 조건이 달라 분리 (규칙 1) |
