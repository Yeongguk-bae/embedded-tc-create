# 조작 경로 사전

SRS에는 없지만 실제 시험에서 쓰는 조작 경로. TC 작성 규칙 6-1의 근거 3번.
리뷰에서 조작 경로를 지적받거나 사람이 쓴 TC에서 새 경로를 찾으면 추가한다.

| 설정 키 / 기능 | 조작 경로 | 선택 값 | 출처 |
|---|---|---|---|
| `EMS_Energy_Policy` (Energy Policy) | Web HMI `Configuration > Basic power control > Power Control > Operation Mode > EMS Energy Policy` | Standby(0), Self Consumption(1), Manual Charge(3), Manual Discharge(4), Time of Use(5), Charge from Solar(6), Charge from Solar and Grid(7). 그 외 값(2, 8 등)은 UI에서 고를 수 없어 `mosquitto_pub`로 넣는다 | G2T-2748 (경로는 2026-11-23 WebHMI 수집으로 보정) |
| `MPU_Operation_CMD` (운전 명령) | Web HMI `Configuration > Basic power control > Power Control > Operation Mode > MPU Operation CMD` | NOP / Auto / Manual. **`Engineer Control Mode` Enable일 때만 바꿀 수 있다.** Engineer Disable일 때 NOP는 Standby, Auto는 Self Consumption에 대응한다. Manual을 지정하면 `Power Control Point`를 설정할 수 있다. 사용자 수동 제어는 Manual에서만 가능. SID0607 강제 충·방전 명령은 `EMS Energy Policy`(Time of Use 등) 상태에서도 시작하며, 끝나면 그 정책으로 돌아온다 | G2T-2871 리뷰 (2026-11-24) |
| `Power_Control_Point` (Manual 제어 기준) | 같은 화면 `Power Control Point` | Battery(0): `Battery Target Power`(-23000~23000 W, **양수 방전 / 음수 충전**)와 `PV Power Limit`(0~38400 W, 충전 중 PV 제한, 0이면 발전 안 함)을 정한다. System(1): `System Target Power`(-48000~48000 W)로 PV·배터리·Grid 전체를 써서 충전 또는 방전한다 | G2T-2871 리뷰 (2026-11-24) |

## WebHMI 설정 항목 수집 (사용자 PC에서 실행)

WebHMI는 사내망 장비라 클라우드 세션에서는 접근할 수 없다. **사용자 PC의 Copilot CLI**에서 수집한다.

1. 준비 (PC, 처음 한 번)
   - `npm install -g @github/copilot` → 레포 클론 → 레포 폴더에서 `copilot` 실행
   - 브라우저 도구(Playwright MCP) 추가: CLI에서 `/mcp add` → 이름 `playwright`, 명령 `npx @playwright/mcp@latest`
2. 요청 예: "WebHMI `http://<장비 IP>` 들어가서 설정 메뉴 전부 수집해서 docs/ui-paths.md에 적어줘"
3. 수집 규칙
   - **읽기만 한다.** 설정 값을 바꾸거나 저장·적용·재부팅 버튼을 누르지 않는다.
   - 로그인 ID·비밀번호, 장비 IP·시리얼은 파일에 적거나 커밋하지 않는다.
   - 메뉴를 끝까지 펼쳐 **화면 경로 / 항목 이름 / 입력 형태(선택·숫자·토글) / 선택지·범위 / 대응 설정 키(알면)**를 적는다.
   - 결과는 아래 **WebHMI 설정 항목** 표에 넣고 commit·push한다.

## WebHMI 설정 항목

**이 표에 있는 항목은 TC에서 WebHMI 페이지에서 설정을 변경해 본다** (규칙 6-1 근거 3). UI에서 고를 수 없는 값만 `mosquitto_pub`·API로 넣는다.

- 수집: 2026-11-23, 테스트 장비 WebHMI (읽기 전용, 값 변경 없음), Grid IEEE1547(840002). Configuration 메뉴만 수집.
- 상단 메뉴: Main / Device Versions / Monitoring / GridControl / **Configuration** / Test / Service / Command / DB Records / Logout
- 모든 탭 하단의 `Apply Changes`를 눌러야 설정이 적용된다 → TC 스텝: "값을 바꾸고 `Apply Changes`를 누른다".
- Power Control의 일부 항목은 `Engineer Control Mode` = Enable(1)일 때만 설정할 수 있다 (항목별 여부는 미확인).
- 미수집: GridControl, Test, Service, Command 메뉴 / System Setting·Power Control 하단 일부 항목.

| 경로 (Configuration >) | 섹션 | 주요 항목 (범위/옵션) |
|---|---|---|
| Basic & installation settings > Basic Setting | Battery Setting | Battery Installation Status (Battery 1~4, 0~15), BatteryN Charge Limit (-8000~0 W), BatteryN Discharge Limit (0~11960 W) |
| Basic & installation settings > Nameplate | ESS | Tau Coefficient (0~6), Grid Target Voltage (208/240 V), Max Apparent Power Limit, Export P min, Import P min, VarMax Over/Under Excited, PFMin Over/Under Excited, Charge/Discharge Rate Setting, Charge Rate VA Setting, Active Power (Over/Under Excited) Setting |
| Basic & installation settings > Nameplate | MI | Grid Target Voltage (208/240 V), Max Apparent Power Limit, PFMin Over/Under Excited (±0.85~1) 등 |
| Basic & installation settings > System Setting | ESS Control | ESS Install Num (0~2), Grid Load Backup Priority Mode, ESS Charge/Discharge Current Limit (A), ESS Operating Mode (Unrestricted / Import Only / Export Only / No Exchange) |
| Basic & installation settings > System Setting | Site Setting | Grid Ex/Im P Limit, Tot ESS to Grid Ex/Im P Limit, Tot ESS Ex/Im P Limit, MI Nameplate Power |
| Basic & installation settings > System Setting | System External Device Control | MSP Installed Flag, MSC Installed Point, Ext Relay Box1~3 Installed (Not Installed / Load / Generator) 등 |
| Basic & installation settings > External Connection | IEEE2030.5 | IEEE2030 5 Curve Type ESS / MI (None, FreqWatt, HFRT/HVRT/LFRT/LVRT, Volt-Var, Volt-Watt, WattPF, Watt-Var 등), IEEE2030 5 Curve Flag ESS / MI (Disable/Enable) |
| Basic & installation settings > ESS | ESS Setting | Inverter Max output Power, Grid Target Frequency (50~60 Hz), Advanced HUB Installed, System Commissioning Status (In Progress/Done/Validation), PV Type (None/Micro Inverter/External Inverter), HUB Installed Flag |
| Basic & installation settings > ESS | Battery Setting | ESS1/ESS2 Battery number (0~4), Battery Backup SOC, Battery Hysteresis Low (5~40) / High (60~95) |
| Basic & installation settings > ESS | System Derating | Derating Flag, Derating Start Temp (℃), Derating Value (%) |
| Basic & installation settings > SEP2 Controller | UL1741 SB / CSIP / IEEE2030.5 | 1741sb enabled, csip enabled, sep2 device setting, sep2 server ip / port / url |
| Basic & installation settings > JA12 Compliance | JA12 Compliance | ja12 compliance enabled, ja12 compliance capacity (Wh), ja12 override timer start |
| Basic power control > Power Control | Operation Mode | Engineer Control Mode, **EMS Energy Policy** (STANDBY, SELF_CONSUMPTION, MANUAL_CHARGE, MANUAL_DISCHARGE, TIME_OF_USE, CHARGE_FROM_SOLAR, CHARGE_FROM_SOLAR_AND_GRID), MPU Operation CMD (NOP/Auto/Manual), Power Control Point (Battery/System), System/Battery Target Power, PV Power Limit |
| Basic power control > Power Control | External PV Setting | Ext PV Installed Flag, Mixed Tariff |
| Basic power control > Power Control | Feed In Setting | Feed In Limit Flag |
| Basic power control > Power Control | FCOC/BBOC Setting | Busbar Protection Flag, MSP Busbar Rating, DER CB Rating, Sub Panel Busbar Rating |
| Basic power control > Power Control | MI Setting | Power Ctrl Time (500~30000 ms), Power Ctrl Limit Min 등 (하단 항목 미수집) |
