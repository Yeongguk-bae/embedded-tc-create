# 10-system-interface-etc 점검 결과
- TC 26건 / SRS 25개 / 양호 4 · 보완 권장 17 · 확인 필요 5
- 그룹 요약:
  - 연결 SRS 25개 모두 REQ ID(`REQ-SIDxxxx-nn`)가 없는 구형이다. 다수는 `내용`이 1~3줄뿐이라 TC가 SRS보다 상세하다. TC에 있는 경험 기반 명령어·로그 예시는 유지하는 것을 전제로 했다.
  - SRS에 여러 요구가 있어도 TC가 대표 항목 1개만 확인하는 경우가 반복된다. 예: Ethernet은 Static만 보고 DHCP·Link monitoring은 없다. CAN은 250k·FD만 보고 500k·networkd는 없다. EEPROM은 MAC 읽기만 하고 sysfs는 보지 않는다. Dual Bank는 bootcnt만 보고 업데이트 시 전환은 없다.
  - Expected가 비었거나 모호한 TC가 많다: G2T-154, G2T-1957, G2T-31, G2T-2663, G2T-347, G2T-2408 #1, G2T-2412 #3.
  - SRS에 시험 절차와 Pass 기준이 있는 경우(AGSRS-367, 41, 42, 381)에도 TC가 일부 판정 기준을 빠뜨렸다. 예: 종료 코드, `PORTING STATUS`, `write_rc`, 필수 필드, 재장착 재시험, 경로·그룹명.
  - SRS가 낡았거나 TC와 대상이 다른 경우는 확인 필요로 분류했다.
    - AGSRS-373: SRS는 ModemManager·D-Bus, TC는 quectel-cm·sys_manager를 다룬다.
    - AGSRS-319: SRS는 24h rotation, TC는 old machine-id 폴더 삭제를 다룬다.
    - AGSRS-530: SRS는 원격 업데이트, TC는 Web HMI 업데이트를 다룬다.
    - AGSRS-59: SRS 본문이 이미지뿐이다.
    - AGSRS-367: SRS와 TC의 모뎀 모델이 다르다.

## AGSRS-111 [SRS][SID0503] BMS에 대한 설정/제어 값을 전달 (구형·요구사항 문장 있음, 완료)
- 연결 TC: G2T-1960
- REQ 커버리지 (요구사항 문장 기준):
  - 설정값 DB(system_setting) 저장 후 install 그룹 단위 SPI 전달: ✅ G2T-1960 #1~#3 (Battery_Backup_SOC, `Sending install data: INSTALL_DATA_GROUP1`). DB 저장 확인은 없다.
  - 재부팅 없이 변경 그룹만 재전송하고 `INSTALL_DATA_STATUS = 1` 보고까지 재전송: △ G2T-1960 #2 (`Group1_Status` → 1), #3 (`Resending install group 1`). 변경 그룹만 보냈는지, 응답 로그가 있는지는 보지 않는다.
  - Battery_Target_Power 등 `PMU_Control_Data_01` write 요청 → SPI 전달, 성공/실패 응답: ✅ G2T-1960 #5, #6
  - SPI 연결이 끊겼을 때 쓰기 요청 에러 응답, 재연결 후 install 데이터 재동기화: ❌

### G2T-1960 [AC GEN2][External Interface][BMS Configuration/Monitoring] BMS에 대한 설정/제어 값을 전달 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [확인 수단] 요구 문장 1: 스텝 #1 뒤에 DB 저장 확인 스텝 추가를 제안한다.
    - Action 초안: "SSH > `docker exec -it ac_system_gen2 sqlite3 /edge/db/<DB> \"SELECT * FROM system_setting;\"` 입력 후 Battery_Backup_SOC 확인"
    - Expected 초안: "설정한 Battery Backup SOC 값이 system_setting에 저장 되어야 함"
    - DB 파일명과 컬럼 구조는 [확인 필요]이다.
  - [구체화] 요구 문장 2: 스텝 #3을 보완한다.
    - grep 패턴에 `INSTALL_DATA_STATUS response`를 추가한다. 이 패턴은 AGSRS-349 검증 명령어에 이미 들어 있다.
    - Expected에 "MCU 수신 성공(INSTALL_DATA_STATUS = 1) 응답 로그가 기록 되어야 함"을 추가한다.
    - Expected에 "변경이 없는 그룹(INSTALL_DATA_GROUP2 등)의 Sending 로그는 없어야 함"을 추가한다.
    - 재부팅 없이 반영되는지도 Expected에 명시한다.
  - [누락] 요구 문장 4 (SRS에 명시된 예외): 스텝 #6 뒤에 SPI 단절 시나리오를 추가한다.
    - Action 초안: "SPI 연결 해제 상태에서 Step 5 write 명령 재전송 → SPI 재연결 후 journal 확인"
    - Expected 초안: "단절 중에는 `send_write_metric` 응답이 에러여야 하며(`success:true` 아님), 재연결 후 `Sending install data` 로그로 install 데이터가 재동기화 되어야 함"
    - SPI 단절 방법과 에러 응답 형식은 [확인 필요]이다.
- TC에만 있는 내용 (유지 권장): MCU Debug SPI 주소 0x8200/0x8202 직접 Read, `device_connection`에서 QcellsSPI `protocol_rid`를 얻는 절차. SRS 반영을 제안한다.

## AGSRS-349 [SRS][SID0501] MCU Initialize Sequence (구형·테스트 방법 있음, 완료)
- 연결 TC: G2T-153
- REQ 커버리지: MPU–MCU 사이 Install Group Data 초기 Sequence ✅ G2T-153 #2. SRS 검증 명령어와 판정 로그(`MCU responded 'O', initialization complete`)가 TC와 같다.

### G2T-153 [AC GEN2][External Interface][MCU configuration/control/monitoring] MCU Initialize Sequence — 판정: 양호
- 근거: SRS 테스트 방법의 명령어와 판정 로그를 그대로 반영했고, Expected 판정 로그가 구체적이다.

## AGSRS-112 [SRS][SID0504] MI에 대한 설정/제어 값을 전달 (구형, 완료)
- 연결 TC: G2T-1961
- REQ 커버리지:
  - IRD Clear: ✅ G2T-1961 #3
  - MQTT로 받은 MI 제어 명령 → SPI 전송: ✅ G2T-1961 #3 (`OP Ctrl: 0x00D0`)
  - MI 설정 데이터 → SPI 전송: ❌

### G2T-1961 [AC GEN2][External Interface][Microinverter Configuration/Control/Monitoring] MI에 대한 설정/제어 값을 전달 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [누락] "MI 설정 데이터" 전달: 스텝 #3 뒤에 MI 설정값 변경 → `[DM]`/`[MCU]` 로그 확인 스텝 추가를 고려한다. SRS에 대상 설정 항목이 없어 항목과 경로는 [확인 필요]이다. 대상 항목이 없다면 SRS를 IRD Clear 중심으로 바꾸는 SRS 보강이 필요할 수 있다.
  - [구체화] 스텝 #3 Expected 로그 블록이 두 번 이어 붙어 있다(`…(…)[I][DM]  handle_mi_ird_fault_release` 부분). 1회분으로 정리하면 판정이 명확해진다.
- TC에만 있는 내용 (유지 권장): MCU Log Level Debug 설정, 전제 조건(MCU FW R02.01.47 이상, MI 스캔 중 아님, `register_map.json`의 `MI_IRD_Fault_Release`), 5초 이내 판정, 로그별 의미 설명. SRS 반영을 제안한다.

## AGSRS-381 [SRS][SID0502] Add ESS monitoring Data to register map json (구형·테스트 방법 있음, 완료)
- 연결 TC: G2T-154
- REQ 커버리지: ESS CAN MAP 문서 기준 Register Map 작성·수집 △ G2T-154 #2~#7. 흐름은 같지만 모든 스텝에 Expected가 없고 SRS의 구체 절차가 빠져 있다.

### G2T-154 [AC GEN2][External Interface][PCS Configuration/Control/Monitoring] Add ESS monitoring Data to register map json — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] 스텝 #2: SRS 기준 대상 문서와 범위를 명시한다.
    - 대상 문서: "01_CAN Protocol Document, 02_SPI Protocol Document (MPU-MCU), 05_JF2s CAN Protocol Document"
    - 확인 범위: "CAN Map은 카테고리 Monitoring 항목, SPI Map은 PMU Monitoring Data·Meter_IC_Info, JF2s는 전체"
  - [구체화] 스텝 #3: SRS 절차를 반영한다.
    - 원본 복사: `docker exec -it ac_system_gen2 bash && cd /edge/app/files/commonfile/ && cp register_map.json /tmp/edge/ && exit`
    - 추가 위치: CAN/JF2 항목은 `pcsx_can_reg_map_4pcs`, SPI 항목은 `tpo_opt_spi_reg_map`의 operation=read 그룹
    - 수정본 업로드 경로: `/edge/devapp/files/commonfile/`
  - [구체화] 스텝 #4: "`/edge/db`의 .db 파일 모두 삭제"로 명시한다.
  - [구체화] 스텝 #5: "`sync && reboot now`"로 명시한다.
  - [구체화] 스텝 #6 Expected 초안: "`/platform/docs/`의 `/telemetry`에서 추가·변경한 Metric이 조회 되어야 함". 접속 URL(호스트·포트)은 [확인 필요]이다. SRS에서는 9111 Monitoring/Telemetry 확인이 취소선 처리되었다.
  - [구체화] 스텝 #7 Expected 초안: "추가·변경 Metric의 이름·값이 각 프로토콜 문서 정의(스케일·단위 포함)와 일치 해야 함"
  - [불일치·확인 필요] 문서 범위가 다르다.
    - TC #7: "ESS CAN MAP 문서"만 기준으로 한다.
    - SRS 테스트 방법: CAN, SPI, JF2s 3개 문서를 기준으로 한다.
    - 근거: SRS `내용`에는 ESS CAN MAP만 있고 `테스트 방법`이 이후에 확장된 것으로 보인다. SRS 테스트 방법 기준으로 맞출지 확인이 필요하다.
- TC에만 있는 내용 (유지 권장): #1 "최신 TC - /platform/docs/의 /telemetry 기능에서 확인" 안내, #2 SPI/CAN Map 버전 변경 여부 확인.

## AGSRS-59 [SRS][SID0502] 외부 LED 기능 지원 (구형, 완료)
- 연결 TC: G2T-1957
- REQ 커버리지: SRS `내용`이 이미지 1장뿐이고 텍스트 요구사항이 없어 문장 단위로 비교할 수 없다. 관련 PRD도 비어 있다.

### G2T-1957 [AC GEN2][External Interface][PCS Configuration/Control/Monitoring] 외부 LED 기능 지원 — 판정: 확인 필요
- 보완점 (기존 스텝 유지 전제):
  - [구체화] 스텝 #2 Expected가 비어 있다. TC Data의 LED 사양 이미지를 기준으로 상태별 LED 색·점멸 패턴을 Expected에 적어야 판정할 수 있다.
    - 상태 조합: LAN 연결/해제, IoT Hub 연결/해제, Update 중
    - 이미지 내용은 텍스트로 확인하지 못했으므로 [확인 필요]이다.
  - [불일치·확인 필요] TC의 이미지와 SRS의 이미지가 같은 사양인지 확인이 필요하다. SRS 이미지는 2026-08-18에 등록되었다. SRS 보강이 필요할 수 있다(이미지 사양을 텍스트 표로 옮기기).
- TC에만 있는 내용 (유지 권장): 오른쪽 LED만 MPU→MCU 신호 대상이라는 범위 한정, "MI가 Scan된 보드에서만 동작" 전제. SRS 반영을 제안한다.

## AGSRS-110 [SRS][SID0502] PCS에 대한 설정/제어 값을 전달 (구형, 완료)
- 연결 TC: G2T-31
- REQ 커버리지:
  - PCS 설정/제어 변경 시 MQTT로 전송: △ G2T-31 #2, #3 (확인 수단 불명확)
  - 처리 대상 MinSOC 설정: ❌ (TC는 "Basic Setting 값"으로만 기술)

### G2T-31 [AC GEN2][External Interface][PCS Configuration/Control/Monitoring] PCS에 대한 설정/제어 값을 전달 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] 스텝 #1: 변경 대상을 SRS의 "MinSOC"로 명시한다. Web HMI상 위치(탭·항목명)는 [확인 필요]이다.
  - [확인 수단] 스텝 #2, #3 Expected가 "로그가 확인된다"뿐이다. 확인 명령과 기대 로그 문구를 추가한다.
    - Action 초안: `journalctl --since "-5min" | grep -E "<패턴>"`
    - 확인할 MQTT 토픽은 `mosquitto_sub`로 본다.
    - grep 패턴과 MQTT 토픽은 [확인 필요]이다.
  - [확인 수단] 스텝 #4: CAN 수신 확인 수단을 추가한다(예: `candump can0`로 해당 CAN ID 확인). MinSOC가 실리는 CAN ID와 바이트 위치는 [확인 필요]이다.
  - [구체화] 스텝 #5 Expected에 비교 기준(스케일·단위)을 추가한다. 예: "HMI에서 설정한 MinSOC 값(%)과 CAN 수신 값이 동일 해야 함"
- TC에만 있는 내용 (유지 권장): PCS 적용 후 CAN으로 다시 수신해 설정값과 대조하는 왕복 검증(#4, #5). SRS 반영을 제안한다.

## AGSRS-2 [SRS][SID0001] CAN Driver (구형, 완료)
- 연결 TC: G2T-390
- REQ 커버리지:
  - CAN 2.0B(11/29-bit)와 CAN FD 지원: △ G2T-390 #1 (`<FD>` 플래그만 확인)
  - SocketCAN 인터페이스: ✅ G2T-390 #1 (`can0`)
  - systemd-networkd 설정(BitRate/FDMode/DataBitRate/Loopback): ❌
  - Nominal 250 kbps: ✅ G2T-390 #1
  - Nominal 500 kbps: ❌

### G2T-390 [AC GEN2][Interface][Communication Interface] CAN Driver — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [누락] systemd-networkd 설정: 스텝 #1 뒤에 설정 확인 스텝을 추가한다.
    - Action 초안: "SSH > `networkctl status can0` / `cat /etc/systemd/network/<can0 설정 파일>`"
    - Expected 초안: "can0이 systemd-networkd로 관리(configured) 되며, [CAN] 섹션의 BitRate·FDMode·DataBitRate 값이 #1 출력과 일치 해야 함"
    - 설정 파일명은 [확인 필요]이다.
  - [누락] 500 kbps: SRS 요구는 있으나 실장비 PCS/배터리 버스(250k)에서 바꾸면 통신이 끊길 수 있어 시험 방법은 [확인 필요]이다. 예: 장비 미연결 보드에서 설정 변경 후 `ip -details link show can0`에 `bitrate 500000` 확인.
  - [누락] CAN 2.0B 11/29-bit: `candump can0`에서 표준(3자리)·확장(8자리) ID 프레임이 수신되는지 보조 확인을 고려한다. 실장비가 어떤 ID 형식을 송신하는지는 [확인 필요]이다.
- TC에만 있는 내용 (유지 권장): `restart-ms 1000`, sample-point 0.625, tq/seg 파라미터 확인. SRS 반영을 제안한다.
- 참고: #1 예시 출력이 `state ERROR-PASSIVE (berr-counter tx 128)`이고 TX dropped가 14다. 버스 상대 장치가 없는 상태의 출력으로 보인다. 실장비 연결 상태의 예시로 바꿀지 검토한다.

## AGSRS-370 [SRS][SID0002] EEPROM Driver (구형, 완료)
- 연결 TC: G2T-389
- REQ 커버리지:
  - at24 드라이버 device tree 정의: ❌ (직접 확인 없음)
  - sysfs 인터페이스 제공: ❌ (TC는 `eeprom-util`로 읽음)

### G2T-389 [AC GEN2][Interface][Pheripheral Interface] EEPROM Driver — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [누락] at24 바인딩·sysfs: 스텝 #1 뒤에 확인 스텝을 추가한다. 경로는 TC의 `read 2 0x54`에서 유도한 것이며 실기 확인이 필요하다.
    - Action 초안: "`ls -l /sys/bus/i2c/devices/2-0054/driver` / `ls -l /sys/bus/i2c/devices/2-0054/eeprom`"
    - Expected 초안: "driver 링크가 `at24`를 가리키고 `eeprom` sysfs 파일이 존재 해야 함"
- TC에만 있는 내용 (유지 권장): `eeprom-util read 2 0x54`로 MAC Address 읽기. 실사용 데이터 검증이므로 SRS 반영을 제안한다.

## AGSRS-367 [SRS][SID0005] LTE Modem Driver (구형·테스트 방법 있음, 완료)
- 연결 TC: G2T-2701
- REQ 커버리지 (SRS 테스트 방법 1~4 기준):
  - 1. 모뎀 인식·드라이버 바인딩: ✅ G2T-2701 #1~#4
  - 2. 데이터 연결(`lte-modem-test.sh`): ✅ #5 (종료 코드 확인 없음)
  - 3. 종합 점검(`lte_porting_check.sh`): ✅ #6 (`PORTING STATUS` 확인 없음)
  - 4. 재장착 후 재시험: ❌

### G2T-2701 [AC GEN2][Interface][Wireless Interface] LTE Modem Driver — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [누락] SRS 4번: 스텝 #6 뒤에 재장착 재시험 스텝을 추가한다.
    - Action 초안: "모뎀 USB 분리 후 재연결 > `ls -l /dev/lte_modem0 /dev/cdc-wdm0` / `ip link show wwan0` > `sh /etc/edge/test/lte-modem-test.sh` 재실행"
    - Expected 초안: "/dev/lte_modem0, /dev/cdc-wdm0, wwan0이 다시 생성되고 `LTE modem test passed`가 출력 되어야 함"
  - [구체화] 스텝 #1: 사전 조건 "데이터 사용 가능한 SIM과 안테나 연결"을 추가한다(SRS 사전 조건).
  - [구체화] 스텝 #5: Expected에 "종료 코드 0(`echo $?`), 연속 ping 손실 0%"를 추가한다. SRS에 따르면 DNS/HTTP는 WARNING이어도 허용된다.
  - [구체화] 스텝 #6: Expected에 "`PORTING STATUS: HEALTHY` 출력, 종료 코드 0"을 추가한다. SRS 판정 기준은 FAIL 0건이다.
  - [불일치·확인 필요] 모뎀 모델이 다르다.
    - TC #1 Expected: Quectel EC25 `2c7c:0125`
    - SRS 지원 제품: MultiTech MTCM2-L4G1D-B03-KIT
    - 근거: SRS가 직접 "기존 스크립트 기준: Quectel `2c7c:0125` — 키트 실물의 USB ID는 실기 확인 후 확정"이라고 적었다. 최종 USB ID가 정해지면 TC와 SRS를 함께 갱신해야 한다.
- TC에만 있는 내용 (유지 권장): #6 PASS 23 / WARN 0 판정. SRS보다 엄격하므로 유지하되, WARN을 허용할지는 SRS와 맞출지 검토한다.
- 참고: #6 명령어가 `sh /etc/edge/test/lte_porting_check.sh/`로 끝에 `/`가 붙어 있어 실행에 실패할 수 있다.

## AGSRS-528 [SRS][SID0901] Device Data Collection Performance (구형·설명형, 완료)
- 연결 TC: G2T-2381
- REQ 커버리지:
  - SPI periodMs 변경분이 실제 주기에 반영: ✅ G2T-2381 #2, #3
  - CAN 최대 구성(≈370 frame/s, 400 frame/s 이하)에서 수집 주기·지연 유지: △ #4 (frame/s 부하 측정 없음)
  - 수집 데이터가 다음 telemetry tick(1 tick 이내)에 실림: ✅ #5

### G2T-2381 [AC GEN2][Performance And Stability][Data Collection Performance] Device Data Collection Performance — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] 스텝 #4: Expected에 "같은 60초 구간 candump 수신 프레임 수 / 60 = 버스 부하(frame/s)를 기록하고 400 frame/s 이하(최대 구성 ≈370) 조건에서 시험했음을 확인"을 추가한다(SRS 부하 조건).
  - [구체화] 스텝 #2 Expected "periodMs 가 정상적으로 변경 되어야 함"을 구체화한다.
    - get_register_map_json을 다시 조회해 `grep -oE '"periodMs":[0-9]+'`로 periodMs=100 / 1000을 확인한다.
    - version이 +1 되었는지 확인한다.
  - [구체화] 스텝 #1: Expected가 비어 있다. "perf.log에 두 토픽이 65초 동안 기록 되어야 함" 정도를 넣는다. Data란의 "테스트 방법 재확인 필요"는 기존 작성자 메모이므로 유지한다. 평균 간격·지연 계산 방법(`grep -oE` 기반)은 [확인 필요]이다.
- TC에만 있는 내용 (유지 권장): "실제 주기 = 읽기 시간 + periodMs이므로 차이 0.9s ± 0.05s로 판정", 지터 포함 1.05s, 재부팅·프로세스 재시작 없음, CPU 사용률 참고 기록. SRS 반영을 제안한다(구체적 수용 기준).

## AGSRS-530 End-to-End Software Update Duration Performance (구형, 완료)
- 연결 TC: G2T-891
- REQ 커버리지: 150MB 기준 원격 SW 업데이트 10분 이내(MPU 기준, MPU 약 2분) △ G2T-891 #1. 시간 기준은 같지만 업데이트 경로가 다르다.

### G2T-891 [AC GEN2][Performance and Stability][Software Update Performance & Time Budget] Software Update Speed — 판정: 확인 필요
- 보완점 (기존 스텝 유지 전제):
  - [불일치·확인 필요] 업데이트 경로가 다르다.
    - TC Action: Web HMI 9111 > service > update (로컬 업데이트)
    - SRS: "원격 소프트웨어 업데이트"
    - TC Expected에도 SRS 문장("원격 … 10분 이내")이 인용되어 있어, 로컬 경로로 대체한 것이 의도인지 확인이 필요하다. 원격(서버 OTA) 경로 시험 방법은 [확인 필요]이다.
  - [구체화] 스텝 #1:
    - 측정 조건 "업데이트 패키지 약 150MB"를 명시한다.
    - 측정 구간(업데이트 시작 클릭 → 재부팅 후 새 버전 확인 시점)을 명시한다.
    - Expected에 "업데이트 후 버전이 대상 버전으로 표시 되어야 함"을 추가한다.

## AGSRS-583 [SRS][SID0904] Monitoring(WebHMI) page responsiveness (구형·Requirement/Test method, 완료)
- 연결 TC: G2T-2359
- REQ 커버리지:
  - 실시간 모니터링 화면·차트 5초 이내 갱신: ✅ G2T-2359 #1 (차트 언급 없음)
  - 다중 사용자 동시 접속 환경에서도 보장: ❌

### G2T-2359 [AC GEN2][Performance And Stability][User Interface Responsiveness] Monitoring(WebHMI) page responsiveness — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [누락] 다중 사용자: 스텝 #1 뒤에 동시 접속 스텝을 추가한다.
    - Action 초안: "PC/브라우저 2개 이상에서 동시에 Web HMI > Monitoring 접속 > 데이터 확인"
    - Expected 초안: "모든 접속 화면에서 모니터링 데이터가 5초 이내로 지속적으로 갱신 되어야 함"
    - 동시 접속 수는 SRS에 없으므로 [확인 필요]이다.
  - [구체화] 스텝 #1 Expected에 "차트 포함"을 명시한다(SRS: "실시간 모니터링 화면 및 차트").

## AGSRS-531 [SRS][SID0904] User Interface Responsiveness (구형·Requirement/Test method, 완료)
- 연결 TC: G2T-2360
- REQ 커버리지: Web UI 사용자 입력 1초 이내 반응 ✅ G2T-2360 #1. 측정 예시와 백엔드 시간 제외 조건이 SRS와 같다.

### G2T-2360 [AC GEN2][Performance And Stability][User Interface Responsiveness] User Interface Responsiveness — 판정: 양호
- 근거: SRS Test method(입력 예시, 최초 시각적 반응, IPC·백엔드 제외, 1초)를 그대로 반영했다.

## AGSRS-199 [SRS][SID0803] Secure Boot Support (구형, 완료)
- 연결 TC: G2T-1417
- REQ 커버리지:
  - 로더·커널 무결성·서명 검증: ✅ G2T-1417 #1 (HAB `Secure boot enabled`, `No HAB Events Found!`)
  - 루트파일시스템 무결성·서명 검증: ❌

### G2T-1417 [AC GEN2][Security][Secure Boot] Secure Boot Support — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [누락] rootfs 무결성: 스텝 #1 뒤에 rootfs 검증 확인 스텝을 추가한다. 검증 방식(예: dm-verity 등)과 확인 로그·명령은 SRS에 없어 [확인 필요]이다. 구현 범위가 로더·커널까지라면 SRS 보강이 필요할 수 있다.
  - [구체화] 스텝 #2 Expected "모든 App이 정상 동작"을 구체화한다.
    - 예: `systemctl --failed`에 실패 unit이 없어야 함
    - 예: `docker ps`에 `ac_system_gen2`가 Up 상태여야 함
    - 판정 대상 App 목록은 [확인 필요]이다.
- TC에만 있는 내용 (유지 권장): Serial 115200 bps 부팅 로그, `HAB Configuration: 0xcc, HAB State: 0x99` 값 판정. SRS 반영을 제안한다.

## AGSRS-198 [SRS][SID0802] 보안 데이터 저장 (구형, 완료)
- 연결 TC: G2T-386
- REQ 커버리지:
  - 보안 데이터 암호화 저장: △ G2T-386 #1 (평문 key 미검출로 간접 확인)
  - 암호화 키의 안전한 키 저장소 보관: ❌
  - 무단 접근·변조 보호: ❌
  - SRS 명시 시험(script 실행 시 key 미검출): ✅ G2T-386 #1

### G2T-386 [AC GEN2][Security][Secure Data Protection] 보안 데이터 저장 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [확인 수단] 암호화 저장: 스텝 #1 뒤에 보조 확인을 추가한다. 근거는 G2T-383 df 출력의 `/dev/mapper/encrypted … /edge/sp`이다.
    - Action 초안: "`mount | grep /edge/sp`"
    - Expected 초안: "`/edge/sp`가 `/dev/mapper/encrypted`(암호화 볼륨)로 마운트 되어 있어야 함"
  - [누락] 키 저장소, 무단 접근·변조 보호: 확인 방법이 SRS에 없어 [확인 필요]이다. SRS 시험 방법이 script 1개뿐이므로 SRS 보강이 필요할 수 있다.

## AGSRS-40 [SRS][SID0301] Ethernet Service (구형, 완료)
- 연결 TC: G2T-391
- REQ 커버리지:
  - systemd-networkd로 Ethernet 관리: ❌
  - Static IP: ✅ G2T-391 #2
  - DHCP: ❌
  - Link monitoring: ❌

### G2T-391 [AC GEN2][System][Communication Service] Ethernet Service — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [누락] systemd-networkd 관리: 스텝 #2 뒤에 확인 스텝을 추가한다.
    - Action 초안: "SSH > `networkctl status eth0`"
    - Expected 초안: "eth0이 configured 상태이고 설정한 Address가 표시 되어야 함"
  - [누락] DHCP: 스텝 추가를 제안한다.
    - Action 초안: "Service > Network > Ethernet에서 DHCP로 변경 > `ip -4 -br addr show eth0`"
    - Expected 초안: "DHCP 서버로부터 IP가 할당 되어야 함"
  - [누락] Link monitoring: 스텝 추가를 제안한다.
    - Action 초안: "Ethernet 케이블 분리 > 재연결 > `journalctl -u systemd-networkd --since \"-5min\" | grep eth0`"
    - Expected 초안: "링크 해제·복구(Lost carrier / Gained carrier) 로그가 기록 되어야 함"
    - 케이블 분리 중에는 SSH가 끊기므로 재연결 후 조회한다. 로그 문구는 [확인 필요]이다.
  - [불일치·확인 필요] #2 Expected 예시 로그에 `errorCode: 400`과 `message: 'Ethernet configuration applied successfully', status: 'success'`가 함께 있다. 성공 판정 기준(status 기준인지 errorCode 기준인지) 확인이 필요하다.
- TC에만 있는 내용 (유지 권장): Web HMI 9111 > Service > Network > Ethernet 경로와 `set_ethernet_config` 요청/응답 로그 확인.

## AGSRS-301 [SRS][SID1005] LTE Modem 관리 (구형·Requirement, 완료)
- 연결 TC: G2T-2663
- REQ 커버리지:
  - AT 명령으로 모뎀 SN·신호 세기 조회, 상태 모니터링: △ G2T-2663 #1 (LTE·IP만 확인, SN·신호 없음)
  - 상태에 따른 조치: ❌ (이 TC 기준. SIM 미인식 → USB Power cycle 조치는 G2T-2411(AGSRS-373 연결)에서 확인 중)

### G2T-2663 [AC GEN2][Unified Edge Platform][Host Service] Cellular 기본 동작 확인 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] 스텝 #1 Expected가 Action 문장을 반복하고 있다. "Cellular Information에 LTE 상태, IP Address와 함께 모뎀 SN(IMEI 등)·신호 세기가 표시 되어야 함"을 추가한다. HMI 표시 항목명은 [확인 필요]이다.
  - [확인 수단] AT 조회는 보조 확인으로 제안한다. 예: `/dev/lte_modem0`에 `AT+CGSN`(SN), `AT+CSQ`(신호)를 보내 HMI 값과 대조한다. 셸에서 AT를 보내는 방법은 [확인 필요]이다.
  - [누락] 상태에 따른 조치: G2T-2411 시나리오(SIM 제거 → `SIM not recognized` → USB Power OFF/ON)가 이 요구에 해당한다. 합산 커버리지를 판단할 때 G2T-2411을 함께 본다.
- TC에만 있는 내용 (유지 권장): `ifconfig`로 `wwan0` 정보 확인.

## AGSRS-376 [SRS][SID0302] Logging (구형, 완료)
- 연결 TC: G2T-347
- REQ 커버리지: Journalctl로 Host Level Logging 관리 ✅ G2T-347 #1

### G2T-347 [AC GEN2][System][System Service] Logging — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] 스텝 #1에 Log Level 변경 방법을 추가한다. 예: "Web HMI > Service > Log Level에서 각 Level로 변경 후 `journalctl -f` 확인". 이 경로는 G2T-1961 #1에서 쓰는 것이다. 변경 대상 모듈은 [확인 필요]이다.
  - [구체화] Expected "Level별로 표시 된다"를 구체화한다. 예: "설정 Level 이상 로그만 출력 되어야 하며, 로그 접두어 `[D]`/`[I]`/`[W]`/`[E]`로 구분된다 (예: ERROR 설정 시 `[E]`만 출력)". 접두어 형식은 G2T-1961, G2T-1960 로그 예시 근거이며, `[W]`·`[E]` 표기는 [확인 필요]이다.
- TC에만 있는 내용 (유지 권장): Level별 출력 범위 표(DEBUG ~ ERROR). SRS 반영을 제안한다.

## AGSRS-65 [SRS][SID0302] Dual Bank (구형, 완료)
- 연결 TC: G2T-382
- REQ 커버리지:
  - 장애 시 대체 부팅: ✅ G2T-382 #1~#3 (bootcnt → 파티션 p2 → p6)
  - 업데이트 시 이중 구조(반대 뱅크 설치·전환): ❌
  - Kernel 뱅크 전환: △ (rootfs mount만 확인)

### G2T-382 [AC GEN2][System][System Service] Dual Bank — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [누락] 안정적 업데이트: 스텝 #3 뒤에 업데이트 후 뱅크 전환 확인 스텝을 추가한다.
    - Action 초안: "MPU FW 업데이트 진행 > 재부팅 후 `mount` 확인"
    - Expected 초안: "업데이트 전과 반대 뱅크(mmcblk2p2 ↔ mmcblk2p6)로 부팅 되어야 함"
  - [확인 수단] Kernel 뱅크: 현재 부팅 뱅크를 나타내는 U-Boot 환경변수를 `fw_printenv`로 보조 확인할 수 있다. 변수명은 [확인 필요]이다.
  - [구체화] 스텝 #1, #2 Expected가 비어 있다. #1에 "현재 부팅 파티션 mmcblk2p2 확인", #2에 "재부팅 진행"을 넣는다.
- TC에만 있는 내용 (유지 권장): `fw_setenv bootcnt 9`로 부팅 실패를 모사하는 절차. SRS 반영을 제안한다.

## AGSRS-64 [SRS][SID0302] Partition (구형, 완료)
- 연결 TC: G2T-383
- REQ 커버리지:
  - LOG Partition: ✅ #2 (`/edge/log` p9)
  - Secure Partition: ✅ #2 (`/dev/mapper/encrypted` `/edge/sp`)
  - DB Partition: ✅ #2 (`/edge/db` p8)
  - ETC Partition: ✅ #2 (`/edge/etc` p7)

### G2T-383 [AC GEN2][System][System Service] Partition — 판정: 양호
- 근거: SRS 4개 파티션을 모두 마운트 지점·장치명으로 확인한다. TC에만 있는 docker 파티션(p11)과 Confluence 링크는 유지를 권장한다.

## AGSRS-492 [SRS][SID0302] Read only Rootfs (구형·테스트 방법 있음, 완료)
- 연결 TC: G2T-416
- REQ 커버리지: rootfs 쓰기 불가(touch 실패, 파일 미생성) ✅ G2T-416 #1, #2

### G2T-416 [AC GEN2][System][System Service] Read only Rootfs — 판정: 양호
- 근거: SRS 테스트 방법과 PASS/FAIL 판별 기준을 그대로 반영했다.

## AGSRS-41 [SRS][SID0303] WiFi Station Service (구형·STA 시험 절차 있음, 완료)
- 연결 TC: G2T-1955
- REQ 커버리지 (SRS 시험 ID 기준):
  - STA-01 서비스·D-Bus: ✅ #2
  - STA-02 스캔·목록: △ #3, #4 (필드·최강 BSSID 판정 기준 없음)
  - STA-03 연결·신호·상태: △ #5, #6 (판정 기준이 예시 출력뿐)
  - STA-04 연결·해제 이벤트·복구: △ #7 (최종 status 확인 없음)
  - 자동 재연결: ✅ #8
  - 비인가 사용자 제어 소켓 접근 차단: ❌
  - 키 재설정 이벤트: SRS 자체에 "현재 구현 미확인, 별도 보완 필요"로 되어 있어 대상에서 제외했다.

### G2T-1955 [AC GEN2][System][Wireless Service] WiFi Station Service — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] 스텝 #4 Expected에 STA-02 Pass 기준을 추가한다.
    - `payload.data.ap_list` 각 항목에 bssid/ssid/frequency(MHz)/signal_level(dBm)/flags 5개 필드가 있어야 한다.
    - 동일 SSID는 최강 신호 BSSID 1개만 있어야 한다.
    - `wpa_cli scan_results` 원본 값과 일치해야 한다.
  - [구체화] 스텝 #6 Expected에 STA-03 Pass 기준을 명시한다.
    - STATUS가 ssid=<AP명>, `wpa_state=COMPLETED`이고 mlan0에 IP가 있어야 한다.
    - API가 `is_connected=true`이고 SSID/BSSID/IP가 STATUS와 같아야 한다.
    - RSSI와 `signal_strength`가 같은 dBm 스케일이어야 한다.
    - 연결 요청의 success만으로 Pass 처리하지 않는다.
  - [구체화] 스텝 #7 끝에 `wpa_cli -i mlan0 status`를 추가한다(SRS STA-04). Expected에 "disconnect 후 `wpa_state=DISCONNECTED`, reconnect 후 `COMPLETED`"를 추가한다.
  - [누락] 제어 소켓 접근 차단: 스텝 추가를 제안한다.
    - Action 초안: "`setpriv --reuid=65534 --regid=65534 --clear-groups wpa_cli -i mlan0 ping`". AGSRS-42 AP-01의 setpriv 방식을 응용한 것이다.
    - Expected 초안: "PONG이 반환되지 않고 접근이 거부 되어야 함"
    - 정확한 출력은 [확인 필요]이다.
- TC에만 있는 내용 (유지 권장): #8 AP 전원 OFF → ON 자동 재연결 시 이벤트 로그 예시, #3·#6·#7 MQTT 응답·이벤트 예시 출력.
- 참고:
  - #5 명령어가 한 줄로 합쳐져 `echo mosquitto_pub …`가 되었다. 이대로면 실제로 발행되지 않고 문자열만 출력된다. SRS처럼 `echo` 뒤와 `unset` 앞에 줄바꿈이 필요하다.
  - #5는 `jq`를 사용한다. SRS 원문도 같지만 장비 셸에 `jq`가 없다는 실험실 규칙과 충돌한다. 대안: `-m "{\"ssid\":\"<AP명>\",\"password\":\"$WIFI_TEST_PSK\"}"`.

## AGSRS-42 [SRS][SID0303] WiFi AP Service (구형·AP 시험 절차 있음, 완료)
- 연결 TC: G2T-1956
- REQ 커버리지:
  - AP-01 기본 설정·권한: △ #2 (PSK 길이·`write_rc` 판정 없음)
  - AP-02 서비스·로그: ✅ #3
  - AP-03 단말 접속·DHCP: ✅ #4
  - 채널 API 변경 → hostapd restart 후 반영, 다른 대역 채널 거부: ❌

### G2T-1956 [AC GEN2][System][Wireless Service] WiFi AP Service — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] 스텝 #2는 명령을 실행하지만 Expected에 일부 판정이 빠져 있다. SRS AP-01 Pass 기준을 추가한다.
    - "PSK length=63"
    - "write_rc=1 (비인가 사용자 설정 변경 차단)"
    - "channel=0은 자동 선택이므로 실제 채널 1~11"
  - [누락] 채널 API: 스텝 #3 뒤에 채널 변경 스텝을 추가한다.
    - Action 초안: "채널 변경 API 요청 > `systemctl restart hostapd` > `hostapd_cli -i uap0 status | grep -E '^(state|channel)='`"
    - Expected 초안: "변경한 채널로 AP가 ENABLED 되어야 함"
    - 다른 대역 채널 거부는 SRS에 명시된 예외이므로 함께 확인한다.
    - 채널 API 토픽과 요청 형식은 SRS에 없어 [확인 필요]이다.
- TC에만 있는 내용 (유지 권장): #1 Wi-Fi 이벤트 구독 선행, #3 hostapd 시작·중지 로그 문구 예시.

## AGSRS-319 [SRS][SID1002] Rotation (구형·Requirement, 완료)
- 연결 TC: G2T-2408
- REQ 커버리지:
  - 부팅 후 24시간마다 로그 초기화: ❌
  - 로그 파일 압축: ❌
  - 지정 기간 지난 로그 삭제: ❌
  - TC는 SRS에 없는 "FW 업데이트 후 OLD machine-id journal 폴더 삭제"를 확인한다.

### G2T-2408 [AC GEN2][Unified Edge Platform][System Log] OLD ID의 journal 폴더 삭제 기능 추가 — 판정: 확인 필요
- 보완점 (기존 스텝 유지 전제):
  - [불일치·확인 필요] 기능 범위가 다르다.
    - TC: OLD machine-id journal 폴더 삭제(업데이트 후 정리)
    - SRS: 24h 주기 rotation·압축·보존 기간 삭제
    - 근거: TC 제목이 "기능 추가" 형태라 SRS 작성 이후 추가된 개선 항목으로 보인다. SRS 보강(machine-id 폴더 정리 요구 추가)이 필요할 수 있다. 다른 TC가 Rotation 3개 요구를 다루는지 확인이 필요하다.
  - [구체화] 스텝 #1 Expected가 비어 있다. "`ls /edge/log/system/journal/` 폴더명과 `cat /etc/machine-id` 값이 일치 해야 함"과 기준값 `du -sh /edge/log/system/journal` 기록을 추가한다.
  - [확인 수단] 스텝 #2 "디스크 사용량이 늘지 않아야 함": `du -sh /edge/log/system/journal`로 #1 기록값과 비교하는 방법을 추가한다.

## AGSRS-373 [SRS][SID0303] LTE Service (구형, 완료)
- 연결 TC: G2T-2411, G2T-2412
- REQ 커버리지 (2개 TC 합산):
  - ModemManager 설정: ❌
  - D-Bus 인터페이스: ❌
  - 두 TC는 SRS에 없는 sys_manager의 SIM 미인식 복구(USB Power cycle, 20초 인식 대기)와 Cellular Deactivate 유지(quectel-cm)를 확인한다.
  - SRS 비교 근거: AGSRS-367(LTE Modem Driver) 테스트 방법도 `quectel-cm.service`를 기준으로 하고 "LTE 활성화 로직 등 서비스 계층은 AGSRS-373 범위"라고 적었다. AGSRS-373 본문(ModemManager)은 현재 구현과 맞지 않는 낡은 내용일 가능성이 크다. SRS 보강이 필요할 수 있다.

### G2T-2411 [AC GEN2][System][Wireless Service] USB Power on시 모뎀 인식시간 20초 추가 — 판정: 확인 필요
- 보완점 (기존 스텝 유지 전제):
  - [불일치·확인 필요] SRS(ModemManager·D-Bus)와 TC(sys_manager `[SM]` 로그, USB Power cycle)의 대상이 다르다. 위 근거로 SRS가 낡은 것으로 보인다. ModemManager 사용 여부는 `systemctl is-active ModemManager`로 확인할 수 있다([확인 필요]).
  - [구체화] 스텝 #5 "최대 20초" 판정 방법을 추가한다. "`[USB] Power ON: usb1` 로그 시각부터 `Detected LTE modem` 또는 `lte_modem0` 생성 로그 시각까지 20초 이내 여야 함". 두 패턴은 #3 grep에 이미 있다. 정확한 판정 로그는 [확인 필요]이다.
- TC에만 있는 내용 (유지 권장): SIM 제거 → `SIM not recognized (AT+CIMI failed)` → USB Power OFF/ON → wwan0 IP 재할당의 복구 시나리오. AGSRS-301 "상태에 따른 조치"에도 해당하므로 SRS 반영을 제안한다.

### G2T-2412 [AC GEN2][System][Wireless Service] LTE Activation 로직 개선 추가 — 판정: 확인 필요
- 보완점 (기존 스텝 유지 전제):
  - [불일치·확인 필요] SRS(ModemManager·D-Bus)와 TC(quectel-cm 활성화 로직)의 대상이 다르다. 근거는 G2T-2411과 같다.
  - [구체화] 스텝 #3 Expected가 비어 있다. "재연결마다 `systemctl is-active quectel-cm`이 inactive 유지"를 추가한다. 보조로 `journalctl --since "-5min" | grep -c "Restarting quectel-cm"`이 0인지 확인한다. 이 패턴은 G2T-2411 #3 grep에서 가져왔다.
  - [구체화] 스텝 #4: Action은 `ping -I wwan0`이지만 Expected는 "wwan0이 보이지 않음"이다. Expected에 "ping이 실패(인터페이스 없음) 해야 함"을 명시하면 판정이 명확해진다.
  - [누락] Activation happy case: 스텝 #4 뒤에 활성화 복귀 스텝을 추가한다. TC 제목이 "LTE Activation 로직 개선"이다.
    - Action 초안: "Network > Cellular에서 Cellular Activate로 변경 > `systemctl is-active quectel-cm` / `ip -4 -br addr show wwan0`"
    - Expected 초안: "quectel-cm이 active가 되고 wwan0에 IP가 할당 되어야 함"
- TC에만 있는 내용 (유지 권장): Deactivate 상태에서 USB 재연결 3회 반복 시 재시작되지 않는지 확인. SRS 반영을 제안한다.
