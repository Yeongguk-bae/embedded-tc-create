# 04-webhmi-system-management 점검 결과
- TC 38건 / SRS 1개 / 양호 23 · 보완 권장 14 · 확인 필요 1
- 그룹 요약:
  - **SRS 커버 근거**: AGSRS-525는 2026-10-27 "SRS 최신화" 후 완료 상태이고, 작성자 코멘트(2026-10-16)에 TC-T01~T13 / S01~S14 / C01~C03 / D01~D06 제안표가 있다. G2T-2540~2578(26건)은 이 표를 거의 그대로 옮긴 것이라 SRS와 잘 맞는다. 38건 중 **37건은 SRS 요구(TST/SVC/CMD/DBR)로 근거가 된다**.
  - **SRS 범위를 넘는 TC**: G2T-2410(PCS Reboot 후 Operation Mode 유지)은 AGSRS-525에 대응 요구가 없다. 근거는 EWP-2760(ED가 heartbeat LOST→ALIVE 복귀 시 Operation CMD 재전송)이다. G2T-2425(SPI 주소·100ms re-read·×100 스케일)와 G2T-2429 #2(재부팅 시 SSH 비활성)도 구현 티켓(EWP-2410, EWP-2758)에만 있는 내용이라 SRS보다 자세하다.
  - **SRS 요구 중 미커버**: **CMD-02 Factory Reset**은 연결 TC가 없다(코멘트 TC-C02만 있고 Xray TC가 없음). 이 밖에 SVC-01(a)의 PCS 수 0(skip), SVC-04(a)의 netmask 0–32 범위, SVC-05의 NTP ON, TST-02의 target memory는 부분적으로만 확인된다.
  - **구현 티켓 기반 구형 TC(2410/2424/2425/2427/2428/2429/2597)**: Expected가 없거나 "정상적으로 open된다", "과거버전이 불러와진다"처럼 모호한 경우가 반복된다. SRS 수용 기준이나 SRS 코멘트 TC표의 PASS 문구를 넣어 구체화하기를 권장한다.
  - 같은 기능을 다루는 TC가 겹친다(2424↔2577, 2427↔2578, 2429↔2569). 삭제하지 않고 그대로 두되, 구형 TC에는 세부 확인을 보강하는 것을 권장한다.

## AGSRS-525 [SRS][SID0111] System management (신규 형식 변형: 요구 ID `TST/SVC/CMD/DBR-nn`, 검증 방법 표·예시 명령어 없음 / 완료)
- 연결 TC: G2T-2410, G2T-2424, G2T-2425, G2T-2427, G2T-2428, G2T-2429, G2T-2540, G2T-2541, G2T-2542, G2T-2543, G2T-2548, G2T-2549, G2T-2551, G2T-2552, G2T-2556, G2T-2557, G2T-2558, G2T-2559, G2T-2560, G2T-2561, G2T-2562, G2T-2563, G2T-2564, G2T-2565, G2T-2566, G2T-2567, G2T-2568, G2T-2569, G2T-2570, G2T-2571, G2T-2572, G2T-2573, G2T-2574, G2T-2575, G2T-2576, G2T-2577, G2T-2578, G2T-2597
- REQ 커버리지:
  - TST-01 SPI/CAN Read·Write, Hex 오류 ✅ G2T-2540 #1, G2T-2541 #1, G2T-2542 #1, G2T-2543 #1
  - TST-02 MCU Memory (target memory·32bit 주소·길이 1–64) ⚠️ G2T-2548 #1 (target memory 선택 미언급)
  - TST-03 Cbox Relay/Calibration, 성공·실패 메시지 ⚠️ G2T-2425 #2·#3 (Expected 없음)
  - TST-04 MI Scan/Multi/Monitoring/Real Time Data/Command ⚠️ G2T-2549 #1~#4 (Real Time Data 항목·Reconnection Time Short Disable 미확인)
  - TST-05 Error Code Status (MCU·ESS·BPU bit grid + history) ⚠️ G2T-2551 #1 (BPU만)
  - TST-06 (a) ✅ G2T-2552 #1 / (b)~(d) ⚠️ G2T-2552 #2 (PCS 영역만, 영역별 선택 미확인)
  - SVC-01 (a) ⚠️ G2T-2556 #1, G2T-2557 #1 (PCS 수 0 = skip 미확인) / (b) ✅ G2T-2556 #1, G2T-2425 #1 / (c) ✅ G2T-2558 #1 / Note(Reboot Required) ⚠️ G2T-2428 #1 (Later/Reboot Now 이후 동작 미확인)
  - SVC-02 Log Level ✅ G2T-2559 #1
  - SVC-03 Release Protection ✅ G2T-2560 #1
  - SVC-04 (a) ⚠️ G2T-2561 #1 (netmask 범위 0–32 미확인), G2T-2562 #1 / (b) ✅ G2T-2563 #1 / (c) ✅ G2T-2564 #1
  - SVC-05 Time ⚠️ G2T-2565 #1 (NTP ON 전환 미확인)
  - SVC-06 Force Update ✅ G2T-2566 #1 (Firmware Update는 SRS상 별도 SRS 소관)
  - SVC-07 Log Export ✅ G2T-2567 #1
  - SVC-08 Simulation ✅ G2T-2568 #1
  - SVC-09 SSH Access ✅ G2T-2569 #1, G2T-2429 #1
  - CMD-01 Reboot (MPU/MCU/EMS/All PCS/BPU) ✅ G2T-2570, G2T-2571, G2T-2572, G2T-2573, G2T-2574 (각 #1)
  - CMD-02 Factory Reset ❌ (연결 TC 없음. SRS 코멘트 TC-C02 "Factory Reset → Yes, Reset → 결과 팝업 닫기 → 로그인 시도 → 장치 재부팅 → 로그인"을 기반으로 신규 TC 작성 검토 필요)
  - CMD-03 Installer Reset ⚠️ G2T-2597 #1·#2 (실패 대상 표시 미확인)
  - DBR-01 All Records ✅ G2T-2575 #1
  - DBR-02 Configuration/Register Map Edit ✅ G2T-2576 #1~#3
  - DBR-03 Export ✅ G2T-2577 #1, G2T-2424 #1(Schema만)
  - DBR-04 Configuration History ✅ G2T-2578 #1, G2T-2427 #1(조회만)

### G2T-2410 [AC GEN2][WebHMI][System Management] PCS Reboot 이후 Opertaion Mode 유지 기능 추가 — 판정: 확인 필요
- 보완점 (기존 스텝 유지 전제):
  - [불일치·확인 필요] SRS 범위: AGSRS-525에는 "재부팅 후 이전 Operation Mode 복귀"나 "heartbeat 복귀 시 명령 재전송" 요구가 없다. CMD-01은 Reboot 명령에 대한 사용자 확인과 결과 표시만 요구한다. 근거 티켓은 EWP-2760([ED] PCS 재부팅 후 heartbeat 복귀 시 현재 Operation CMD 재전송, 완료)이다. → SRS 보강 필요 가능: CMD-01에 "PCS 재부팅 후 이전 Operation Mode 복귀"를 추가하거나, ED/heartbeat 관련 SRS에도 연결하는 방안을 검토한다(대상 SRS는 [확인 필요]).
  - [불일치·확인 필요] 스텝 #3 grep 문구: TC는 `'MPU command and control data sent'`, EWP-2760의 로그 표와 grep 예시는 `'PMU command and control data sent'`이다. 실제 로그가 `PMU`라면 TC의 grep에는 아무것도 걸리지 않는다. 실제 로그 문구를 확인하고, 양쪽을 모두 잡도록 `grep -E 'heartbeat|command and control data sent'`로 바꾸는 방안을 검토한다.
  - [구체화] 스텝 #4 Expected에 로그 수용 기준 추가 (EWP-2760 §3·§5): "PCS Reboot 후 약 10초 대기, `CAN device heartbeat recovered (PCS1) - resending current energy mode/policy command` 로그와 `… command and control data sent` 로그가 각 1회 출력된다"
  - [구체화] 스텝 #6 Expected 없음 → "Auto / Manual(충전) / Manual(방전) 각 모드에서 PCS Reboot 후 Reboot 전 Operation Mode로 복귀한다 (NOP 유지 아님)" 추가 (EWP-2760 TC No.2). Manual 모드의 `Battery Target Power`는 ±3000 W 이내로 설정한다.
  - [확인 수단] 스텝 #2·#4 "MCU 수신값(`MPU_Operation_CMD`) 확인"의 확인 방법이 적혀 있지 않다. EWP-2760에도 "SDC-409에서 확인한 방법과 동일"이라고만 되어 있다 → 확인 명령어·화면 [확인 필요]
  - [누락] 마지막 스텝 뒤에 정리 스텝 "`system_setting.log_level_ed`를 스텝 #1에서 기록한 원래 값으로 복원한다 (`mosquitto_pub -h localhost -t emsp/db_manager/cli/req/update_records -m '{"db":"edge_storage.db","table":"system_setting","records":[{"key":"log_level_ed","type":1,"value":"<원래값>"}]}'`)" 추가를 권장한다 (EWP-2760 §6).
- TC에만 있는 내용 (유지 권장): 스텝 #1 전제조건(TPO ESS 구성, log_level_ed, swupdate 미진행), #5 BPU/BMS Reboot 시 재전송·동작 유지, #6 모드별 회귀. 모두 EWP-2760 테스트 방법과 일치한다.

### G2T-2424 [AC GEN2][WebHMI][System Management] WebHMI DB records page에 Configuration / Register Map export 기능 확인 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] 스텝 #1 Expected "schema.json 파일이 저장되고, 정상적으로 open된다" → "Configuration / Register Map 각 탭에서 해당 스키마 JSON 파일이 다운로드되고 JSON으로 열린다"로 구체화. 실제 다운로드 파일명은 [확인 필요]. EWP-2718에는 Schema 파일명이 없고 `GET /api/product/schemas/{schemaName}` API로 받는다고만 되어 있다.
  - [누락] DBR-03은 "저장된 JSON 문서"의 Export도 요구하지만 이 TC는 Export Schema만 다룬다. 그룹 기준으로는 G2T-2577이 커버하므로 필수는 아니다. 보강한다면 스텝 #1 뒤에 "같은 탭에서 Export 클릭" / Expected "`configuration_v{version}.json`, `register_map_v{version}.json` 파일이 다운로드되고, 편집 중인(미저장) 내용은 포함되지 않는다"를 추가 (EWP-2718)
- TC에만 있는 내용 (유지 권장): "우측 상단 Export schema" 버튼 위치 안내.

### G2T-2425 [AC GEN2][WebHMI][System Management] CBOX S/N Write, Relay동작, Calibration UI 확인 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] 스텝 #1 Expected 없음 → "18자 Cbox S/N 입력 → Apply 시 성공 메시지가 뜨고, re-read 값(화면 표시값)이 입력값과 같다" 추가 (SVC-01(b)). 잘못된 값 검증은 G2T-2556이 다룬다.
  - [구체화] 스텝 #2 Expected 없음 → "Normal + OPEN → Apply, 다음에 CLOSE → Apply 시 성공 토스트가 뜨고 릴레이가 실제로 동작하며, Read 값이 설정값과 같다" 추가 (TST-03, SRS 코멘트 TC-T06)
  - [구체화] 스텝 #3 Expected 없음 → "LINE 선택 + 기준값 입력 → Apply 시 `Cbox calibration completed.`와 결과 값이 표시되고 모니터링 값이 갱신된다. 실패 시 실패 메시지가 표시된다" 추가 (TST-03 "success or failure message", TC-T06)
  - [누락] TST-03 Calibration target은 LINE/LOAD/TEMP 세 가지다. 스텝 #3에 "LOAD, TEMP도 각각 Apply"를 추가할지 검토한다 (happy case 범위).
- TC에만 있는 내용 (유지 권장): SPI `0x8402`/`0x8403`/`0x8404`/`0x8400`, Apply 후 100ms 딜레이 → re-read, 정의되지 않은 read 원시값 표시, `NONE:0` target, ×100 스케일 입력 안내 (출처 EWP-2410). SRS 반영 제안: TST-03에 NONE target과 ×100 스케일 입력 규칙 추가.
- 참고: 스텝 Action이 개발 명세(EWP-2410) 문장을 그대로 옮긴 형태라 수행 절차(무엇을 입력하고 누를지)가 드러나지 않는다.

### G2T-2427 [AC GEN2][WebHMI][System Management] Configuration 정보 History 추가 확인 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] 스텝 #1 Expected "과거버전이 불러와진다" → "선택한 과거 버전 번호와 내용이 표시되고, 현재 버전과의 차이(diff)가 표시된다" (DBR-04 browsing/comparing)
  - [누락] DBR-04 restore("현재+1 버전으로 저장")는 이 TC에 없다. G2T-2578이 커버하므로 그룹 기준으로는 충족된다. 이 TC 단독으로 보강한다면 G2T-2578 스텝과 같은 문구를 쓴다.
- TC에만 있는 내용 (유지 권장): 없음.

### G2T-2428 [AC GEN2][WebHMI][System Management] Product Serial Number 변경 시 Reboot 요청 팝업 확인 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] 스텝 #1 Action "임의 시리얼 번호 변경" → SVC-01(a)를 만족하는 "18자(영문·숫자·`-`·`_`) 시리얼 번호 + 연결 PCS 수 선택 후 Apply"로 구체화 (유효하지 않은 값이면 팝업까지 가지 않음)
  - [누락] SVC-01 Note: 스텝 #1 뒤에 "Later 선택" / Expected "팝업이 닫히고 재부팅되지 않는다" 추가
  - [누락] SVC-01 Note: "Reboot Now 선택" / Expected "MPU가 재부팅되고, 재접속 후 Product Serial Number가 변경한 값으로 표시된다" 추가 (SRS: 새 SN은 MPU 재시작 후 적용)
- TC에만 있는 내용 (유지 권장): 없음.

### G2T-2429 [AC GEN2][WebHMI][System Management] SSH Enable/Disable 기능 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] 스텝 #1 Expected → "토글 변경 → Apply → 확인 창에서 확인 시 `SSH access enabled` / `SSH access disabled` 토스트가 뜨고 상태 배지가 바뀐다. Enable이면 `ssh` 접속되고 Disable이면 접속 거부된다" (SVC-09 "after user confirmation, show current state", EWP-2758)
  - [불일치·확인 필요] 스텝 #2 "Reboot시 SSH 비활성화"는 SRS에 없는 내용이다. EWP-2758에 따르면 **Release 이미지만** 재부팅 후 disabled이고, Release가 아닌(Debug/Test) 빌드는 재부팅 후 enabled로 돌아간다(설정값 미저장). → 스텝 #2에 "Release 이미지 기준"이라는 전제를 명시하고, 시험 이미지 종류를 기록하기를 권장한다. SRS 보강 필요 가능: SVC-09에 "설정은 재부팅 후 유지되지 않고 이미지 기본값으로 돌아간다" 추가.
- TC에만 있는 내용 (유지 권장): 스텝 #2 재부팅 후 SSH 상태 확인.
- 참고: G2T-2569와 확인 범위가 겹친다.

### G2T-2540 [AC GEN2][WebHMI][System Management] SPI Read 동작 및 Metric 값 조회 확인 — 판정: 양호
- 근거: TST-01 SPI read와 Hex 오류("Must be hexadecimal…", Read 비활성)를 구체적인 PASS/FAIL로 확인한다 (SRS 코멘트 TC-T01과 동일).

### G2T-2541 [AC GEN2][WebHMI][System Management] SPI Write 동작 및 쓰기 값 반영 확인 — 판정: 양호
- 근거: TST-01 SPI write 성공 문구, 재Read 반영, Hex 오류를 확인한다 (TC-T02와 동일).

### G2T-2542 [AC GEN2][WebHMI][System Management] CAN Read Metric 조회 — 판정: 양호
- 근거: TST-01 CAN read(metric path)와 잘못된 path 오류 문구를 확인한다 (TC-T03과 동일).

### G2T-2543 [AC GEN2][WebHMI][System Management] CAN Write 명령 수행 및 쓰기 결과 확인 — 판정: 양호
- 근거: TST-01 CAN write 성공 문구·반영과 Hex 오류를 확인한다 (TC-T04와 동일).

### G2T-2548 [AC GEN2][WebHMI][System Management] MCU Memory에 정상 주소 쓰기 확인 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [누락] TST-02 "target memory" 선택: 스텝 #1 Action 앞부분에 "Target Memory를 선택하고"를 추가한다. 선택 가능한 target 목록은 SRS에 없으므로 [확인 필요].
- TC에만 있는 내용 (유지 권장): 없음.
- 참고: 제목은 "쓰기"인데 SRS TST-02와 스텝은 메모리 **읽기**다 (용어 불일치).

### G2T-2549 [AC GEN2][WebHMI][System Management] MI Scan & Multi & Monitoring — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] 스텝 #1 Expected "Real Time Data에 스캔 결과가 표시됨" → "Real Time Data에 address, serial, short address, valid 항목으로 스캔 결과 목록이 표시됨" (TST-04)
  - [구체화] 스텝 #2: SRS는 serial을 "정확히 12자 영숫자"로 정한다. 오류 입력에 13자리 serial을 추가할지 검토한다 (SRS에 명시된 범위 밖 입력).
  - [누락] 스텝 #4: TST-04는 Reconnection Time Short를 enable/disable 모두 요구한다. "Disable → Apply" / Expected "성공 메시지가 뜸"을 추가한다.
- TC에만 있는 내용 (유지 권장): 실패 시 errorCode 포함 메시지 확인.

### G2T-2551 [AC GEN2][WebHMI][System Management] Error code bit 확인 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [누락] TST-05는 MCU, ESS, BPU의 fault bit를 bit grid로 보여 줄 것을 요구한다. 스텝 #1 앞에 "Error Code Status 화면 확인" / Expected "MCU, ESS, BPU fault bit grid와 Error history가 표시된다" 추가 (fault 발생 없이 표시만 확인)
- TC에만 있는 내용 (유지 권장): 실제 fault 발생(BPU 통신선 분리) → bit ON → 해제 시 bit OFF 확인.

### G2T-2552 [AC GEN2][WebHMI][System Management] TEST Mode OFF test — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] 스텝 #2: TST-06(b)는 영역(PCS / MI / BPU / JF2 / MCU)별 선택을 요구한다. Expected에 "PCS / MI / BPU / JF2 / MCU 영역 탭이 표시된다"를 추가한다. 다른 영역에서도 Apply할지는 happy case 범위 안에서 선택한다.
- TC에만 있는 내용 (유지 권장): Error Code Status와 Monitoring 이력 반영 확인, 해제 후 정상 복귀 확인.

### G2T-2556 [AC GEN2][WebHMI][System Management] Product SN 및 Cbox SN 입력값 유효성 검증 — 판정: 양호
- 근거: SVC-01(a)(b)의 18자·허용 문자 규칙 위반(17/19자, `@`, 빈 값)이 저장되지 않는지 확인한다 (TC-S01과 동일).

### G2T-2557 [AC GEN2][WebHMI][System Management] 정상 SN 및 PCS 수 설정 저장·조회 검증 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [누락] SVC-01(a) "PCS 수 0 = skip verification": 스텝 #1 뒤에 "PCS 수 0을 선택해 18자 정상 SN 저장" / Expected "PCS 수 검증 없이 `Updated successfully`가 뜨고 저장된다" 추가
  - [구체화] 스텝 #1의 정상 SN에 `-`, `_`를 포함한 18자 값을 사용해 허용 문자가 정상 저장되는지도 함께 확인한다 (SVC-01(a))
- TC에만 있는 내용 (유지 권장): 실제와 다른 PCS 수로 저장 시 서버 오류 확인.

### G2T-2558 [AC GEN2][WebHMI][System Management] PCS 탭과 Battery Pack 탭 확인 — 판정: 양호
- 근거: SVC-01(c) 읽기 전용 표시를 확인한다 (TC-S03과 동일).

### G2T-2559 [AC GEN2][WebHMI][System Management] 모듈별 로그 레벨 설정 변경 및 저장 검증 — 판정: 양호
- 근거: SVC-02의 일괄·모듈별 설정, 확인 후 적용, 재조회 유지를 확인한다 (TC-S04와 동일).

### G2T-2560 [AC GEN2][WebHMI][System Management] Fault Release 취소 및 해제 동작 검증 — 판정: 양호
- 근거: SVC-03의 확인 후 실행(Cancel 미실행)과 결과 "<항목>: Success"를 확인한다 (TC-S05와 동일). 대상 5개(MI IRD, MSA High Temp, MCU, PCS, BPU)는 "각 Fault Release 버튼"에 포함된다.

### G2T-2561 [AC GEN2][WebHMI][System Management] Static IP 입력값 유효성 검증 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [누락] SVC-04(a)는 netmask를 0–32로 정한다. 스텝 #1 입력값에 "netmask `33`"을 추가한다 / Expected "netmask 오류가 뜨고 적용되지 않음" (현재는 문자 입력만 확인)
- TC에만 있는 내용 (유지 권장): 없음.

### G2T-2562 [AC GEN2][WebHMI][System Management] Static IP 및 DHCP 네트워크 설정 전환 검증 — 판정: 양호
- 근거: SVC-04(a)의 Static/DHCP 전환, Internet 상태, network restart를 확인한다 (TC-S07과 동일).

### G2T-2563 [AC GEN2][WebHMI][System Management] Wi-Fi 비밀번호 유무에 따른 연결 및 해제 검증 — 판정: 양호
- 근거: SVC-04(b)의 scan, 보안 AP 비밀번호 필수, 연결 시 SSID/IP 표시, disconnect를 확인한다 (TC-S08과 동일).

### G2T-2564 [AC GEN2][WebHMI][System Management] Network - Cellular 탭 확인 — 판정: 양호
- 근거: SVC-04(c)의 모뎀/SIM serial, 신호 세기, activate/deactivate 결과를 확인한다 (TC-S09와 동일).

### G2T-2565 [AC GEN2][WebHMI][System Management] Servicve -NTP 비활성화 상태에서 Date Time 및 Time Zone 설정 저장 검증 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [누락] SVC-05 "NTP on/off 설정": 스텝 #1 3) 뒤에 "NTP ON으로 바꿔 저장 → 다시 조회" / Expected "성공 메시지가 뜨고 NTP ON이 유지된다" 추가. NTP ON일 때 Date Time 입력이 막히는지는 SRS에 명시되어 있지 않아 [확인 필요].
- TC에만 있는 내용 (유지 권장): Time Zone만 바꿀 때 로그인이 유지되는지 확인.

### G2T-2566 [AC GEN2][WebHMI][System Management] Force Update 토글 버튼 확인 — 판정: 양호
- 근거: SVC-06의 확인 후 on/off와 성공 문구·유지를 확인한다 (TC-S11과 동일).

### G2T-2567 [AC GEN2][WebHMI][System Management] Export System Log 동작 확인 — 판정: 양호
- 근거: SVC-07의 확인 후 로그 파일 다운로드를 확인한다 (TC-S12와 동일).

### G2T-2568 [AC GEN2][WebHMI][System Management] Simulation Mode 범위값 초과 테스트 — 판정: 양호
- 근거: SVC-08의 "Simulation Mode ON일 때만 적용"과 범위 검증을 구체적인 문구로 확인한다 (TC-S13과 동일).

### G2T-2569 [AC GEN2][WebHMI][System Management] SSH Access 동작 확인 — 판정: 양호
- 근거: SVC-09의 확인 후 on/off, 실제 `ssh` 접속 여부, 화면 상태 일치를 확인한다 (TC-S14와 동일).

### G2T-2570 [AC GEN2][WebHMI][System Management] Command - MPU Rebooting CMD — 판정: 양호
- 근거: CMD-01(MPU)의 확인 절차(Cancel/Yes)와 결과 표시, 해당 장치만 재부팅되는지를 확인한다 (TC-C01).

### G2T-2571 [AC GEN2][WebHMI][System Management] Command - MCU Rebooting CMD — 판정: 양호
- 근거: CMD-01(MCU)의 확인 절차와 결과 표시를 확인한다 (TC-C01).

### G2T-2572 [AC GEN2][WebHMI][System Management] Command - EMS (MPU + MCU) Rebooting CMD — 판정: 양호
- 근거: CMD-01(EMS)의 확인 절차와 결과 표시를 확인한다 (TC-C01).

### G2T-2573 [AC GEN2][WebHMI][System Management] Command - All PCS Rebooting CMD — 판정: 양호
- 근거: CMD-01(All PCS)의 확인 절차와 결과 표시를 확인한다 (TC-C01).

### G2T-2574 [AC GEN2][WebHMI][System Management] Command - BPU Rebooting CMD — 판정: 양호
- 근거: CMD-01(BPU)의 확인 절차와 결과 표시를 확인한다 (TC-C01).

### G2T-2575 [AC GEN2][WebHMI][System Management] DB Records - All Records 메뉴 값 변경 확인 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] 스텝 #1 "3개 테이블"을 DBR-01에 명시된 이름으로 구체화: Expected "`device_info`, `system_setting`, `persistent_state` 테이블별 레코드와 건수가 표시되고…"
- TC에만 있는 내용 (유지 권장): Configuration 메뉴에서 값을 바꾼 뒤 Refresh로 반영되는지 확인.

### G2T-2576 [AC GEN2][WebHMI][System Management] Configuration JSON 편집 및 변경사항 적용 검증 — 판정: 양호
- 근거: DBR-02의 Invalid JSON 차단, Unsaved/Discard, 확인 후 버전 N→N+1을 두 탭에서 확인한다 (TC-D02~D04와 동일).

### G2T-2577 [AC GEN2][WebHMI][System Management] DB Records Export & Export Schema 실행 — 판정: 양호
- 근거: DBR-03의 두 탭 Export/Export Schema와 "저장된 내용과 같음"을 확인한다 (TC-D05와 동일). 원하면 Expected에 파일명 `configuration_v{version}.json` / `register_map_v{version}.json`(EWP-2718)을 보조로 넣을 수 있다.

### G2T-2578 [AC GEN2][WebHMI][System Management] Configuration History 동작 확인 — 판정: 양호
- 근거: DBR-04의 이전 버전 조회, diff, 되돌리기 결과(N+1 버전)를 확인한다 (TC-D06과 동일).

### G2T-2597 [AC GEN2][WebHMI][System Management] Installer Reset 동작 확인 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [누락] CMD-03 "On failure, it shall show the failed targets": 스텝 #2 Expected에 "`Installer Reset Failed`와 함께 실패한 대상(통신 차단한 장치)이 표시된다" 추가
  - [구체화] 스텝 #1·#2 Action에 사용자 확인 절차를 명시한다: "Installer Reset → 확인 창에서 Yes, Reset" (CMD-03 "After user confirmation", TC-C03)
  - [구체화] 스텝 #1 Expected에 "설치 설정이 초기화됨"을 추가한다 (TC-C03). 초기화 대상 항목은 SRS에 없어 [확인 필요].
  - [불일치·확인 필요] 스텝 #2 "장비 통신 차단 (LAN 케이블 분리)": Web HMI 접속 경로의 LAN을 분리하면 HMI 자체가 끊길 수 있다. SRS 코멘트 TC-C03은 "일부 장치 통신을 차단"이라고 적고 있다. 어느 장치의 어떤 통신선(예: PCS/BPU 통신선)을 분리하는지 명시가 필요하다.
- TC에만 있는 내용 (유지 권장): 없음.
- 참고: 스텝 #1 Expected 문구 "Inataller Reset Completed"는 오타로 보인다. 화면 문구와 대조할 때는 "Installer Reset Completed"(TC-C03)를 기준으로 한다.
