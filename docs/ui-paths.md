# 조작 경로 사전

SRS에는 없지만 실제 시험에서 쓰는 조작 경로. TC 작성 규칙 6-1의 근거 3번.
리뷰에서 조작 경로를 지적받거나 사람이 쓴 TC에서 새 경로를 찾으면 추가한다.

| 설정 키 / 기능 | 조작 경로 | 선택 값 | 출처 |
|---|---|---|---|
| `EMS_Energy_Policy` (Energy Policy) | Web HMI `Configuration > Basic power control > Energy Policy` | Standby(0), Self Consumption(1), Manual Charge(3), Manual Discharge(4), Time of Use(5), Charge from Solar(6), Charge from Solar and Grid(7). 그 외 값(2, 8 등)은 UI에서 고를 수 없어 `mosquitto_pub`로 넣는다 | G2T-2748 |
