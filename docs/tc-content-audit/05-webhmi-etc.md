# 05-webhmi-etc 점검 결과
- TC 38건 / SRS 12개 / 양호 9 · 보완 권장 23 · 확인 필요 6
- 그룹 요약:
  - Web HMI TC 대부분이 Expected를 "정상적으로 표시/설정 가능해야 함" + 항목 나열로만 쓴다. SRS에 있는 동작 기준(갱신 주기 2 s/10 s/1 s/3 s, Apply 확인 dialog, 적용 후 재조회, 재부팅 후 유지(BIS-07/08, BPC-05))은 빠져 있다.
  - 신규형 SRS(TOP/DSH/BIS/BPC/LGN/MAIN/MON/UPR ID)의 세부 규칙이 TC에 반영되지 않았다. Protocol Compatibility 비교 규칙(—, 강조, 숫자 비교), Monitoring의 장치 선택과 Auto-refresh badge, Device Versions의 PCS2 행 조건이 그 예다.
  - 기존 TC가 전혀 다루지 않는 요구: JA12 Compliance 탭(BIS-01/02/06), TOU Schedule(BPC-04), 로그인 성공 시 실패 횟수 초기화(LGN-06(b)), 업데이트 중 재부팅 시 로그인 페이지 표시(UPR-09).
  - Update 계열 TC(G2T-731, G2T-732)는 SRS 문구를 옮겨 적었거나 실행 스텝/Expected가 비어 있다. MQTT 토픽 prefix도 TC는 `emsp/all/update_monitor/...`, SRS는 `edge/update_monitor/all/...`로 서로 다르다.
  - 구형 SRS(AGSRS-519, AGSRS-520은 "외주 개발", AGSRS-474는 "Draft/subject to revision")는 비교 기준으로 약하다. SRS 보강이 필요할 수 있다.

- 표기: ✅ 확인됨 / △ 일부만 확인 / ❌ 누락

## AGSRS-522 [SRS][SID0107] Advanced monitoring & dashboard (신규형 — 요구 ID TOP/DSH/VER 형식, 검증 방법 표 없음, 완료)
- 연결 TC: G2T-2388, G2T-2517
- REQ 커버리지: TOP-01 △ G2T-2388 #1 (Storage 항목 불일치, 2 s 갱신·단위·`--` 표시 없음) / DSH-01 △ G2T-2388 #2 (구성 카드 미명시) / DSH-02 △ G2T-2517 #1 ((d) BPU 슬롯 표기, (e) 강조·— 판정, (f) 숫자 비교 누락) / DSH-03 ❌ / VER-01 ❌ / VER-02 ❌ (G2T-2637(AGSRS-507 연결)에서 같은 내용 확인함) / Log Export: AGSRS-525 SVC-07로 위임(대상 외)

### G2T-2388 [AC GEN2][WebHMI][Advanced Monitoring & Dashboard] Advanced monitoring & dashboard — 판정: 확인 필요
- 보완점 (기존 스텝 유지 전제):
  - [불일치·확인 필요] 스텝 #1 Storage usage: TC "root, log, db, etc.", SRS TOP-01 "Storage usage of the Log and SP partitions (%)". 근거: AGSRS-522는 TOP/DSH ID 체계로 다시 쓰였고 AGSRS-507/525를 참조한다. 최근 정리된 SRS로 보이지만, 실제 상단 바에 어떤 파티션이 나오는지 확인한 뒤 TC와 SRS 중 맞지 않는 쪽을 고쳐야 한다.
  - [구체화] 스텝 #1 Expected에 SRS 수용 기준 추가: "CPU usage는 1분 평균(%), Memory/Storage usage는 %, Temperature는 ℃로 표시되고 약 2초마다 갱신 되어야 함. 읽을 수 없는 값은 -- 로 표시 되어야 함"
  - [구체화] 스텝 #2 "Dashboard" / "Other relevant details" → DSH-01 기준: "로그인 직후 Main 페이지가 열리고 Information 탭에 Product Info, MPU Info, MCU Info, System Health, Protocol Compatibility, Network 카드가 순서대로 표시 되어야 함"
  - [누락] DSH-03: 스텝 #2 뒤에 Action "Web HMI > Main > Network 카드 확인 > Refresh 버튼 선택" / Expected "Network 정보가 읽기 전용으로 표시 되어야 함<br>* Ethernet : Internet status, Type (DHCP / Static), Address<br>* WiFi : 연결 상태, SSID, IP Address<br>* Cellular : Modem Serial Number, SIM Serial Number, Signal Strength<br>* Service > Network 화면과 값이 일치해야 함" 추가
- TC에만 있는 내용 (유지 권장): "Monitoring 등 다른 페이지로 이동해도 표시" (SRS "every screen after login"과 같은 뜻)

### G2T-2517 [AC GEN2][WebHMI][Advanced Monitoring & Dashboard] Protocol Version Info 확인 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] Expected PASS 기준에 DSH-02(e)(f) 추가: "Reference와 다른 값은 강조 표시 되어야 함", "버전은 점(.) 단위 숫자로 비교되어 02.08.04.12와 02.08.04.12.00은 같은 값, 앞의 v는 무시 되어야 함", "보고하는 장치가 없거나 Reference가 없는 행은 Status가 — 로 표시 되어야 함"
  - [구체화] DSH-02(d) BPU 열: "보고하는 BPU마다 슬롯 순서대로 한 줄씩 슬롯과 함께 표시 (예: 02.08.04.12.00 (B1), PCS 2대 구성 시 P2-B1). BPU가 없는 슬롯은 표시하지 않음"
  - [구체화] 표기 "UnSync" → SRS 표기 "Unsync" (화면 표기 확인)
- TC에만 있는 내용 (유지 권장): 각 펌웨어(MCU, PCS, BPU) 업데이트 후 확인한다는 전제, PASS/FAIL 판정 기준
- 참고: G2T-2630(AGSRS-507 MAIN-02)과 같은 카드를 점검한다. 보완할 때 두 TC의 판정 기준을 같게 맞추기를 권장한다.

## AGSRS-518 [SRS][SID0103] Basic Installation & Settings (신규형 — 요구 ID BIS 형식, 검증 방법 표 없음, 완료)
- 연결 TC: G2T-1968, G2T-2654, G2T-2655, G2T-2656, G2T-2657, G2T-2658, G2T-2659
- REQ 커버리지: BIS-01 △ (6개 탭 ✅ G2T-1968/2654/2655/2656/2657/2658, JA12 Compliance 탭 ❌) / BIS-02 △ (Basic Setting ✅ 1968 #1, Nameplate ✅ 2654, System Setting △ 2655 (Grid/ESS import·export power limit, `Ext_CT_Installed_Point` 미확인), External Connection ✅ 2656, ESS ✅ 2657, SEP2 Controller ✅ 2658, JA12 Compliance ❌) / BIS-03 △ (`Grid_Target_Frequency`·`Inverter_Max_output_Power` ✅ 2657 #1, `Grid_Ex_P_Limit`/`Grid_Im_P_Limit`/`Tot_ESS_Ex_P_Limit`/`Tot_ESS_Im_P_Limit` ❌) / BIS-04 ✅ (1968 #1, 2655 #1·#2, 2657 #1·#2. `Ext_PV_Installed_Flag`는 G2T-2653(AGSRS-508)에서 확인) / BIS-05 △ G2T-2659 #1 ((a) 범위 초과만 다룸, (b)~(e) ❌) / BIS-06 ❌ / BIS-07 ❌ / BIS-08 ❌
- 연결 TC 전체에 없는 항목: JA12 Compliance 탭 (BIS-01/02/06). 별도 TC로 만들거나 G2T-2658 뒤에 스텝을 추가하는 것을 검토한다. 초안: Action "Web HMI > Configuration > Basic & installation Settings > JA12 Compliance 탭 확인" / Expected "JA12 Compliance 설정이 정상적으로 가능해야 함<br>* ja12_compliance_enabled<br>* ja12_compliance_capacity (범위 [확인 필요])<br>* ja12_override_timer_start는 표시되지만 편집할 수 없고 Apply 대상에서 제외 되어야 함"

### G2T-1968 [AC GEN2][WebHMI][Basic Installation & Settings] Basic Setting 확인 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [누락] BIS-07/08: 스텝 #1 뒤에 Action "Battery 1 Charge Limit 값 변경 > Apply > 확인 dialog에서 확인" / Expected "확인 dialog에서 확인한 뒤에만 적용되고 성공 메시지가 표시 되어야 함. 적용 후 장비에서 설정을 다시 읽어 변경한 값이 표시 되어야 함" 추가. 이어서 Action "시스템 재부팅 후 Basic Setting 탭 재확인 (확인 후 원래 값으로 복원)" / Expected "변경한 값이 유지 되어야 함" 추가. 이 Apply 흐름은 G2T-2654~2658 탭에도 같으므로 이 TC 한 곳에 두면 된다.
  - [구체화] 스텝 #1 Expected "설정이 정상적으로 가능해야 함" → 위 Apply 결과로 판정하도록 고치고, "각 필드 아래 입력 범위가 표시 되어야 함"(BIS-05(a))을 추가
  - [확인 수단] 보조로 DB 저장 확인: `docker exec -it ac_system_gen2 sqlite3 /edge/db/<DB> "<SQL>"` (DB·테이블 이름 [확인 필요])

### G2T-2654 [AC GEN2][WebHMI][Basic Installation & Settings] Nameplate 설정 확인 — 판정: 양호
- 근거: BIS-02 Nameplate 항목(Max apparent power, PF min, VarMax, active power settings, `Grid_Target_Voltage`)을 ESS/MI 모두 범위까지 확인한다. TC가 SRS보다 자세하므로(Tau Coefficient, Export/Import P min, MI SetVrt/SetVMax 등) 유지하고, 이 범위들을 SRS에 반영하기를 제안한다.

### G2T-2655 [AC GEN2][WebHMI][Basic Installation & Settings] System Setting 확인 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [누락] BIS-02/03: 스텝 #1 Expected에 "* Grid Ex P Limit / Grid Im P Limit<br>* Tot ESS Ex P Limit / Tot ESS Im P Limit" 추가 (범위 [확인 필요]. SRS에 범위가 없어 SRS 보강이 필요할 수 있음)
  - [불일치·확인 필요] BIS-02 `Ext_CT_Installed_Point`: TC에 같은 이름의 항목이 없다. 스텝 #2의 C1,C2 / C3,C4 / Rogowski (Grid / Load / Disable) 또는 MSC Installed Point가 이 항목인지 확인한다.
- TC에만 있는 내용 (유지 권장): Grid Load Backup Priority Mode, ESS Operating Mode, E-Stop / Off-Grid / Output-Channel, Config 3rd Party ESS 선택지, CT Polarity 세부 항목(Production / Ext Production / Consumption CT 1~4 / Rogowski CT 1/2). SRS 반영 제안.

### G2T-2656 [AC GEN2][WebHMI][Basic Installation & Settings] External Connection 확인 — 판정: 양호
- 근거: BIS-02 External Connection(`IEEE2030_5_Curve_Type/Flag_ess/mi`)을 확인한다. Curve Type 목록은 TC에만 있으므로 유지한다. 참고로 목록에 "HVRT Must Trip"이 두 번 적혀 있다.

### G2T-2657 [AC GEN2][WebHMI][Basic Installation & Settings] ESS 설정 확인 — 판정: 양호
- 근거: BIS-02 ESS 탭 항목, BIS-03 `Grid_Target_Frequency`(50~60 Hz)·`Inverter_Max_output_Power`(0~100 %), BIS-04 `PV_Type`·Battery number(0~4)·Advanced HUB가 범위까지 SRS와 일치한다.

### G2T-2658 [AC GEN2][WebHMI][Basic Installation & Settings] SEP2 Controller 설정 확인 — 판정: 양호
- 근거: BIS-02 SEP2 Controller의 Enable flags(UL1741 SB / CSIP / SEP2)와 `sep2_server_ip/port/url`을 모두 확인한다.

### G2T-2659 [AC GEN2][WebHMI][Basic Installation & Settings] 입력 값 검증 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] 스텝 #1 Expected "저장이 불가해야 함" → BIS-05(e) "해당 필드에 inline 에러 메시지가 표시되고 어떤 변경도 적용되지 않아야 함"
  - [누락] BIS-05(b)(c): 스텝 #1 뒤에 Action "임의의 설정 > ① 정해진 소수 자리수를 넘는 값 입력 ② 필수 필드를 비움 ③ +, -, . 만 입력 > Apply 시도" / Expected "각 경우 필드에 inline 에러 메시지가 표시되고 Apply가 되지 않아야 함" 추가
  - [누락] BIS-05(a)(d): Action "임의의 숫자 필드와 drop-down 필드 확인" / Expected "숫자 필드 아래에 입력 범위가 표시 되어야 함. drop-down에는 정의된 선택지만 있고 min/max를 벗어난 선택지는 없어야 함" 추가
  - [구체화] BIS-05(a)에 따라 파라미터 설정에 범위가 없는 항목은 선택한 Grid code의 Grid Master 표 범위를 따른다. 시험할 때 Grid code를 Data에 적기를 권장한다.
  - [누락] BIS-06: JA12 탭 스텝을 따로 만들지 않으면 여기에 "읽기 전용 항목(예: ja12_override_timer_start)은 편집할 수 없고 Apply 대상에서 제외 되어야 함" 추가
- TC에만 있는 내용 (유지 권장): "허용하지 않는 문자 입력"

## AGSRS-508 [SRS][SID0102] Configuration-Basic power control (신규형 — 요구 ID BPC 형식, 검증 방법 표 없음, 완료)
- 연결 TC: G2T-1967, G2T-2653
- REQ 커버리지: BPC-01 △ G2T-2653 #1~#5 (`Engineer_Control_Mode`·`EMS_Energy_Policy` 선택지 없음) / BPC-02 △ G2T-1967 #1 (Battery Target Power·PV Power Limit 조건 불일치, tooltip 미명시) / BPC-03 ❌ / BPC-04 ❌ / BPC-05 ❌

### G2T-1967 [AC GEN2][WebHMI][Configuration-Basic Power Control] Engineer Control Mode Interlock 확인 — 판정: 확인 필요
- 보완점 (기존 스텝 유지 전제):
  - [불일치·확인 필요] Battery Target Power·PV Power Limit 편집 조건: TC "Engineer Control Mode Enable(1) + Power Control Point 0(Battery/PV)", SRS BPC-02 "Engineer = Enable **and** MPU_Operation_CMD = Manual **and** Power_Control_Point = Battery". 근거: SRS 표는 "the above **and**"로 조건을 누적한다고 적었다. TC의 System Target Power 조건에는 MPU_Operation_CMD = Manual이 들어 있어 Battery/PV 조건에서만 빠진 것은 누락일 수 있다. MPU Operation CMD = Auto 상태에서 실제로 편집되는지 확인한다.
  - [구체화] "변경 불가 사유를 표시" → SRS 기준 "비활성 항목에 사유가 tooltip으로 표시 되어야 함"
  - [구체화] 스텝 #1 뒤에 조건별 확인 스텝 추가 (값을 Apply하지 않고 편집 가능 여부만 확인. 화면에서 선택만 해도 연동되는지, Apply 후에 연동되는지는 [확인 필요]):
    - Action "Engineer Control Mode = Disable" / Expected "EMS Energy Policy만 편집 가능하고 MPU Operation CMD, Power Control Point, System/Battery Target Power, PV Power Limit은 비활성 + tooltip 표시 되어야 함"
    - Action "Engineer Control Mode = Enable, MPU Operation CMD = Auto" / Expected "MPU Operation CMD는 편집 가능하고 EMS Energy Policy, Power Control Point는 비활성 되어야 함"
    - Action "MPU Operation CMD = Manual, Power Control Point = System" / Expected "System Target Power는 편집 가능하고 Battery Target Power, PV Power Limit은 비활성 되어야 함"
    - Action "Power Control Point = Battery" / Expected "Battery Target Power, PV Power Limit은 편집 가능하고 System Target Power는 비활성 되어야 함" (실제로 Apply할 때는 Battery Target Power ±3000 W 이내)
- TC에만 있는 내용 (유지 권장): 각 조건의 레지스터 값 표기(0/1/2)

### G2T-2653 [AC GEN2][WebHMI][Configuration-Basic Power Control] Power Control 설정 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [누락] BPC-01: 스텝 #1 Expected에 "* Engineer Control Mode (Disable / Enable)<br>* EMS Energy Policy (STANDBY / SELF_CONSUMPTION / MANUAL_CHARGE / MANUAL_DISCHARGE / TIME_OF_USE / CHARGE_FROM_SOLAR / CHARGE_FROM_SOLAR_AND_GRID)" 추가
  - [불일치·확인 필요] 스텝 #4 Sub Panel Busbar Rating: TC에 "확인 필요 범위 지정 안되있음"이라고 적혀 있고, SRS BPC-01에도 단위(A)만 있다. SRS 보강이 필요할 수 있다.
  - [누락] BPC-03: 스텝 #5 뒤에 Action "임의 항목에 범위 밖 값 입력 (예: Power Ctrl Time 499, MSP Busbar Rating 1001) > Apply 시도" / Expected "필드에 inline 에러가 표시되고 Apply가 차단 되어야 함" 추가
  - [누락] BPC-04 TOU Schedule: Action "Engineer Control Mode = Disable, EMS Energy Policy = TIME_OF_USE 선택" / Expected "TOU schedule panel이 표시 되어야 함"을 추가한다. 이어서 Action "schedule 1개 추가 (이름, 날짜 범위 MM/DD) > 요일별 operation을 15분 단위로 추가 > Apply" / Expected "operation 선택지는 CHARGE_FROM_SOLAR / CHARGE_FROM_SOLAR_AND_GRID / MAXIMIZE_EXPORT / MAXIMIZE_SELF_CONSUMPTION / LIMIT_EXPORT 이어야 함. Apply 후 다시 조회해도 schedule이 유지 되어야 함"을 추가한다. SRS에 명시된 예외(BPC-04(a)(b)(d)): 이름이 비거나 중복됨, 날짜 범위 겹침, 종료 시각이 시작 시각보다 빠르거나 같음, 같은 요일 operation 겹침, schedule 12개·operation 10개 초과. 이때는 경고가 표시되고 저장되지 않아야 한다. 필요하면 추가한다.
  - [누락] BPC-05: Action "임의 항목 값 변경 > Apply > 확인 dialog 확인 > 시스템 재부팅 후 재확인 (확인 후 원래 값으로 복원)" / Expected "확인한 뒤에만 적용되고 성공/실패 메시지가 표시 되어야 함. 적용 후 장비 값으로 다시 조회되어 표시되고, 재부팅 후에도 유지 되어야 함" 추가
  - [구체화] 스텝 #1~#5 Expected "설정이 가능해야 함" → BPC-05의 Apply 결과로 판정
- TC에만 있는 내용 (유지 권장): 없음 (범위가 SRS와 모두 일치)

## AGSRS-520 [SRS][SID0105]Error display (구형 — Acceptance Criteria, "외주 개발 구현 기능", 완료)
- 연결 TC: G2T-1418
- REQ 커버리지: CAN ID 비트 마스킹으로 에러 판정 △ #2 (Error Code Test로 간접 확인) / 장치별 분류(MCU·ESS Grid/PCS/BDC/MCU·BPU/BPU MCU) △ #2 (예시가 BPU뿐) / F·W·A 등급 분류 △ #4 (Data에만 표기, Expected 없음) / 실시간 검출·표시 ✅ #4 / 에러별 상태 표시(status flag) ❌ / 발생 시각·종류·장치 기록 △ #4 (장치 누락) / 동시 다중 에러 누락 없음 △ #4 (동시에 발생시키는 Action 없음)

### G2T-1418 [AC GEN2][WebHMI][Error Display] Error Display — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] 스텝 #2 Expected "Error code가 정상 적용 되어야함" → "Apply 후 선택한 에러 코드(예: B12209W)가 발생 상태로 반영 되어야 함"
  - [누락] 다중 에러: 스텝 #2 뒤에 Action "MCU / PCS / BPU 탭에서 Fault, Warning, Alarm 비트를 각각 1개 이상 동시에 설정 > Apply" / Expected "설정한 모든 에러가 Error History에 빠짐없이 표시되고 F / W / A 등급이 구분 되어야 함" 추가 (SRS 분류: MCU Grid(F,W,A)·System(W,A)·PV(W,A)·MCU(W,A)·DER1~4(W), ESS Grid/PCS/BDC/MCU(F,W,A), BPU·BPU MCU(F,W))
  - [구체화] 스텝 #4 Expected "에러 발생 시간, 종류" → "에러 발생 시간, 종류(F/W/A), 발생 장치" (SRS: timestamp, error type, affected component)
  - [누락] 클리어: 스텝 #4 뒤에 Action "Error Code Test에서 설정한 비트 해제 > Apply" / Expected "해당 에러의 클리어가 실시간으로 반영 되어야 함 (표시 방식 [확인 필요])" 추가. 기존 Expected에 "발생/클리어 실시간 반영"이 있지만 이를 실행하는 Action이 없다.
  - [확인 수단] 보조: AGSRS-507 MON-06 기준으로 Monitoring 각 탭 Error history에서 최신 항목이 맨 위에 오고 새로 발생한 에러 코드가 강조되는지 확인
- TC에만 있는 내용 (유지 권장): Test > Error Code Test 화면으로 에러 발생, MI/JF2 탭, BPU_Monitoring_Data / MCU_Warning_Flag0 bit6 예시. SRS에 Error Code Test 절차와 MI/JF2 분류를 반영하기를 제안한다 (구형 SRS이므로 보강이 필요할 수 있음).
- 참고: 스텝 #1, #3의 Expected가 비어 있다.

## AGSRS-519 [SRS][SID0104] Grid profile management (구형 — Acceptance Criteria, "외주 개발 구현 기능", 완료)
- 연결 TC: G2T-1445, G2T-1446
- REQ 커버리지: Grid Profile 문서 기준 값 관리 △ G2T-1445 #2 (문서 미정) / Web HMI에서 JSON 형식으로 관리 ❌ / Profile 변경 시 Default 로드·적용 △ G2T-1445 #1·#2 / 로드한 값 사용자 수정 ✅ G2T-1446 #1 / 범위·소수 자리 검증 △ G2T-1446 #2 (소수 자리 ❌) / 잘못된 입력 거부·에러 표시 ✅ G2T-1446 #2 / 영구 저장·제어 로직 반영 △ G2T-1446 #1 (새로고침만 확인, 재부팅·제어 반영 ❌)

### G2T-1445 [AC GEN2][WebHMI][Grid Profile Management] Grid profile Default 확인 — 판정: 확인 필요
- 보완점 (기존 스텝 유지 전제):
  - [불일치·확인 필요] 스텝 #2 Data가 "Grid Profile Default 문서 확인 후 보완 예정"으로 비교 기준이 정해지지 않았다. SRS도 "Grid Profile (Advanced Setting) documentation"만 언급한다. 기준 문서의 이름·버전·위치를 Data에 적어야 한다. 구형 SRS라 SRS 보강이 필요할 수 있다.
  - [구체화] 스텝 #2 Expected "정상적인 Default 값" → "Grid Code 변경 후 Configuration의 각 항목 값이 <기준 문서/버전>의 해당 Grid Profile Default 값과 일치 해야 함"
  - [누락·확인 필요] SRS "manage grid profiles in JSON format": 관련 UI(JSON 가져오기/내보내기 등)가 있는지 확인하고, 있으면 스텝을 추가한다.
- TC에만 있는 내용 (유지 권장): Web HMI > Grid Control > Grid Code 변경 경로, "모든 Grid Profile 확인"

### G2T-1446 [AC GEN2][WebHMI][Grid Profile Management] Grid Profile 값 변경 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [누락] 소수 자리 검증: 스텝 #2 뒤에 Action "Grid Profile 설정 값 > 허용 소수 자리수를 넘는 값 입력 > Apply Changes 클릭" / Expected "에러 메시지를 출력하고 설정 저장이 불가 해야 함" 추가
  - [구체화] 스텝 #1 "페이지 새로 고침"에 이어 "시스템 재부팅 후에도 변경한 값이 유지 되어야 함" 추가 (SRS "store updated values persistently")
  - [불일치·확인 필요] 스텝 #2 예시 메시지 "Battery1_Charge_Limit must be greater than or equal to -8000"은 Basic Setting(AGSRS-518) 항목이다. Grid Profile 항목의 예시로 바꿀지 확인한다.
  - [확인 수단] SRS "apply them to relevant control logic"을 확인할 방법을 정해야 한다 [확인 필요].
- TC에만 있는 내용 (유지 권장): 페이지 새로 고침 후 유지 확인

## AGSRS-521 [SRS][SID0106] Login (신규형 — 요구 ID LGN 형식, 검증 방법 표 없음, 완료)
- 연결 TC: G2T-2579, G2T-2580, G2T-2581, G2T-2582, G2T-2583, G2T-2584, G2T-2585, G2T-2586
- REQ 커버리지: LGN-01 ✅ G2T-2579 #1 / LGN-02 △ G2T-2580 #1 (메시지 문구 미명시) / LGN-03 ✅ G2T-2581 #1 / LGN-04 ✅ G2T-2582 #1 (token 발급 확인 수단 없음) / LGN-05 △ G2T-2583 #1~#3, G2T-2584 #1 (잠금 메시지 전체 문구, #3 PW 비움 미명시) / LGN-06 △ G2T-2584 #1~#4 ((b) 로그인 성공 시 실패 횟수 초기화 ❌) / LGN-07 ✅ G2T-2585 #1~#3 / LGN-08 ✅ G2T-2586 #1

### G2T-2579 [AC GEN2][WebHMI][Login] 로그인 화면 및 비밀번호 마스킹 검증 — 판정: 양호
- 근거: LGN-01의 네 가지(필드·버튼, 마스킹/토글, Enter 로그인, 진행 중 버튼 비활성)를 모두 PASS/FAIL로 확인한다.

### G2T-2580 [AC GEN2][WebHMI][Login] 로그인 입력값 유효성 및 공백 처리 검증 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] Expected "해당 안내 메시지" → 1) "Please enter User ID." 2) "Please enter Password." 3) 앞뒤 공백이 무시되어 ID가 빈 값이 되므로 "Please enter User ID."가 예상된다 (3)은 SRS에 직접 적혀 있지 않으므로 화면에서 확인)
- TC에만 있는 내용 (유지 권장): 개발자 도구 Network 탭에서 요청이 없음을 확인하는 방법 (SRS "shall not send a login request"를 확인하는 수단으로 적합)

### G2T-2581 [AC GEN2][WebHMI][Login] 로그인 요청 시 비밀번호 암호화 전송 검증 — 판정: 양호
- 근거: LGN-03을 충족한다(64자리 hex SHA-256, 평문 없음). auth_secret 예시는 TC에만 있으므로 유지한다.

### G2T-2582 [AC GEN2][WebHMI][Login] 정상 로그인 후 메인 화면 및 API 접근 검증 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [확인 수단] 보조: "개발자 도구 Network 탭에서 로그인 응답에 access token이 포함 되어야 함" 추가 (LGN-04 "issue an access token". 응답 필드 이름 [확인 필요])
  - [구체화] Expected "Main 페이지로 이동하고, 메뉴와 API가 정상 동작함" → "Main 페이지(Information 탭: Product Info, MPU Info, MCU Info, System Health, Protocol Compatibility, Network)로 이동하고, 사이드 메뉴의 각 화면에 데이터가 표시되며 Network 탭에 401 응답이 없어야 함" (AGSRS-522 DSH-01)

### G2T-2583 [AC GEN2][WebHMI][Login] 로그인 실패 조건별 오류 메시지 검증 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] 스텝 #3 Expected에 "Password 입력란이 비워져야 함" 추가 (LGN-05: 로그인 실패 시 원인과 관계없이 Password 입력란을 비움)
- TC에만 있는 내용 (유지 권장): 스텝 #2의 미등록 ID 메시지 전체 문구 (SRS는 일부를 "…"로 생략)

### G2T-2584 [AC GEN2][WebHMI][Login] 로그인 실패 횟수 기반 계정 잠금 및 잠금 해제 정책 검증 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [누락] LGN-06(b): 스텝 #2 뒤에 Action "잘못된 PW로 9회 로그인 → 올바른 PW로 로그인 → 로그아웃 → 잘못된 PW로 1회 로그인 → 올바른 PW로 로그인" / Expected "PASS - 성공한 로그인으로 실패 횟수가 초기화되어 잠기지 않고 로그인됨<br><br>FAIL - "Login is locked…"가 뜸" 추가
  - [구체화] 스텝 #1 Action "잘못된 PW로 10회" → "첫 실패부터 1시간 이내에 잘못된 PW로 10회" (LGN-06(a)). Expected에 전체 문구 "Login is locked due to too many failed attempts. Please try again later."와 그 아래에 남은 잠금 시간 표시, Password 입력란 비워짐(LGN-05) 추가
  - [구체화] 스텝 #2 "30분"의 기준을 "마지막 실패 시점부터 30분"으로 명시
- TC에만 있는 내용 (유지 권장): 스텝 #3의 미등록 ID 11회 후 등록 ID가 영향을 받지 않는지 확인

### G2T-2585 [AC GEN2][WebHMI][Login] 로그인 세션 유지 및 만료 정책 검증 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] 스텝 #1 FAIL 기준이 PASS와 같다("로그인 상태가 유지되고 Main으로 복귀함"). FAIL을 "로그인 화면으로 이동함 (로그인 상태가 풀림)"으로 고치기를 제안한다.
  - [불일치·확인 필요] 스텝 #1 "Main으로 복귀함": SRS LGN-07(b)는 새로고침 후 로그인 유지만 정하고 어느 화면으로 돌아가는지는 정하지 않았다. 실제 동작을 확인한 뒤 TC는 유지하고 SRS 반영을 제안한다.
- TC에만 있는 내용 (유지 권장): 스텝 #2 "개발자 도구에서 exp가 지난 토큰으로 바꾼 뒤 F5" (24시간을 기다리지 않는 방법)

### G2T-2586 [AC GEN2][WebHMI][Login] 로그아웃 및 로그아웃 확인 동작 검증 — 판정: 양호
- 근거: LGN-08의 확인 dialog(Cancel/확인), 로그인 화면 이동, 뒤로가기·F5로 다시 들어갈 수 없음(세션 삭제)을 확인한다.

## AGSRS-507 [SRS][SID0101] Real-time device monitoring (신규형 — 요구 ID MAIN/DEV/MON 형식, 검증 방법 표 없음, 완료)
- 연결 TC: G2T-1966, G2T-2423, G2T-2426, G2T-2609, G2T-2610, G2T-2611, G2T-2613, G2T-2614, G2T-2630, G2T-2637, G2T-239
- REQ 커버리지: MAIN-01 ✅ G2T-239 #2, G2T-2613 #1, G2T-2614 #1 / MAIN-02 △ G2T-2630 #1 (PCS2 열 조건, (a) BPU 슬롯, (b) 강조, (c) 숫자 비교, (d) — 처리 누락) / MAIN-03 △ G2T-2423 #1 (10 s 갱신·수동 Refresh ❌) / MAIN-04 ❌ / DEV-01 ✅ G2T-2637 #1~#3 / DEV-02 ❌ / DEV-03 ❌ / MON-01 ✅ G2T-1966, 2426, 2609, 2610, 2611 / MON-02 ❌ / MON-03 ❌ / MON-04 ❌ / MON-05 △ G2T-1966 #1 (항목 이름만) / MON-06 △ (Error history 항목 이름만) / MON-07 ❌ (SRS에 명시된 예외)

### G2T-1966 [AC GEN2][WebHMI][Real-time Device Monitoring] MCU Monitoring 확인 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [누락] MON-03: 스텝 #1 뒤에 Action "Auto-refresh ON 상태에서 값 변화 확인 > Auto-refresh OFF > 다시 ON" / Expected "ON : 약 1초마다 갱신되고 상태 badge가 Live<br>OFF : 갱신이 멈추고 마지막 값이 유지되며 badge가 Paused<br>다시 ON : 갱신이 다시 시작되고 badge가 Live 되어야 함" 추가 (Auto-refresh 동작은 다른 탭도 같으므로 이 TC 한 곳에 두면 된다)
  - [구체화] MON-05: Install Status / Available Status → "ESS1–4, Micro Inverter, External Inverter, Expanded/Legacy PV, Battery Expansion, External Grid CT, MID, Ext. Relay Box, Generator 각각의 설치 상태·가용 상태가 표시되고 Basic & installation settings 설정과 일치 해야 함"
  - [구체화] MON-04: "각 값은 정해진 단위로 표시되고, 버전은 V01.01.01.06 형식, bit flag·enum은 label로 표시되며, 값이 없으면 placeholder로 표시 되어야 함"
  - [구체화] MON-06: Error history → "Number, Date/Time, Error Lists가 표시되고 최신 항목이 맨 위, 새로 발생한 에러 코드는 강조 표시 되어야 함"
  - [누락] SRS에 명시된 예외 MON-07(통신 실패 시 No data 표시, 통신이 돌아오면 자동 재개): 실물 장비에서 재현할 방법이 [확인 필요]. 방법이 있으면 선택 스텝으로 추가한다.

### G2T-2423 [AC GEN2][WebHMI][Real-time Device Monitoring] System Health 확인 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] MAIN-03: Expected에 "System Health는 약 10초마다 자동 갱신되고, 수동 Refresh 버튼을 누르면 바로 갱신 되어야 함" 추가
- TC에만 있는 내용 (유지 권장): 장치별 Qcells SPI / CAN 연결 상태와 Protocol RID (SRS "each device"를 구체화한 것). SRS 반영 제안.

### G2T-2426 [AC GEN2][WebHMI][Real-time Device Monitoring] MPU Monitoring 확인 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] MON-03(a): Expected에 "Auto-refresh ON에서 MPU 데이터는 약 3초마다, 천천히 바뀌는 MPU 데이터는 약 10초마다 갱신 되어야 함" 추가 (10초 대상 항목 [확인 필요])
  - [구체화] MON-04 단위/변환 표시와 MON-06 Error history 기준을 G2T-1966과 같은 문구로 추가

### G2T-2609 [AC GEN2][WebHMI][Real-time Device Monitoring] MicroInverter Monitoring 확인 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] MON-03(a): Expected에 "Auto-refresh ON에서 약 1초마다 갱신 되어야 함" 추가
  - [구체화] MON-04: "MI F/W 버전은 V01.01.01.06 형식, state·alarms는 label로 표시 되어야 함". MON-06 Error history 기준은 G2T-1966과 같은 문구로 추가

### G2T-2610 [AC GEN2][WebHMI][Real-time Device Monitoring] PCS Monitoring 확인 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [누락] MON-02: 스텝 #1 뒤에 Action "PCS #1 / #2 선택 변경" / Expected "선택한 PCS의 데이터로 화면이 바뀌어야 함" 추가 (PCS 2대 구성일 때)
  - [구체화] MON-03(a): "Auto-refresh ON에서 약 1초마다 갱신 되어야 함". MON-04 단위/변환, MON-06 Error history 기준은 G2T-1966과 같은 문구로 추가

### G2T-2611 [AC GEN2][WebHMI][Real-time Device Monitoring] JF2S BMS Monitoring 확인 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [누락] MON-02: 스텝 #1 뒤에 Action "PCS 1–4, Pack 1–4 선택 변경" / Expected "선택한 PCS·Pack의 데이터로 화면이 바뀌어야 함" 추가
  - [구체화] MON-03(a): "Auto-refresh ON에서 약 1초마다 갱신 되어야 함". MON-04 단위 표시 추가

### G2T-2613 [AC GEN2][WebHMI][Real-time Device Monitoring] MPU Info 확인 — 판정: 양호
- 근거: MAIN-01 MPU Info 5개 항목(Model Name, EMS+ SW Version, Build Date, Grid Control Install Doc Version, System Commissioning Status)이 SRS와 일치한다.

### G2T-2614 [AC GEN2][WebHMI][Real-time Device Monitoring] MCU Info 확인 — 판정: 양호
- 근거: MAIN-01 MCU Info 7개 항목이 SRS와 일치한다 (ST8500 PE/RTE FW Version을 한 줄로 묶어 적음).

### G2T-2630 [AC GEN2][WebHMI][Real-time Device Monitoring] Protocol Compatibility 확인 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] MAIN-02: Expected에 "열은 MPU, MCU, PCS1, BPU, Status이고 PCS2(또는 PCS2의 BPU)가 프로토콜 버전을 보고하면 PCS2 열이 추가 되어야 함" 추가
  - [구체화] MAIN-02(a)(b): "BPU 열은 보고하는 BPU마다 한 줄씩 슬롯과 함께 표시(예: B1, PCS 2대일 때 P2-B1). MPU 값과 다른 값은 강조 표시 되어야 함"
  - [구체화] MAIN-02(c)(d): "버전은 점(.) 단위 숫자로 비교되어 02.08.04.12와 02.08.04.12.00은 같은 값이어야 함. 보고하지 않는 장치는 — 로 표시되고 비교에서 빠지며, 보고하는 장치가 없거나 MPU 값이 없으면 Status가 — 로 표시 되어야 함"
- 참고: G2T-2517(AGSRS-522 DSH-02)과 같은 카드를 점검하므로 판정 기준을 같게 맞추기를 권장한다.

### G2T-2637 [AC GEN2][WebHMI][Real-time Device Monitoring] Device Versions 확인 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] DEV-02: 스텝 #1 Expected에 "PCS1 행은 항상 표시되고, PCS2 행은 PCS2가 버전을 보고할 때만 표시 되어야 함" 추가
  - [구체화] DEV-03: "페이지에 들어가면 loading indicator가 표시되고, 장치가 보고하지 않은 버전은 — 로 표시되며 에러로 처리되지 않아야 함" 추가
  - [구체화] AGSRS-522 VER-01/02: 스텝 #1 Action에 "Device Versions 메뉴가 사이드 메뉴에서 Main 바로 아래에 있음"을 확인하는 내용 추가. 스텝 #2·#3 Expected에 "Protocol version은 DB에 저장된 값 그대로 v 접두어 없이(예: 01.10) 표시 되어야 함" 추가

### G2T-239 [AC GEN2][WebHMI][Real-time device monitoring] Product Info 확인 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] 스텝 #2 Expected "올바른 Product Info이 확인된다" → "11개 항목이 모두 표시되고 값이 장비 명판/출하 정보와 일치한다 (비교 기준 [확인 필요]). 값이 없는 항목은 — 로 표시된다" (MAIN-04)
  - [구체화] MAIN-04: 스텝 #1 Expected에 "Main 진입 시 loading indicator가 표시된 뒤 데이터가 표시된다" 추가

## AGSRS-474 [SRS][SID0112] Web-HMI Update Execution & Status Integration (구형 — REQ ID 없음, 일부 표가 "Draft / subject to revision", 완료)
- 연결 TC: G2T-2404
- REQ 커버리지: Configuration 식별(Solar Gen2 / TPO Optimized / Advanced) ❌ / 구성·실제 설치 기준 대상 목록, 미설치 장치 숨김 ❌ / 정책상 업데이트할 수 없는 대상 비활성+사유 ❌ / 대상별 FW 업로드 △ #1 / 대상별 파일 형식 제한 △ (G2T-2405 #4, AGSRS-526 연결) / 업로드 파일 저장 경로·이름 충돌 정책 ❌ / 업로드 정보(파일명·시간·대상·크기·버전·hash) ❌ / 현재 버전과 업로드 버전 함께 표시 ❌ / SHA256 계산·표시 ❌ / 업로드 크기·timeout 설정 ❌ / 여러 대상 업로드 ✅ #1 / 업데이트 실행 요청 ✅ #1 / 한 번에 하나씩·순차 실행 ✅ #1 (다른 요청 차단 확인은 없음) / 진행 표시(대상·상태·진행률) ✅ #1 / 결과 표시와 실패 사유 △ #1 (성공만)

### G2T-2404 [AC GEN2][WebHMI][SW Update feature] Web-HMI Update Execution & Status Integration — 판정: 확인 필요
- 보완점 (기존 스텝 유지 전제):
  - [불일치·확인 필요] 상태 용어: TC "IN_PROGRESS / DONE / FAILED"(AGSRS-474), AGSRS-526 UPR-03 "In Progress / Failed / Success", UPR-09 "Waiting / Updating... / Done / Failed". 근거: AGSRS-474는 "Draft", "subject to revision" 문구가 있는 구형이고 AGSRS-526은 UPR ID로 정리된 신규형이다. 화면 표기를 확인해 TC를 맞추고, AGSRS-474는 SRS 보강이 필요할 수 있다.
  - [누락] 업로드 정보: 스텝 #1 앞에 Action "Firmware Update > FW 파일 등록 후 파일 목록 확인" / Expected "파일별 파일명, 업로드 시간, 대상 장치, 파일 크기, 버전(파싱 가능할 때) 또는 SHA256 hash가 표시되고, 대상별 현재 설치 버전과 업로드 버전이 함께 표시 되어야 함" 추가 (AGSRS-474가 Draft이므로 실제 UI에 있는지 [확인 필요])
  - [누락] 대상 목록: Action "Firmware Update 화면 대상 목록 확인" / Expected "현재 구성과 실제 설치 장치에 맞는 대상만 표시 되어야 함 (예: TPO Optimized → EMS+, PCS, BPU, BMS, MI 표시, HUB 미표시)" 추가 (매트릭스가 "subject to revision"이므로 [확인 필요])
  - [구체화] 스텝 #1 Expected "업데이트가 정상적으로 완료 되어야 함" → "완료 후 대상별 성공/실패 결과가 표시되고, 실패하면 Update Monitor가 준 실패 사유 요약이 함께 표시 되어야 함"
  - [확인 수단] 보조: 업로드 파일 저장 경로 `ls /tmp/download/` (SRS가 예시로 든 경로 [확인 필요])
- TC에만 있는 내용 (유지 권장): "예) MPU+PCS+MCU" 조합

## AGSRS-526 [SRS][SID0112] Web-HMI Software Update Progress & Result Display (신규형 — 요구 ID UPR 형식, 검증 방법 표 없음, 완료)
- 연결 TC: G2T-2405
- REQ 커버리지: UPR-01 ❌ / UPR-02 △ #1 ((b) 파일별 %·전송 크기 ❌) / UPR-03 ❌ / UPR-04 ✅ #2 / UPR-05 △ #3 (장치별 성공/실패 아이콘 ❌, Done까지 유지와 불일치) / UPR-06 ❌ (SRS에 명시된 예외) / UPR-07 ✅ #2 / UPR-08 ❌ (SRS에 명시된 예외) / UPR-09 △ #3 (10초 후 로그인 화면만) / UPR-10 ❌ (SRS에 명시된 예외)

### G2T-2405 [AC GEN2][WebHMI][SW Update feature] Web-HMI Software Update Progress & Result Display — 판정: 확인 필요
- 보완점 (기존 스텝 유지 전제):
  - [불일치·확인 필요] 스텝 #3: TC "완료 메시지를 띄우고 10초 뒤 로그인 화면으로 이동", SRS UPR-05 "결과 화면은 사용자가 Done을 누를 때까지 유지". 반면 UPR-09는 "로그인 페이지에서 업데이트가 완료되면 Update Complete 후 10초 뒤 정상 로그인"이라고 한다. 근거: TC 예시에 MPU가 들어 있어 EMS가 재부팅되면 UPR-09 흐름이 맞을 수 있다. MPU 포함/미포함으로 Expected를 나눌지 확인한다.
  - [누락] UPR-01: 스텝 #1 Expected에 "진행 단계가 Creating upload sessions → Uploading firmware files → Finalizing update → Monitoring update progress 순서로 표시 되어야 함" 추가
  - [구체화] UPR-02(b): 스텝 #1 Expected에 "Uploading 중에는 파일별 진행률(%)과 전송 크기(예: 12.3 MB / 40.0 MB)가 표시 되어야 함" 추가
  - [누락] UPR-03: 같은 종류의 장치가 여러 대인 구성(예: BPU 2대 이상)에서 스텝 #2 Expected에 "해당 장치 종류의 진행률은 각 unit의 평균이고, 상태는 하나라도 진행 중이면 In Progress, 하나라도 실패하면 Failed, 모두 성공해야 Success. 현재 진행 중인 unit의 상태 메시지가 표시 되어야 함" 추가
  - [구체화] UPR-05: 스텝 #3 Expected에 "각 장치가 성공/실패 아이콘과 함께 나열 되어야 함" 추가
  - [누락] UPR-09: 스텝 #3 뒤에 Action "(MPU 포함 업데이트로 EMS가 재부팅되는 중) 로그인 페이지 접속" / Expected "System Update In Progress와 장치별 진행률·상태(Waiting / Updating... / Done / Failed)가 표시되고 로그인이 비활성 되어야 함. 완료되면 Update Complete와 결과가 표시되고 10초 뒤 정상 로그인 화면으로 바뀌어야 함" 추가
  - [불일치·확인 필요] 스텝 #4 "swu 외의 확장자"는 등록 불가로 되어 있다. AGSRS-474 파일 형식 표(Draft)는 EMS+ MPU만 `.swu`이고 MCU/PCS/BPU/BMS/MI/HUB는 `.bin`/`.swu`를 허용한다. 현재 정책을 확인해야 하고, AGSRS-474는 SRS 보강이 필요할 수 있다.
  - [누락·선택] SRS에 명시된 예외: UPR-06 (업로드 실패 시 "Failed to upload <file>: <reason>", CRC 오류는 별도 메시지, 업로드 세션 제거 후 초기 화면), UPR-08 (상태 조회 3회 연속 실패 시 "Unable to retrieve update status. Retrying..."), UPR-10 (세션 만료 메시지 후 로그인 페이지). 필요하면 추가한다.
- TC에만 있는 내용 (유지 권장): 스텝 #4 파일명 형식 검증, 스텝 #2 "Updating 1/2 device(s)... (1/2 completed)" 예시

## AGSRS-277 [SRS][SID1006] Docker Load 및 Pull 지원 (구형 — REQ ID 없음, Test Case Example 포함, 완료)
- 연결 TC: G2T-381
- REQ 커버리지: Pull 방식 지원 △ #1 (handler pull 모드, docker login/pull 수행 확인 ❌) / Load 방식 지원 ❌ (이 그룹에 해당 TC 없음) / Handler 스크립트 분리 운영 ❌ / result.json install 성공 코드 기록 ❌ / apply 단계 완료 △ #1 ("정상 업데이트 완료")

### G2T-381 [AC GEN2][Unified Edge Platform][UniEP Update Adapter & Installed-Criteria Handling] docker pull SWU 업데이트 후 docker version 확인 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] 스텝 #2 Expected "(추후 TEST 후 정확한 데이터 첨부 예정)"이 아직 비어 있다. 판정 기준을 "docker images에서 current 태그의 IMAGE ID와 같은 IMAGE ID를 가진 image의 TAG가 업데이트한 버전(R/D)과 일치 해야 함"으로 명시하기를 제안한다.
  - [확인 수단] SRS TC-DCK-01 "result.json에 install 성공 상태 코드 기록": 스텝 #1 뒤에 result.json 확인 스텝 추가 (경로·키·성공 코드 값 [확인 필요]. 값 추출은 `grep -oE '"<key>": ?[0-9]+' <path>/result.json` 형태)
  - [확인 수단] SRS TC-DCK-01 "Handler가 pull 모드로 실행되고 docker login 후 docker pull 수행": 로그 확인 스텝 추가 (로그 위치 [확인 필요])
  - [불일치·확인 필요] 스텝 #2는 /edge의 `ac_systgem_gen2_{version}.docker.tar.xz` 파일명과 비교한다. Pull 방식에서 이 로컬 파일과 비교할 근거가 SRS에 없으므로, Pull 업데이트 후 이 파일이 생기는지 확인해야 한다. 파일명 "systgem"은 오기일 수 있다.
  - [누락] Load 방식(SRS TC-DCK-02: 암호화 이미지 복호화 → docker load → 로컬 이미지 등록 → result.json → apply): 이 그룹에 해당 TC가 없다. 다른 그룹에 있는지 확인하고, 없으면 추가를 검토한다.
- TC에만 있는 내용 (유지 권장): R↔D 버전 교차 업데이트

## AGSRS-183 [SRS][SID0707] Real-time Update Progress & Event Notification (MQTT) (구형 — REQ ID 없음, 완료)
- 연결 TC: G2T-731
- REQ 커버리지: 1 ADU 다운로드 진행률 △ #2 / 2 SWUpdate 진행률 △ #3 / 3 Device Update Progress △ #4 / 4 Update Step Completion △ #5 / 5 Batch Update Progress △ #6 / 6 실시간성·정확성 △ #7 (모두 SRS 문구만 옮겨 적었고 실행 Action·Expected가 없음)

### G2T-731 [AC GEN2][Software Update Lifecycle, Recovery & Audit Management][Update Client Interface & Event Mapping] 진행률 표시 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] 모든 스텝이 SRS 원문을 옮긴 것이고, Expected가 비어 있으며 요구사항이 Data 열에 들어 있다. 기존 스텝은 그대로 두고 실행 스텝과 Expected를 추가한다:
    - 스텝 #1 뒤에 Action "장비 터미널 > `mosquitto_sub -h localhost -p 1883 -t 'edge/update_monitor/all/noti/#' -t 'edge/update/device/+/+/progress' -v` 실행 > Web HMI에서 FW 업데이트 시작 (예: MCU+PCS)" / Expected "업데이트가 진행되는 동안 해당 토픽 메시지가 수신 되어야 함" (host/port는 G2T-732 명령을 참고)
    - 스텝 #3 Expected: "swupdate_progress의 cur_percent가 0~100 범위이고 줄어들지 않아야 함(재시도 예외). status는 SRS 코드(0~6) 중 하나이고, batch_info의 batch_completed가 batch_total까지 늘어나야 함" (값 추출 예: `grep -oE '"cur_percent": ?[0-9]+'`)
    - 스텝 #4 Expected: "장치별 progress 토픽의 progress가 0~100 범위이고 status가 in_progress → completed로 바뀌어야 함"
    - 스텝 #5 Expected: "단계가 끝날 때마다 step_type(download / install / apply / verification) 알림이 수신 되어야 함" (Web HMI 로컬 업데이트에서 download 단계가 발행되는지 [확인 필요])
    - 스텝 #6 Expected: "batch_results에 장치별 result(pending → success)·priority가 있고 needs_reboot / needs_container_restart가 포함 되어야 함"
    - 스텝 #7 Expected: "Device Progress 메시지는 10% 단위 또는 단계가 바뀔 때 수신 되어야 함"
  - [확인 필요] 스텝 #2 ADU 다운로드 진행률은 ADU(원격) 업데이트 경로에서 나오는 토픽이다. 이 TC는 Web HMI Update 폴더에 있으므로 Web HMI 업데이트에서는 발행되지 않을 수 있다. 이 TC에서 확인할지 정해야 한다.
  - [불일치·확인 필요] 토픽 prefix: AGSRS-183 `edge/update_monitor/all/noti/...`, G2T-732 `emsp/all/update_monitor/noti/...`. 실제 토픽을 확인해야 한다.
- TC에만 있는 내용 (유지 권장): 없음 (SRS 원문과 같음)

## AGSRS-184 [SRS][SID0707] Remote Update Control API (Validate, Start, Status) (구형 — REQ ID 없음, Test Case Example 포함, 완료)
- 연결 TC: G2T-732
- REQ 커버리지: validate API(모델 ID·버전 호환성/다운그레이드 방지·서명/SHA-256) ❌ / start API·안전 모드 전환 ❌ / status API(진행률·단계·ETA JSON) △ #2 (ETA 없음, payload 형식 불일치) / (TC 예시) 시작 시 "Update Mode" 로그 ❌ / 종료 후 자동 재부팅 ❌

### G2T-732 [AC GEN2][Software Update Lifecycle, Recovery & Audit Management][Update Client Interface & Event Mapping] SWU 업로드·사전검증 — 판정: 확인 필요
- 보완점 (기존 스텝 유지 전제):
  - [불일치·확인 필요] 스텝 #1 토픽: TC `emsp/all/update_monitor/noti/swupdate_progress`, AGSRS-183 `edge/update_monitor/all/noti/swupdate_progress`. 근거 자료가 없으므로 장비에서 실제 토픽을 확인해야 한다.
  - [불일치·확인 필요] 스텝 #2 Expected `{"status": "in_progress", "progress": 45, "current_step": "writing_flash"}`는 AGSRS-184 예시를 그대로 옮긴 것이다. AGSRS-184 Owner 표에 따르면 status는 Update Monitor의 MQTT 토픽이 제공하고, 그 payload(AGSRS-183)는 status 숫자 코드, cur_percent, cur_step 등 다른 필드를 쓴다. 실제 payload에 맞춰 Expected를 고쳐야 한다.
  - [누락] 제목의 "사전검증": 스텝 #1 앞에 Action "Web HMI > 유효한 SWU 업로드 > 업데이트 시작" / Expected "validate(모델 ID 일치, 버전 호환성, 서명·SHA-256)를 통과한 뒤 업데이트가 시작 되어야 함" 추가 (검증 결과 확인 수단 [확인 필요]). SRS에 명시된 예외: 다른 모델 ID, 다운그레이드, 서명/hash 불일치 SWU는 reject. 필요하면 추가한다.
  - [확인 수단] SRS 예시 "업데이트 시작 시 Update Mode 로그"와 안전 모드 전환 완료 확인 스텝 추가 (로그 위치·문구 [확인 필요])
  - [누락] SRS "예상 소요 시간(ETA)": 스텝 #2 Expected에 ETA 필드 포함 여부를 확인하는 내용 추가 (AGSRS-183 payload에는 ADU의 estimated_time_remaining만 있으므로 [확인 필요])
  - [누락] SRS 예시 "종료 후 장치 자동 재부팅": 스텝 #2 뒤에 Action "업데이트 완료까지 대기" / Expected "업데이트가 끝나면 장치가 자동으로 재부팅 되어야 함 (MPU 포함 시)" 추가
- TC에만 있는 내용 (유지 권장): mosquitto_sub 구독 명령 (host/port 포함)
- 참고: 스텝 #1의 Expected가 비어 있다.
