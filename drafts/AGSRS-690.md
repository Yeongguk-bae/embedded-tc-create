# AGSRS-690 Energy Accumulation

| 항목 | 값 |
|---|---|
| SRS | AGSRS-690 [SRS][SID1008] Energy Accumulation |
| Epic | AGSRS-219 [SysRS][SID1008] Telemetry foundation |
| Feature | AGSRS-214 [SID1000]Unified Edge Platform |
| Test Case 필드 | Required |
| 기존 연결 TC | G2T-2726 (사람 작성, SRS 검증 표 문장을 스텝으로 옮긴 형태, 명령어 없음, 폴더 `/Gen2 - Embedded`) |
| 상태 | 업로드 완료 |

> 사람이 직접 시험하는 흐름: 터미널 1은 `send_d2c_message` 보고 구독, 터미널 2는 device_manager의 실측 telemetry 구독. 실험실 실물 운전 기준이라 SRS 예시의 전력 주입 대신 6-2 수동 제어(배터리 충·방전)로 계통 수입·수출을 만들고 실측 값과 비교한다 (SKILL 6-4, 리뷰 지적 2026-11-24).
> SRS 예시의 여러 줄 Python 필터는 장비 셸에 `python3`가 없어 `grep -oE` 한 줄로 바꿨다 (출력: 보고마다 수신 시각 줄 + 지표별 한 줄).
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
| 1 | 터미널 1을 열고 장비에 SSH로 접속해 보고 값을 구독한다: `mosquitto_sub -h localhost -V mqttv5 -F '%U %p' -t 'emsp/+/energy_monitor/req/send_d2c_message' \| grep -oE '^[0-9.]+\|grid_200_(DailyWhImp\|IncWhImp\|DailyWhExp)[^,}]*'` | |  |
| 2 | 터미널 2를 열고 장비에 SSH로 접속해 실측 계통 전력을 구독한다: `mosquitto_sub -h localhost -V mqttv5 -t 'emsp/energy_monitor/device_manager/noti/telemetry' \| grep -oE 'Grid_Active_Power"[^}]*'` | |  |
| 3 | PC 브라우저에서 Web HMI에 로그인해 `Configuration > Basic power control > Power Control` 화면에서 `Engineer Control Mode`를 Enable로 바꾸고 `Apply Changes`를 누른다 | |  |
| 4 | `MPU Operation CMD`를 Manual로 바꾼다 | |  |
| 5 | `Power Control Point`를 Battery로 바꾼다 | |  |
| 6 | `PV Power Limit`에 0, `Battery Target Power`에 -3000을 입력하고 `Apply Changes`를 누른다 (배터리 충전 3000 W, PV 발전 없음 → 계통 수입) | | 터미널 2의 `Grid_Active_Power`가 계통 수입 방향 약 3000 W + 실험실 부하로 바뀌는지 확인하고 값을 기록한다 |
| 7 | 다음 보고가 나오면 터미널 1의 `grid_200_DailyWhImp` 줄의 값을 기록한다 | |  |
| 8 | 10분 기다린다 | | 60초 주기마다 터미널 1에 수신 시각 줄과 지표 줄(예: `grid_200_IncWhImp\":55`)이 출력되고, 매 보고의 `grid_200_IncWhImp` 값이 터미널 2의 `Grid_Active_Power` 값 × 60 ÷ 3600(예: 3300 W → 55 Wh)과 같은지 확인한다 (보고 직후 0으로 돌아가 다음 구간 증분만 나옴)<br>매 보고마다 `grid_200_DailyWhImp` 값이 그 보고의 `grid_200_IncWhImp`만큼 늘고, 10분 뒤 7번 스텝 값보다 10회 `grid_200_IncWhImp`의 합만큼 늘었는지 확인한다 |
| 9 | Web HMI에서 `Engineer Control Mode`를 Disable로 바꾸고 `Apply Changes`를 눌러 원상 복구한다 | |  |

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
| 1 | 터미널 1을 열고 장비에 SSH로 접속해 보고 값을 구독한다: `mosquitto_sub -h localhost -V mqttv5 -F '%U %p' -t 'emsp/+/energy_monitor/req/send_d2c_message' \| grep -oE '^[0-9.]+\|grid_200_(DailyWhImp\|IncWhImp\|DailyWhExp)[^,}]*'` | |  |
| 2 | 터미널 2를 열고 장비에 SSH로 접속해 실측 계통 전력을 구독한다: `mosquitto_sub -h localhost -V mqttv5 -t 'emsp/energy_monitor/device_manager/noti/telemetry' \| grep -oE 'Grid_Active_Power"[^}]*'` | |  |
| 3 | 터미널 1에 처음 출력된 보고의 `grid_200_DailyWhImp`, `grid_200_DailyWhExp` 줄의 값을 기록한다 | |  |
| 4 | PC 브라우저에서 Web HMI에 로그인해 `Configuration > Basic power control > Power Control` 화면에서 `Engineer Control Mode`를 Enable로 바꾸고 `Apply Changes`를 누른다 | |  |
| 5 | `MPU Operation CMD`를 Manual로 바꾼다 | |  |
| 6 | `Power Control Point`를 Battery로 바꾼다 | |  |
| 7 | `Battery Target Power`에 3000을 입력하고 `Apply Changes`를 누른다 (배터리 방전 3000 W, 실험실 부하 최대 2000 W라 계통 수출, 계통 수입·수출 5000 W 이내) | | 터미널 2의 `Grid_Active_Power`가 계통 수출 방향 값으로 바뀌는지 확인한다 |
| 8 | 3분 기다린다 | | `grid_200_DailyWhExp` 값이 3번 스텝 값보다 늘고 `grid_200_DailyWhImp` 값은 변하지 않는지 확인한다 |
| 9 | Web HMI에서 `Engineer Control Mode`를 Disable로 바꾸고 `Apply Changes`를 눌러 원상 복구한다 | |  |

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
| 1 | 터미널 1을 열고 장비에 SSH로 접속해 보고 값을 구독한다: `mosquitto_sub -h localhost -V mqttv5 -F '%U %p' -t 'emsp/+/energy_monitor/req/send_d2c_message'` | |  |
| 2 | [확인 필요] MI가 발전 중인 상태에서 수집 주기 2회를 기다린다 (MI 증분 `watt_min`의 `metricPath`·단위·부호, MI 수집 주기, `pv_701_DailyWhAbs`의 원본 `metricPath`와 calculation(`watt_min` ÷ 60 여부) SRS에 없음) | | [확인 필요] `pv_701_DailyWhAbs` 증가분이 받은 `watt_min` ÷ 60의 합과 같은지 확인한다 (받은 `watt_min` 샘플과 반올림 전 내부 누적값을 확인할 로그 태그·디버그 방법 SRS에 없음) |
| 3 | [확인 필요] 같은 원본을 쓰는 `Positive`/`Negative` 지표가 있는 configuration을 적용한다 (적용 방법, `grid_200_DailyWhImp`/`grid_200_DailyWhExp`가 이 쌍에 해당하는지 SRS에 없음) | |  |
| 4 | PC 브라우저에서 Web HMI에 로그인해 `Configuration > Basic power control > Power Control` 화면에서 `Engineer Control Mode`를 Enable로 바꾸고 `Apply Changes`를 누른다 | |  |
| 5 | `MPU Operation CMD`를 Manual로 바꾼다 | |  |
| 6 | `Power Control Point`를 Battery로 바꾼다 | |  |
| 7 | `Battery Target Power`에 -3000을 입력하고 `Apply Changes`를 누른 뒤 다음 보고까지 기다린다 (배터리 충전) | | [확인 필요] `Positive` 지표가 증가하는지 확인한다 (배터리 전력 `metricPath`·단위·부호 SRS에 없음) |
| 8 | `Battery Target Power`에 3000을 입력하고 `Apply Changes`를 누른 뒤 다음 보고까지 기다린다 (배터리 방전) | | [확인 필요] `Negative` 지표가 증가하는지 확인한다 (배터리 전력 `metricPath`·단위·부호 SRS에 없음) |
| 9 | Web HMI에서 `Engineer Control Mode`를 Disable로 바꾸고 `Apply Changes`를 눌러 원상 복구한다 | |  |
| 10 | [확인 필요] 장치(통신선)를 분리하고 보관 기간을 기다린다 (분리 방법·보관 기간 SRS에 없음) | | [확인 필요] 누적 증가가 멈추는지 확인한다 |
| 11 | [확인 필요] 대상 지표의 `tenMultiplier`를 -2로 설정한다 (대상 지표·설정 위치·적용 후 재시작 필요 여부 SRS에 없음) | | [확인 필요] 터미널 1의 보고값이 소수 둘째 자리로 반올림되고, 누적값에 반올림 오차가 쌓이지 않는지 확인한다 (반올림 방식(반올림·내림·올림)·보고값 타입·누적값 초기화 방법, 반올림 전 내부 누적값 확인 수단 SRS에 없음) |

## SRS 보강 요청

| TC | 규칙 | 부족한 내용 | 필요한 보강 |
|---|---|---|---|
| 1 | 6 | REQ-21의 배터리 전력(`periodMs` 250) 누적을 확인할 지표 이름이 없음 (초안은 계통 수입만) | 배터리 전력 누적 확인 지표 이름 |
| 2 | 6 | REQ-25 수출 시 `Grid_Active_Power` 부호와 `grid_200_DailyWhExp` 판정 기준이 없음 | 수출 방향 부호, 판정 기준 |
| 3 | 6 | REQ-23 MI 증분 샘플(`watt_min`)을 확인할 `metricPath`가 없음 | MI 증분 `metricPath` |
| 3 | 6 | REQ-24 `Positive`/`Negative` 쌍 configuration 적용 방법과 지표 이름이 없음 | configuration 적용 방법, 확인 지표 이름 |
| 3 | 6 | REQ-27 장치 분리 방법과 "보관 기간" 값이 없음 | 분리 방법, 보관 기간(초) |
| 3 | 6 | REQ-28 `tenMultiplier` 변경 방법과 대상 지표가 없음 | configuration 변경 방법, 대상 지표 |
| 3 | 6 | REQ-23·24·25 MI·배터리 전력 값의 `metricPath`·단위·부호가 없음 (스텝 2, 7, 8) | MI·배터리 `metricPath`, 단위, 부호(충전·방전, 수입·수출 방향) |
| 3 | 6 | REQ-24 `grid_200_DailyWhImp`/`grid_200_DailyWhExp`가 `Positive`/`Negative` 쌍 지표에 해당하는지, REQ-28 `tenMultiplier` -2 설정 위치·적용 후 재시작 필요 여부가 없음 (스텝 3, 11) | 테스트용 configuration 내용과 적용 방법, 재시작 필요 여부 |
| 3 | 6 | REQ-23 `pv_701_DailyWhAbs`의 원본 `metricPath`, calculation(`watt_min` ÷ 60이 맞는지), MI 수집 주기가 없음 (스텝 2) | 원본 `metricPath`, calculation, MI 수집 주기 |
| 3 | 6 | REQ-23·28 받은 `watt_min` 샘플과 반올림 전 내부 누적값을 확인할 수단이 없음 (스텝 2, 11) | 로그 태그·디버그 방법 |
| 3 | 6 | REQ-23·24·28 반올림 방식(반올림·내림·올림), 보고값 타입, 누적값 초기화 방법이 없음 (스텝 11) | 반올림 규칙, 보고값 타입, 누적값 초기화 방법 |

## 기존 TC 비교

- 기존 TC: G2T-2726 (사람 작성, 폴더 `/Gen2 - Embedded`, 8스텝)

| # | 차이 | 내 TC | 기존 TC | 판단 |
|---|---|---|---|---|
| 1 | 내용 | 명령어와 실측 값 기준 기대 수치(`Grid_Active_Power` × 60 ÷ 3600)를 스텝에 적음 | SRS 검증 표 문장을 그대로 옮김, 명령어 없음 | 내 TC (처음 보는 사람도 수행) |
| 2 | 구성 | 전력 누적 / 수출 / 증분·다중·반올림 3개 TC | 1개 TC | 시험 조건이 달라 분리 (규칙 1) |
