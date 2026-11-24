# AGSRS-689 Instantaneous Value Aggregation

| 항목 | 값 |
|---|---|
| SRS | AGSRS-689 [SRS][SID1008] Instantaneous Value Aggregation |
| Epic | AGSRS-219 [SysRS][SID1008] Telemetry foundation |
| Feature | AGSRS-214 [SID1000]Unified Edge Platform |
| Test Case 필드 | Required |
| 기존 연결 TC | G2T-2727 |
| 상태 | 검토 중 |

> 기존 TC(G2T-2727)가 있으나 사용자 결정으로 검토용 신규 TC를 별도 작성한다 (중복 허용). 기존 TC는 SRS 문구를 그대로 옮긴 형태라 복사하지 않았다.
> 사람이 직접 시험하는 흐름: 터미널 1 `Site instant` 로그, 터미널 2 보고 구독, 터미널 3 device_manager 실측 telemetry 구독. 실험실 실물 운전 기준이라 SRS 예시의 계통 전력 주입 대신 6-2 수동 제어(배터리 충·방전)로 계통 전력을 바꾸고 실측 값과 비교한다 (SKILL 6-4, 리뷰 지적 2026-11-24).

## TC 1

| 항목 | 값 |
|---|---|
| 제목 | [AC GEN2][Unified Edge Platform][Telemetry foundation] Instantaneous Value Aggregation |
| 검증 REQ | REQ-SID1008-16 ~ REQ-SID1008-20 |
| Level1 Category | Unified Edge Platform |
| Gen2 Project | ALL |
| Priority | Medium |
| Priority 근거 | 순간값 집계 값이 어긋나도 보고 자체와 에너지 제어는 유지되는 일반 기능 오류, 값 정확도 문제로 제한된 상황에서만 영향 |
| G2T | G2T-2874 |

| # | Action | Data | Expected Result |
|---|---|---|---|
| 1 | 터미널 1을 열고 장비에 SSH로 접속한다 | |  |
| 2 | 사이트 순간값 로그를 띄운다: `journalctl -b -f --no-pager \| grep -a '\[ET\]' \| grep -a 'Site instant'` | |  |
| 3 | 터미널 2를 열고 장비에 SSH로 접속한다 | |  |
| 4 | 보고 메시지를 구독한다: `mosquitto_sub -h localhost -V mqttv5 -F '%U %p' -t 'emsp/+/energy_monitor/req/send_d2c_message'` | |  |
| 5 | 터미널 3을 열고 장비에 SSH로 접속한다 | |  |
| 6 | 실측 계통 전력을 구독한다: `mosquitto_sub -h localhost -V mqttv5 -t 'emsp/energy_monitor/device_manager/noti/telemetry' \| grep -oE 'Grid_Active_Power"[^}]*'` | | 터미널 3에 `Grid_Active_Power` 값이 1초마다 출력되는지 확인한다 |
| 7 | PC 브라우저에서 Web HMI에 로그인하고 `Configuration > Basic power control > Power Control`로 이동한다 | |  |
| 8 | `Engineer Control Mode`를 Enable로 바꾸고 `Apply Changes`를 누른다 | |  |
| 9 | `MPU Operation CMD`를 Manual로 바꾼다 | |  |
| 10 | `Power Control Point`를 Battery로 바꾼다 | |  |
| 11 | 터미널 2에 보고가 출력되고 약 30초 뒤에 `PV Power Limit`에 0, `Battery Target Power`에 -3000을 입력하고 `Apply Changes`를 누른다 (구간 중간에 계통 수입으로 전환) | | 터미널 3의 `Grid_Active_Power`가 계통 수입 약 3000 W + 실험실 부하로 바뀌고, 터미널 1에 `Site instant: {...}` 로그가 1초마다 출력되는지 확인한다 |
| 12 | 다음 보고까지 기다린다 (터미널 3의 해당 구간 값을 기록) | | `Avg` 지표는 터미널 3에서 기록한 구간 값의 평균, `Max` 지표는 그중 최댓값으로 보고되는지 확인한다. 보고값이 `tenMultiplier`에 맞는 소수 자리까지 반올림되어 있는지 확인한다 |
| 13 | [확인 필요] 한 구간 안에서 `Battery Target Power`를 3000(방전, 계통 수출)과 -3000(충전, 계통 수입)으로 번갈아 바꾸고 `Apply Changes`를 누른다 (`Negative` 지표 이름 SRS에 없음) | | [확인 필요] 터미널 2의 `flowDirectionType` `Negative` 지표에 수출(음수) 샘플만 반영되는지 확인한다 |
| 14 | [확인 필요] energy_monitor를 재기동하고 첫 구간이 끝나기 전 보고를 확인한다 (재기동 절차 SRS에 없음) | | [확인 필요] 첫 구간이 끝나기 전 보고값이 0이고, 이후에는 직전 구간 결과가 보고되는지 확인한다 |
| 15 | `Battery Target Power`를 -3000으로 두고 한 구간 동안 바꾸지 않는다 | | [확인 필요] 보고 시점에 샘플이 추가로 모이지 않아 `Avg`가 터미널 3의 그 구간 값 평균과 같은지 확인한다 |
| 16 | Web HMI에서 `Engineer Control Mode`를 Disable로 바꾸고 `Apply Changes`를 눌러 원상 복구한다 | |  |
| 17 | 터미널 1~3에서 `Ctrl+C`로 로그·구독을 종료한다 | |  |

## SRS 보강 요청

| TC | 규칙 | 부족한 내용 | 필요한 보강 |
|---|---|---|---|
| 1 | 6 | `Grid_Active_Power`가 어느 보고 지표(`rid`, 예 `grid_200_W`)·`qualifier`·`telemetryPeriod`로 나오는지 없어 `Avg`/`Max`를 확인할 지표를 정할 수 없음 | 확인할 지표 `rid`와 `qualifier` |
| 1 | 6 | REQ-19 `tenMultiplier` -2 지표를 확인하는 구체적 지표·기대 값이 없음 | 확인 지표와 반올림 결과 예시 |
| 1 | 6 | REQ-16 `Negative` 지표 이름과 기대 값이 없음 | 확인 지표 이름, 기대 보고 값 |
| 1 | 6 | REQ-18 기동 직후 첫 보고(첫 구간 전 0)를 만드는 energy_monitor 재기동 절차가 없음 | 재기동 절차와 첫 구간 길이 |
| 1 | 6 | REQ-20 샘플 수로 평균이 바뀌는지 확인할 지표·기대 값이 없음 | 확인 지표, 판정 기준 |
| 1 | 6 | `qualifier`가 `NA`·그 외(마지막 값, `Normal` 경고 로그) 경우의 검증 방법(REQ-17)이 검증 방법 표에 없음 | 마지막 값·경고 로그 검증 조건 |