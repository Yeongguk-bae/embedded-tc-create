# 02-uep-connectivity-host-log 점검 결과
- TC 36건 / SRS 30개 / 양호 7 · 보완 권장 22 · 확인 필요 7
- 그룹 요약:
  - SRS 30개가 모두 구형이다(REQ ID 없음, 상태 전부 `완료`). Host Service SRS 대부분은 "테스트 절차" 명령어를 담고 있고, TC가 이 명령어를 그대로 옮겨 쓴 경우가 많다. 그래서 명령어는 맞지만 Expected가 "정상적으로 출력 되어야 함"이나 빈칸으로 남은 스텝이 반복된다.
  - Expected 예시 값이 특정 빌드·장비에서 캡처한 고정 값(BUILD_DATE, IP, JSON 일부)이라 판정 기준이 모호하다(G2T-92/95/96). "직접 확인 값과 일치"처럼 비교 기준으로 바꾸는 구체화가 필요하다.
  - SRS 절차에 있는 핵심 검증이 TC에서 빠진 경우가 있다: Internet fallback(AGSRS-298), chkrootkit 02:00 스케줄 실행(AGSRS-307), MQTT `set_led_control`(AGSRS-304), `timedatectl show | grep NTP`(AGSRS-305).
  - System Log(AGSRS-318/319/320)와 Flexible connectivity 일부(G2T-3/72/73) TC는 요구 문장을 Action에 그대로 옮겨 놓았고 확인 명령·경로·Expected가 거의 없다.
  - WiFi TC 4건(G2T-2414/2660/2661/2662)은 Wi-Fi 클라이언트(동글·SSID 접속)를 시험한다. 반면 연결 SRS AGSRS-299는 hostapd(AP) 관리라서 SRS 연결이나 SRS 내용 확인이 필요하다. eMMC(G2T-2416)와 USB OC(G2T-2417 제목)처럼 SRS에 없는 신규 기능 TC도 있다.

## AGSRS-266 [SRS][SID1007] Device 정보 파악 (구형, 완료)
- 연결 TC: G2T-1419
- REQ 커버리지: 연결정보 ✅ G2T-1419 #1, #4~5 / Nameplate ✅ G2T-1419 #2~3 (#3 Expected 미확정) / deviceData ❌

### G2T-1419 [AC GEN2][Unified Edge Platform][Flexible Connectivity] Device 정보 파악 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] 스텝 #3: Data에 "작성중", Expected에 "로그가 정상적으로 존재해야 함 (확인 예정)"이 남아 있다. Action의 grep 패턴대로 Expected를 "`[DM]` 로그에 `pcs_version ... updated`, `bpu_version ... updated`가 각 1건 이상 출력"으로 확정할 것을 제안한다(실제 문구는 [확인 필요]).
  - [누락] deviceData: SRS 괄호의 "deviceData"를 확인하는 스텝이 없다. 스텝 #3 뒤에 "SSH > `mosquitto_sub -h 127.0.0.1 -v -t 'emsp/device_manager/energy_link/noti/device_cycle_data' -W 10 | grep -c qcells_ess_g4` 입력 및 Web HMI Monitoring 확인" / Expected "카운트가 0보다 크고, Web HMI Monitoring 값이 갱신되어야 함" 추가를 제안한다(명령은 같은 그룹 G2T-1422·G2T-1962에서 가져옴).
  - [구체화] 스텝 #4 Expected가 비어 있다. 스텝 #5 Expected의 앞부분을 옮겨 "세션 1에 CAN rid `connected: false` 메시지가 수신되어야 함 (SPI rid는 `connected: true` 유지)"를 넣을 것을 제안한다.
- TC에만 있는 내용 (유지 권장): CAN down/up 동안 Web HMI의 PCS/배터리 정보가 공란 없이 유지되는지 확인하는 부분. SRS 본문이 한 줄뿐이므로 SRS 보강 필요 가능(정보 유지 조건 반영 제안).

## AGSRS-267 [SRS][SID1007] Configuration 기반 Device 연결 (구형, 완료)
- 연결 TC: G2T-1420
- REQ 커버리지: configuration으로 Device 연결 ✅ #2 / protocols 항목·rid·registerMapId ✅ #2, #4 / 레지스터 맵 없는 항목만 실패 ✅ #4 / 허용 안 된 프로토콜은 저장 단계에서 거절·기존 설정 유지 ✅ #5 / configuration·레지스터 맵 변경 시 재부팅 없이 재연결 ⚠️ 부분(재부팅 여부 미확인, 레지스터 맵 변경 케이스 없음)

### G2T-1420 [AC GEN2][Unified Edge Platform][Flexible Connectivity] Configuration 기반 Device 연결 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [확인 수단] 스텝 #2에 "위 명령 실행"이라고만 되어 있고 명령이 없다(스텝 #1에도 없음). 스텝 #3의 "1번과 같이 확인"도 가리키는 대상이 불분명하다. 스텝 #2 Action에 `journalctl -b | grep "Device created"`, `mosquitto_sub -h 127.0.0.1 -v -t 'emsp/all/energy_link/noti/device_connection' -C 1 -W 5`를 명시하고(G2T-1419·G2T-1422와 같은 명령), #3은 "스텝 #2와 같이 확인"으로 고칠 것을 제안한다.
  - [누락] 재부팅 없이 재연결: 스텝 #3 Expected에 "재부팅 없이(`uptime` 유지) 적용 직후 `Device created` 로그가 새로 출력"을 추가할 것을 제안한다. 스텝 #3 뒤에는 "CAN 항목을 다시 추가하고 적용" / Expected "재부팅 없이 `Device created: <CAN rid> (protocol: CAN)`이 다시 출력되고 device_connection에 CAN rid `connected: true`" 추가를 제안한다(CAN 항목 원복도 겸함).
  - [누락] 레지스터 맵 변경 시 재연결: SRS는 "레지스터 맵이 변경되면"도 요구한다. 변경·적용 방법이 TC/SRS에 없어 [확인 필요].
  - [구체화] 스텝 #5 FAIL "3번과 같음"이 무엇을 가리키는지 모호하다. 의도대로라면 "스텝 #4 FAIL과 같음"으로 표기할 것을 제안한다.
- TC에만 있는 내용 (유지 권장): registerMapId 오류 시 1~2분 뒤 `E03105F~E03108F OCCURRED` 발생, System Health에서 QcellsSPI = Connected 확인, 프로토콜 오류 시 HMI 에러 팝업. SRS에는 고장 코드 발생 조건이 없으므로 SRS 반영 제안.

## AGSRS-269 [SRS][SID1007] CAN 프로토콜 (구형, 완료)
- 연결 TC: G2T-1422
- REQ 커버리지: CAN 지원 ✅ #2 / read 그룹 레지스터를 CAN ID 기준으로 해석해 텔레메트리 보고 ✅ #3 / device_connection 보고·3초 재연결 ✅ #4

### G2T-1422 [AC GEN2][Unified Edge Platform][Flexible Connectivity] CAN 프로토콜 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [확인 수단] 스텝 #2의 `grep -E "Device created.*CAN|[CAN] Driver opened"`에서 `[CAN]`은 정규식 문자 클래스(C/A/N 중 한 글자)로 해석된다. 그래서 실제 로그 `[CAN] Driver opened`는 매칭되지 않는다(`]` 다음에 공백이 옴). `"Device created.*CAN|\[CAN\] Driver opened"`처럼 이스케이프할 것을 제안한다.
  - [구체화] 스텝 #3 PASS의 "프레임 데이터와 일치"는 비교 방법이 없다. "candump의 특정 CAN ID 데이터 바이트를 register map의 offset·scaleFactor로 환산한 값이 device_cycle_data의 해당 metricPath 값과 같음"처럼 대상 CAN ID와 metric 1개를 정해 둘 것을 제안한다(대상 ID는 [확인 필요]).
- TC에만 있는 내용 (유지 권장): `Connection lost, restarting...`, `Reconnecting failed, retrying...` 등 구체 로그 문구, HMI 값 갱신 확인.

## AGSRS-272 [SRS][SID1007] On-Demand Read 처리 (구형, 완료)
- 연결 TC: G2T-1443
- REQ 커버리지: On-Demand Read 수행 ✅ #2 (metricPath 기반) / 레지스터 주소 기반 Read(READ_REGISTER) ❌ / 프로토콜 범위 "Modbus 대상, CAN은 미제공" ⚠️ TC는 QcellsSPI로 진행(불일치) / (PRD-0021 240V/208V Auto-detect는 근거 PRD라 요구 문장 아님)

### G2T-1443 [AC GEN2][Unified Edge Platform][Flexible Connectivity] On-Demand Read 처리 — 판정: 확인 필요
- 보완점 (기존 스텝 유지 전제):
  - [불일치·확인 필요] SRS 노트는 "On-Demand Read는 Modbus 대상으로 구현(EWP-2447)"이라고 한다. TC는 "rid 두 개 나올 경우 QcellsSPI로 진행"이라며 SPI로 읽는다. → 근거: G2T-1444(AGSRS-273)도 SPI rid에 `send_read_metric`을 써서 값을 확인하므로 실제 구현은 SPI read를 지원하는 것으로 보인다. TC 쪽이 최신이고 SRS 보강 필요 가능.
  - [누락] 레지스터 주소 기반 Read: SRS는 metricPath와 레지스터 주소 두 방식을 모두 요구한다. 스텝 #2 뒤에 "레지스터 주소 기반 read 요청(예: SPI rid, `registerAddress` "0x8580")" / Expected "응답이 수신되고 값이 metricPath read 결과와 같아야 함" 추가를 제안한다. device_manager 서비스 이름(`send_read_register_addr`?)과 payload는 [확인 필요].
  - [구체화] 스텝 #1 Action 안의 "B. 오류 처리"(없는 deviceId, 잘못된 metricPath, 통신 끊김)는 Expected가 없다. 별도 스텝으로 추가하고 Expected에 error_code를 적을 것을 제안한다. 단 AGSRS-272에는 Read 오류 코드가 정의되어 있지 않다. AGSRS-273(Write) 기준이면 `DEVICE_NOT_FOUND`/`INVALID_REQUEST`가 예상되지만 Read 응답 값은 [확인 필요].
  - [구체화] 스텝 #1 Expected가 비어 있다. 스텝 #1은 "deviceId 확인" 준비 스텝이므로 Expected를 "device_connection에서 QcellsSPI `protocol_rid`가 `connected: true`로 확인됨"으로 둘 것을 제안한다.
- TC에만 있는 내용 (유지 권장): 통신 끊김 상태에서 요청해도 시스템이 멈추거나 재시작되지 않아야 한다는 확인(경험 기반).

## AGSRS-273 [SRS][SID1007] On-Demand Write 처리 (구형, 완료)
- 연결 TC: G2T-1444
- REQ 커버리지: metricPath 기반 write ✅ #2 / 레지스터 주소 기반 write ✅ #3 / onDemandWrite·write 그룹만 write ✅ #5(읽기 전용 0x8581) / scaleFactor 변환·일부 metric 지정 시 나머지 유지 ❌ / 한 건씩 처리·5초 TIMEOUT·1024건 초과 RESOURCE_BUSY ❌ / error_code NONE·DEVICE_NOT_FOUND·INVALID_REQUEST·WRITE_FAILED ✅ #2, #5, #6 / CAN write ✅ #4

### G2T-1444 [AC GEN2][Unified Edge Platform][Flexible Connectivity] On-Demand Write 처리 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [누락] 일부 metric 지정 시 나머지 유지(SPI): 스텝 #3이 `value: {"LogLevel":3}`처럼 레지스터 단위로 write한다. 0x8580에 다른 metric이 있으면 스텝 #3 Expected에 "write 전후 0x8580의 다른 metric 값이 변하지 않아야 함"을 추가할 것을 제안한다. 0x8580의 metric 구성은 [확인 필요]이며, 없으면 multi-metric write 가능 레지스터를 따로 골라야 한다.
  - [누락] scaleFactor 변환: LogLevel은 scale 1로 보여 변환 검증이 안 된다. scaleFactor ≠ 1인 onDemandWrite metric에 write → read하는 스텝 추가를 제안한다. 대상 metric은 [확인 필요].
  - [누락] TIMEOUT(5초)/RESOURCE_BUSY(1024건 초과): SRS에 명시된 예외다. 재현 방법(응답 없는 장치, 대량 요청)이 실험실에서 가능한지 [확인 필요]. 가능하면 별도 스텝으로 둘 것을 제안한다.
  - [구체화] 스텝 #6 "iii 요청", 스텝 #3 "i의 send_read_metric"처럼 로마 숫자로 참조하는데, 스텝 라벨(i/ii/ii/v/v)과 맞지 않는다. "스텝 #4 요청(CAN write)", "스텝 #2의 send_read_metric"처럼 스텝 번호로 참조할 것을 제안한다. 스텝 #4 Expected 끝의 남은 "i"도 정리한다.
  - [구체화] 스텝 #7 Expected가 비어 있다. "send_read_metric으로 읽은 LogLevel이 준비 단계에서 기록한 원래 값과 같아야 함"을 추가할 것을 제안한다.
- TC에만 있는 내용 (유지 권장): 각 오류 케이스의 `[EL]` 로그 문구(`Device not found`, `Not found addr`, `Type error converting metric`, `Connection not alive for write_data`), "컨테이너 안에는 mosquitto_pub 없음" 안내.

## AGSRS-275 [SRS][SID1007] MQTT Report (구형, 완료)
- 연결 TC: G2T-1962
- REQ 커버리지: Read Data를 사전 정의된 Target Service들에 MQTT로 Report ✅ #1~#4

### G2T-1962 [AC GEN2][Unified Edge Platform][Flexible Connectivity] MQTT Report — 판정: 양호
- 근거: device_cycle_data 건수(SPI 6~10건/10초, CAN 50건 이상)와 6개 서비스 telemetry 토픽·주기를 수치로 확인한다. CAN down/up 시 동작도 있다. Target Service 목록과 건수 기준은 TC에만 있으므로 SRS 반영 제안.

## AGSRS-276 [SRS][SID1007] Connection status Report (구형, 완료)
- 연결 TC: G2T-1963
- REQ 커버리지: Device 연결 status Report ✅ #2~#7 (SPI/CAN 끊김·복구, intended_disconnect, 재구독 시 마지막 메시지 수신)

### G2T-1963 [AC GEN2][Unified Edge Platform][Flexible Connectivity] Connection status Report — 판정: 양호
- 근거: `connected`/`intended_disconnect` 값과 발행 횟수(1회), 재구독 시 즉시 수신까지 구체적으로 확인한다. 참고로 스텝 #1의 `-t '#'`은 출력이 많으므로 `'emsp/all/energy_link/noti/device_connection'`(G2T-1419)으로 좁히면 판독이 쉬워진다.

## AGSRS-270 [SRS][SID1007] 주기적인 Read Data 처리 (구형, 완료)
- 연결 TC: G2T-3
- REQ 커버리지: 통신 방법 식별 ⚠️ #2(확인 방법 없음) / `operation="read"` 그룹만 주기적 Read ⚠️ #2(판정 방법 없음) / `periodMs` 주기 ⚠️ #2 / Data address·Data 항목 ❌ / (SRS 개발자 테스트) `start read group` 로그 ❌, MQTT `NOTI_SERVICE_TELEMETRY` 발행 ❌, 연결 상태에 따른 동작 ❌

### G2T-3 [AC GEN2][Unified Edge Platform][Flexible Connectivity] 주기적인 Read Data 처리 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [확인 수단] 스텝 #1에 Log Level 변경 경로가 없다. "Web HMI > Service > Log Level > Energy Link = Debug"를 명시할 것을 제안한다(G2T-72·G2T-2416과 같은 경로).
  - [확인 수단] 스텝 #2 "EMS 로그에서 확인"에 명령이 없다. SRS 개발자 테스트 방법대로 `journalctl -f | grep "start read group"`을 Action에 추가할 것을 제안한다.
  - [구체화] 스텝 #2 Expected를 SRS 기준으로 바꿀 것을 제안한다: "`start read group : <그룹ID>` 로그가 각 read 그룹의 `periodMs` 간격(예: `monitoring_data` 1000 ms → 약 1초)으로 반복된다. `operation`이 read가 아닌 그룹(onDemandWrite 등) ID는 주기 로그에 나타나지 않는다." 실제 로그 문구는 [확인 필요].
  - [누락] MQTT 발행: 스텝 #2 뒤에 "`mosquitto_sub -h 127.0.0.1 -v -t 'emsp/device_manager/energy_link/noti/device_cycle_data' -W 10 | grep -c 'qcells_mcu/read'`" / Expected "10초 동안 read 그룹 주기에 맞는 건수가 수신되어야 함" 추가를 제안한다(명령과 건수 기준은 G2T-1962 참고).
  - [누락] 연결 상태에 따른 동작: SRS에 기대 동작이 없어 [확인 필요]. 필요하면 G2T-1962 #3~4(can0 down/up 시 SPI 유지)를 참조한다.
- 참고: 끝나면 Energy Link Log Level을 원래 값(INFO)으로 되돌리는 스텝이 없다.

## AGSRS-264 [SRS][SID1007] JSON 기반 정보 Load (구형, 완료)
- 연결 TC: G2T-72
- REQ 커버리지: Configuration·RegisterMaps를 json으로 받아옴 ⚠️ #3~#5(Expected 모호, 확인 로그 미정)

### G2T-72 [AC GEN2][Unified Edge Platform][Flexible Connectivity] JSON 기반 정보 Load — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] 스텝 #4의 "특정 위치"를 AGSRS-265 테스트 방법대로 바꿀 것을 제안한다: "`/edge/db` 아래 세 파일 삭제 → `/edge/devapp/files/commonfile`에 configuration.json 배치 → `sync && reboot now`". RegisterMaps.json 위치는 [확인 필요].
  - [구체화] 스텝 #5 Expected "정상적으로 data가 load되는 것이 표시된다"를 바꿀 것을 제안한다: "`journalctl -b | grep "Device created"`에 configuration protocols 항목 수만큼 `Device created: <rid> (protocol: X)`가 출력되고, `Failed to get register groups` 로그가 없어야 함"(G2T-1420 PASS 기준과 같은 로그).
  - [구체화] 스텝 #2: Data에 "[직접 test 후 로그 확인 후 수정 예정]"이 남아 있고 Expected는 "로그가 표시 된다"뿐이다. 실제 `[EL]` 오류 문구를 확정해 넣을 것을 제안한다([확인 필요]).
  - [구체화] 스텝 #3 Expected가 비어 있다. 준비 스텝이면 비워 두고, 아니면 "최신 schema 예제 파일 준비 완료"로 정리한다.
- TC에만 있는 내용 (유지 권장): 파일이 없을 때 부팅하는 예외 확인(스텝 #1~#2). SRS에 명시되지 않았으므로 SRS 반영 제안.

## AGSRS-265 [SRS][SID1007] 코드 수정 없이 구성 변경 지원 (구형, 완료)
- 연결 TC: G2T-73
- REQ 커버리지: json 수정만으로 Device/Protocol 변경 ⚠️ #1~#5(Expected 전부 빈칸, SRS 테스트 방법의 경로·확인 명령 미반영)

### G2T-73 [AC GEN2][Unified Edge Platform][Flexible Connectivity] 코드 수정 없이 구성 변경 지원 검증 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] 스텝 #1의 "새로운 Device 또는 Protocol 추가"는 대상이 정해져 있지 않다. 실물 보드에 추가로 붙일 장치가 없으면 실행할 수 없다. SRS 테스트 방법대로 "`connectionInfos`에서 QcellsSPI/CAN 중 하나를 제거한 configuration → 적용 → 다시 추가 → 적용" 순서로 대상을 구체화할 것을 제안한다.
  - [구체화] 스텝 #2 "EMS DB 삭제" → SRS 기준 "`/edge/db` 아래 세 파일 삭제", 스텝 #3 앞에 "`/edge/devapp/files/commonfile`에 수정한 configuration.json 배치 후 `sync && reboot now`" 추가를 제안한다.
  - [확인 수단] 스텝 #4 Action에 SRS 명령 `journalctl -b | grep -F '[SPIConnection]' | head -n 50`, `journalctl -b | grep -F '[CANConnection]' | head -n 50` 추가를 제안한다.
  - [구체화] 스텝 #4~#5 Expected(빈칸): "configuration에 남아 있는 프로토콜만 `Connected to` 로그가 출력되고, 제거한 프로토콜은 연결 로그가 없어야 함. 다시 추가하면 해당 프로토콜도 `Connected to` 출력"을 넣을 것을 제안한다(SRS 본문은 "Conected to"로 적혀 있어 실제 문구 [확인 필요]).
- TC에만 있는 내용 (유지 권장): "Source code 수정 없이" 검증한다는 관점(스텝 #5).

## AGSRS-305 [SRS][SID1005] System Time 관리 (구형, 완료)
- 연결 TC: G2T-100
- REQ 커버리지: NTP 동기화 설정·조회 ✅ #1~#4 / 날짜·시간 설정 ❌ / 타임존 설정 ❌ / RTC 연동 ❌ / SRS 확인 명령 `timedatectl show | grep NTP` ❌

### G2T-100 [AC GEN2][Unified Edge Platform][Host Service] System Time 관리 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [확인 수단] 스텝 #2, #4 Expected에 보조 확인을 추가할 것을 제안한다: "`timedatectl show | grep NTP` 결과 `NTP=no`(#2) / `NTP=yes`(#4)"(SRS 확인 명령).
  - [누락] 날짜·시간·타임존 설정, RTC: SRS 요구가 있지만 TC에 없다. MQTT 서비스 이름(예: set_time/set_timezone)과 RTC 확인 방법(`hwclock --show`와 비교)은 SRS에 없어 [확인 필요]. 방법이 확정되면 스텝 #4 뒤에 추가할 것을 제안한다.
  - [구체화] 스텝 #1, #3(set_ntp)에는 응답 확인이 없다. 스텝 #2처럼 `mosquitto_sub ... -C 1 &`을 붙이고 Expected "`error_code":"NONE"`"을 추가할 것을 제안한다.
- TC에만 있는 내용 (유지 권장): Disable → Enable 순서(SRS 예시는 Enable → Disable). 최종 상태가 Enable로 남으므로 TC 순서가 실험실 복원에 유리하다.

## AGSRS-306 [SRS][SID1005] 방화벽 관리 (구형, 완료)
- 연결 TC: G2T-103
- REQ 커버리지: iptables 규칙 조회 ✅ #1 / Open Ports List와 일치 ✅ #2

### G2T-103 [AC GEN2][Unified Edge Platform][Host Service] 방화벽 관리 — 판정: 양호
- 근거: SRS 테스트 절차(`iptables -L -n -v`)와 판정 기준(Open Ports List 일치)을 그대로 따른다.

## AGSRS-307 [SRS][SID1005] 악성 코드 관리 (구형, 완료)
- 연결 TC: G2T-104
- REQ 커버리지: 악성 코드 스캔 ✅ #1~#3(스크립트 T4~T6) / SRS 절차의 02:00 스케줄 실행 확인 ❌ / 조치 기능 ❌(SRS 절차에도 없음)

### G2T-104 [AC GEN2][Unified Edge Platform][Host Service] 악성 코드 관리 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [누락] 스케줄 스캔: SRS 절차는 시간을 01:58로 맞춘 뒤 02:00 chkrootkit 자동 실행 로그를 확인한다. 스텝 #4 뒤에 다음을 추가할 것을 제안한다.
    - Action: "`timedatectl set-ntp false` → `timedatectl set-time "01:58:00"` → `journalctl -f | grep -i chkrootkit` 모니터링 → 02:00 이후까지 대기 → `journalctl --since "01:55" --until "02:10" | grep -i chkrootkit`"
    - Expected: "02:00 무렵 chkrootkit 실행 로그가 출력되어야 함"(실제 로그 문구 [확인 필요])
    - 끝나면 `timedatectl set-ntp true`로 복원한다.
  - [누락] 조치 기능: SRS 요구 문장에 "스캔/조치"가 있지만 SRS 절차와 TC 모두 조치를 다루지 않는다. 조치 동작 정의가 필요하다(SRS 보강 필요 가능).
- TC에만 있는 내용 (유지 권장): 래퍼·헬퍼 권한·이스케이프 패치·INFECTED 0건 등 T1~T8 세부 점검, I1/I2 참고 항목, Exit Code 정의.
- 참고: 스크립트 `test-ewp-2599-chkrootkit.sh`를 어디서 받는지(첨부 여부) 적혀 있지 않다.

## AGSRS-304 [SRS][SID1005] LED 제어 (구형, 완료)
- 연결 TC: G2T-13, G2T-2, G2T-4
- REQ 커버리지: 밝기 제어 ✅ G2T-2 #1, G2T-13 #1 / 색상 제어 ✅ G2T-2 #2~#3 / 깜빡임 패턴·시스템 상태 연동 ⚠️ G2T-4(Expected 모호, Confluence 상세와 미대조) / SRS 절차 MQTT `set_led_control` ❌(세 TC 모두 sysfs 직접 제어)

### G2T-13 [AC GEN2][Unified Edge Platform][Host Service] LED 밝기 경계값 제어 — 판정: 양호
- 근거: 음수 입력 시 `Invalid argument`, 255 초과 시 255 고정처럼 Expected가 구체적이다. SRS 범위 밖의 경험 기반 경계값 TC이므로 유지 권장.

### G2T-2 [AC GEN2][Unified Edge Platform][Host Service] LED 제어 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [확인 수단] SRS 테스트 절차의 MQTT 경로가 없다. 스텝 #3 뒤에 다음 추가를 제안한다.
    - Action: "`mosquitto_pub -t "emsp/sys_manager/sqe_test/req/set_led_control" -m '{"tid":162,"source":"sqe_test","instance_id":0,"brightness":255}'` → 이어서 brightness 0(tid 163)"
    - Expected: "LED1이 최대 밝기로 켜졌다가 꺼져야 함. `get_led_status`(G2T-95 #4) 응답의 instance 0 brightness가 255 → 0으로 바뀌어야 함"
  - [구체화] 스텝 #1 Expected "수치별 LED 밝기가 조절 된다"에 "`cat /sys/class/leds/led1/brightness` 값이 입력값과 같아야 함"을 추가할 것을 제안한다.
  - [구체화] 스텝 #2 Expected가 비어 있다. "LED1이 Red로 표시되고 `cat /sys/class/leds/led1/multi_intensity`가 `255 0 0`"을 제안한다.
  - [구체화] Action은 "LED1 / LED2"인데 명령은 led1 경로뿐이다. LED2의 sysfs 경로를 명시할 것을 제안한다([확인 필요]).
- TC에만 있는 내용 (유지 권장): 상태별 RGB 값(Red/Green/Yellow/White/Off)과 의미.

### G2T-4 [AC GEN2][Unified Edge Platform][Host Service] LED 상태 시나리오 확인 — 판정: 확인 필요
- 보완점 (기존 스텝 유지 전제):
  - [불일치·확인 필요] 시나리오별 색상과 점멸 주기(1 Hz/10 Hz/5 Hz, 40%)는 SRS가 "Link된 Confluence Page 참조"로만 두고 있다. 이번 점검에서는 Confluence 원문을 확인하지 못해(이슈 링크에 없음) 값이 일치하는지 판단할 수 없다. Confluence 최신본과 대조해야 한다.
  - [구체화] 스텝 #2 Expected "설명"은 미완성 문구다. 다른 스텝과 같은 형식으로 "업데이트 중/성공/실패 및 USB 시 LED가 Action에 적힌 색상·점멸 패턴으로 표시되어야 함"을 넣을 것을 제안한다.
  - [구체화] Action에 각 상태를 만드는 방법이 없다(부팅 실패, OTA 실패, DHCP 실패, 디버그 모드 진입 등). 실험실에서 재현 가능한 상태부터 방법을 적을 것을 제안한다(예: 네트워크 실패 = 케이블 분리). 구체 방법은 [확인 필요].
  - [확인 수단] 육안 확인을 보조하도록 각 상태에서 `get_led_status`(G2T-95 #4) 응답의 color/delay_on_ms/delay_off_ms 기록을 제안한다.
- TC에만 있는 내용 (유지 권장): LED1(시스템)/LED2(네트워크·서비스) 역할 분리와 상태별 패턴 표.

## AGSRS-299 [SRS][SID1005] WiFi AP 관리 (구형, 완료)
- 연결 TC: G2T-2414, G2T-2660, G2T-2661, G2T-2662
- REQ 커버리지: hostapd config 설정 ❌ / hostapd service 관리 ❌ (연결 TC 4건은 모두 Wi-Fi 클라이언트(동글·SSID 접속) 시험)

### G2T-2414 [AC GEN2][Unified Edge Platform][Host Service] Wi-Fi SSID 공백 — 판정: 확인 필요
- 보완점 (기존 스텝 유지 전제):
  - [불일치·확인 필요] TC는 외부 AP에 접속(STA)하는 기능을 시험하고, SRS는 장비가 AP가 되는 hostapd 관리를 요구한다. → 근거: SRS 본문에 SSID 접속 요구가 없다. 장비에 AP 인터페이스(`uap0`, 192.168.100.1)가 따로 있다(G2T-96 #1 출력). SRS 연결이 맞는지, 또는 Wi-Fi 클라이언트 관리 SRS가 따로 필요한지 확인해야 한다(SRS 보강 필요 가능).
  - [구체화] 메뉴 경로 용어가 다르다: G2T-2414는 "Service > Network", G2T-2660은 "System > Network". 현행 Web HMI 기준으로 하나로 통일할 것을 제안한다.
- TC에만 있는 내용 (유지 권장): 공백·특수문자 SSID 유형별 접속, 트림 오류 확인(경험 기반).

### G2T-2660 [AC GEN2][Unified Edge Platform][Host Service] Wifi Dongle Router 동작 확인 — 판정: 확인 필요
- 보완점 (기존 스텝 유지 전제):
  - [불일치·확인 필요] SRS(hostapd AP 관리)와 TC(동글로 외부 SSID 접속) 범위가 다르다. G2T-2414와 같다.
  - [구체화] 스텝 #1은 준비 조건("Eth1 + Wi-Fi 동글 연결 상태")인데 Expected에 접속 결과 문구가 복사되어 있다. Expected를 비우거나 "동글 인식(Web HMI에 Wi-Fi 항목 표시)"으로 바꿀 것을 제안한다. 장비 인터페이스는 eth0으로 보인다(G2T-96 출력). "Eth1"이 맞는지 [확인 필요].
- TC에만 있는 내용 (유지 권장): 연속 공백, 앞·뒤 공백, 전각 공백 SSID 케이스. G2T-2414와 겹치지만 전각 공백은 이 TC에만 있다.

### G2T-2661 [AC GEN2][Unified Edge Platform][Host Service] Wifi 연결해제 동작 확인 — 판정: 확인 필요
- 보완점 (기존 스텝 유지 전제):
  - [불일치·확인 필요] SRS(hostapd AP 관리)와 TC(STA 연결 해제) 범위가 다르다. G2T-2414와 같다.
  - [구체화] 스텝 #3 Expected의 "아이콘이 회색 적색으로"는 색이 모호하고, 문구 "Internet"도 연결 해제 상태 표시로는 어색하다. 현행 Web HMI 화면 기준으로 확정할 것을 제안한다([확인 필요]).
- TC에만 있는 내용 (유지 권장): 해제 후 자동 Scan → 신호가 가장 강한 AP 표시.

### G2T-2662 [AC GEN2][Unified Edge Platform][Host Service] Wifi ip 할당 확인 — 판정: 확인 필요
- 보완점 (기존 스텝 유지 전제):
  - [불일치·확인 필요] SRS(hostapd AP 관리)와 TC(동글 IP 할당) 범위가 다르다. G2T-2414와 같다.
  - [구체화] Expected가 비어 있다. "Web HMI Connection Status에 Wi-Fi Connected 표시, `ifconfig wlan0`에 inet IP 주소가 할당되어야 함"을 제안한다. G2T-96 출력의 내장 무선 인터페이스는 `mlan0`이므로 동글 인터페이스 이름이 `wlan0`인지 [확인 필요].

## AGSRS-303 [SRS][SID1005] System Info 모니터링 (구형, 완료)
- 연결 TC: G2T-2416, G2T-99
- REQ 커버리지: CPU·메모리·스토리지·온도 실시간 조회 ✅ G2T-99 #1~#2 / (eMMC write health는 SRS에 없음 — G2T-2416)

### G2T-2416 [AC GEN2][Unified Edge Platform][Host Service] eMMC Health 모니터링 — 판정: 확인 필요
- 보완점 (기존 스텝 유지 전제):
  - [불일치·확인 필요] TC의 판정 기준(1시간 윈도우 274 MiB 초과 시 `excessive=true`, `WARNING storage:emmc_write_excessive`, E03201A 미발생, 60초 주기 `emmc_write_delta_mb`)은 AGSRS-303 본문에 전혀 없다. → 근거: SRS는 "CPU, 메모리/스토리지 용량, 온도 조회"만 말하고, TC는 EWP-2541 기반 신규 기능으로 보인다. SRS가 낡아 비교 기준으로 쓸 수 없다(SRS 보강 필요 가능, 또는 eMMC 전용 SRS로 연결 변경).
  - [구체화] 스텝 #3 Expected 끝의 남은 "="를 정리한다.
- TC에만 있는 내용 (유지 권장): shortterm/longterm 스크립트 절차와 수치 기준 전체. SRS 반영 제안.

### G2T-99 [AC GEN2][Unified Edge Platform][Host Service] System Info 모니터링 — 판정: 양호
- 근거: SRS 테스트 절차(`get_system_info`, `top -bn1 | head -5`)를 그대로 따르고, Expected 예시에 CPU·메모리·스토리지·온도 필드가 모두 있다.

## AGSRS-301 [SRS][SID1005] LTE Modem 관리 (구형, 완료)
- 연결 TC: G2T-2417
- REQ 커버리지: AT 명령으로 SN·신호 세기 조회 ❌ / 상태 모니터링 ❌ / 상태에 따른 조치 ⚠️ #2(Cellular 비활성 시 복구 생략만 확인)

### G2T-2417 [AC GEN2][Unified Edge Platform][Host Service] Cellular 비활성화시 wwan0 오복구 방지 기능 / USB OC 자동 복구 기능 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [누락] TC 제목에 "USB OC 자동 복구 기능"이 있지만 이를 확인하는 스텝이 없다. 스텝 #2 뒤에 추가해야 하며, 재현·확인 방법은 SRS에 없어 [확인 필요].
  - [누락] SN·신호 세기 조회/모니터링: SRS 첫 요구 문장이다. "Web HMI > Service > Network > Cellular 정보에서 모뎀 SN, 신호 세기 표시 확인" 같은 스텝 추가를 제안한다. 화면 항목과 AT 명령 경로는 [확인 필요].
  - [확인 수단] 스텝 #2에 로그 확인 명령이 없다. "`journalctl -f | grep -i wwan0`"을 Action에 추가할 것을 제안한다.
- TC에만 있는 내용 (유지 권장): Cellular 비활성화 시 `wwan0 recovery skipped (cellular data disabled)` 1회 출력(오복구 방지). SRS 반영 제안.
- 참고: 끝나면 Cellular를 다시 활성화하는 복원 스텝이 없다.

## AGSRS-347 [SRS][SID1005] Safe Reboot (구형, 완료)
- 연결 TC: G2T-91
- REQ 커버리지: Safe·Graceful Host Reboot ✅ #1~#6 (SRS 절차 6단계와 동일)

### G2T-91 [AC GEN2][Unified Edge Platform][Host Service] Safe Reboot — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] 스텝 #5 Expected가 비어 있다. "uptime이 스텝 #1보다 작게(재부팅 직후 값) 표시되고 date는 스텝 #1 이후 시각이어야 함"을 제안한다.
  - [구체화] 스텝 #3~#4 Expected가 비어 있다. "ping 응답이 끊겼다가(재부팅 진행) 다시 응답해야 함"을 제안한다.
  - [구체화] IP `192.168.22.19`가 고정되어 있다. `<DUT_IP>`로 둘 것을 제안한다(SRS 예시를 그대로 옮긴 값).

## AGSRS-293 [SRS][SID1005] HW 별 Configuration 지원 (구형, 완료)
- 연결 TC: G2T-92
- REQ 커버리지: HW Configuration 정보 조회 ✅ #1~#2 (SRS 절차와 동일) / "Dynamic하게 동작" ⚠️ 정보 조회만 확인(SRS 절차도 같은 범위)

### G2T-92 [AC GEN2][Unified Edge Platform][Host Service] HW 별 Configuration 지원 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] 스텝 #1과 #2의 Expected 예시가 서로 다른 빌드 값이다(#1 `BUILD_DATE 2025/12/23`, `X021223`, `DEBUG` / #2 `2025/11/05`, `X011105`, `Debug` — #2는 SRS 예시를 그대로 옮김). 스텝 #2 Expected를 "응답의 ID/NAME/VERSION/BUILD_MODEL/BUILD_TYPE/BUILD_DATE/BUILD_VERSION이 스텝 #1 `/etc/os-release` 값과 같고, `is_valid: true`, `status: success`"처럼 비교 기준으로 바꿀 것을 제안한다. BUILD_TYPE 대소문자(DEBUG/Debug)를 그대로 비교하는지는 [확인 필요].
- 참고: SRS 예시 응답(`tid/status/data` 형식)은 다른 TC에서 확인되는 실제 응답(`error_code/payload`)과 형식이 다르다. SRS 예시 갱신이 필요할 수 있다.

## AGSRS-294 [SRS][SID1005] Host Command 지원 (구형, 완료)
- 연결 TC: G2T-93
- REQ 커버리지: command_sh 실행 ✅ #1~#3 / command_hal 실행 ✅ #4~#5

### G2T-93 [AC GEN2][Unified Edge Platform][Host Service] Host Command 지원 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] 스텝 #1~#3 Expected "정상적으로 출력 되어야 함"에 SRS 예상 응답 기준을 반영할 것을 제안한다: "응답 `status: success`, `exit_code: 0`, `message`에 해당 명령 출력(timedatectl 정보 / os-release 내용 / hwclock 시각) 포함". 실제 응답은 `error_code/payload` 형식일 수 있어 필드 위치는 [확인 필요].
  - [구체화] 스텝 #4 Expected "(온도, Memory Usage)"를 SRS 예상 응답에 맞춰 CPU 사용률·메모리·스토리지·온도로 넓힐 것을 제안한다.
  - [불일치·확인 필요] 스텝 #5 Expected는 "온도, Memory Usage"인데 명령 `df -h /edge/log`는 스토리지 사용률이다. Expected를 "thermal_zone0 값이 #4 응답 temperature와 같고(예: 44000 ↔ 44000.0), `df` Use%가 #4 storage_usage와 근사"로 바꿀 것을 제안한다.
- 참고: SRS 예상 응답 형식(평탄한 `cpu_usage`, `temperature: 42.5`)은 실제 응답(G2T-95/G2T-99 예시: `temperature` 배열, 밀리도 단위)과 다르다. SRS 보강 필요 가능.

## AGSRS-295 [SRS][SID1005] Host Agent Event Logging (구형, 완료)
- 연결 TC: G2T-94
- REQ 커버리지: from·event time·command·output·result 로깅 ⚠️ #2(화이트리스트 명령 로그 항목 미확인) / 차단 명령 로깅 ✅ #4

### G2T-94 [AC GEN2][Unified Edge Platform][Host Service]  Host Agent Event Logging — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [확인 수단] 스텝 #2 Action에 SRS 명령 `journalctl -u host-agent -n 20 --no-pager | grep -A2 -B2 'hwclock'`을 쓸 것을 제안한다(현재는 grep이 없음).
  - [구체화] 스텝 #2 Expected "에러로그 안나오면 PASS"를 SRS 요구에 맞게 바꿀 것을 제안한다: "`hwclock --show` 실행 로그에 요청자(from: sqe_test), 실행 시각, command, output(시각 문자열), result(성공/exit code)가 기록되어야 함". 실제 로그 문구는 [확인 필요].
- TC에만 있는 내용 (유지 권장): 차단 명령의 구체 로그 `[W][HA] Command NOT in whitelist, blocking: ...`, `[E][HA] Shell command blocked by whitelist: ...`.

## AGSRS-296 [SRS][SID1005] Host Agent 와의 연동 (구형, 완료)
- 연결 TC: G2T-95
- REQ 커버리지: UDS 연동·재시작 후 재연결 ✅ #1~#3 / HW Configuration 지원 항목 Report ✅ #1(`has_storage`, `has_temperature`), #4(`is_available`) / CMD_HAL ✅ #1, #4 / CMD_SH ⚠️ 이 TC에는 없음(G2T-93에서 확인)

### G2T-95 [AC GEN2][Unified Edge Platform][Host Service] Host Agent와의 연동 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] 스텝 #3 Expected 예시가 중간에 잘려 있다(`"memory_usage` 에서 끝남). "`error_code: NONE`, `is_valid: true`, `timestamp`가 스텝 #1 이후 값"으로 판정 기준을 적을 것을 제안한다.
  - [구체화] 스텝 #5 Expected를 고정 숫자 나열 대신 "스텝 #4 응답의 instance 0/1 brightness가 해당 sysfs LED brightness 값과 같아야 함"처럼 비교 기준으로 바꿀 것을 제안한다.
  - [누락] CMD_SH: SRS 문장 "CMD_HAL과 CMD_SH 형태의 명령 전달"에서 CMD_SH는 이 TC에 없다. G2T-93 #1(`cmd_host`)이 다루므로 추가는 선택 사항이다. 필요하면 스텝 #3 뒤에 "재시작 후 `cmd_host` `hwclock --show` 요청 → `status: success`"를 추가할 것을 제안한다.

## AGSRS-297 [SRS][SID1005] Host Network Interface 관리 (구형, 완료)
- 연결 TC: G2T-96
- REQ 커버리지: 설정 정보 조회 ✅ #1 / 설정 변경 ✅ #3~#4 / 현재 상태 조회 ✅ #1~#2 / systemctl 네트워크 서비스 제어 ✅ #5(restart) / Internet 연결 상태(DNS) 확인 ⚠️ 이 TC에는 없음(G2T-97에서 확인)

### G2T-96 [AC GEN2][Unified Edge Platform][Host Service] Host Network Interface 관리 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] 스텝 #2 Expected "네트워크가 바로 확인 된다"를 "`ip -j addr show`의 interface별 IP·MAC·up 상태가 스텝 #1 응답과 같아야 함"으로 바꿀 것을 제안한다.
  - [구체화] 스텝 #4 Expected는 여러 network 파일의 grep 결과를 그대로 붙여 둔 것이다. "eth0 network 파일에 `DHCP=ipv4`가 있어야 함"으로 판정 대상을 좁힐 것을 제안한다. eth0 파일명은 [확인 필요].
  - [구체화] 스텝 #1 Expected 예시의 IP·MAC은 특정 장비 값이다. "eth0 `is_up: true`와 IP 존재, `error_code: NONE`"으로 판정 기준을 적을 것을 제안한다.
- 참고: 시험 전에 eth0이 고정 IP였다면 스텝 #3이 설정을 바꾸게 되는데 원복 스텝이 없다. 스텝 #5(네트워크 재시작)는 SSH 세션이 끊길 수 있다.

## AGSRS-298 [SRS][SID1005] Internet 연결 관리 (구형, 완료)
- 연결 TC: G2T-97
- REQ 커버리지: 인터넷 연결 상태 조회 ✅ #1 / 주기적 점검 ⚠️ 미확인 / FallBack에 의한 우선순위 자동 조정 ❌(SRS에 폴백 테스트 절차가 있음)

### G2T-97 [AC GEN2][Unified Edge Platform][Host Service] Internet 연결 관리 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [누락] FallBack: SRS 폴백 절차대로 스텝 #1 뒤에 다음을 추가할 것을 제안한다.
    - 준비: eth0 외에 Wi-Fi 또는 LTE 인터넷 연결
    - Action: "`ip route show`(기본 경로 기록) → `ip link set eth0 down` → `sleep 60` → `ip route show` → `ip link set eth0 up`"
    - Expected: "eth0 down 후 60초 안에 기본 경로가 다른 인터페이스로 바뀌고, `get_internet_status`에서 `is_internet_connected: true`가 유지되어야 함. eth0 up 후 원래 우선순위로 복귀"(복귀 동작은 [확인 필요])
    - 주의: eth0으로 SSH 중이면 세션이 끊기므로 다른 경로(콘솔·Wi-Fi)로 접속해 실행한다.
  - [누락] 주기적 점검: 스텝 #1을 일정 시간 뒤 한 번 더 실행해 "`last_check_time`·`success_count`가 늘어나야 함"을 확인하는 스텝 추가를 제안한다. 점검 주기 값은 [확인 필요].

## AGSRS-302 [SRS][SID1005] EEPROM Nameplate 관리 (구형, 완료)
- 연결 TC: G2T-98
- REQ 커버리지: Nameplate 읽기 ✅ #1, #3 / 업데이트 ✅ #2~#3

### G2T-98 [AC GEN2][Unified Edge Platform][Host Service] EEPROM Nameplate 관리 — 판정: 양호
- 근거: 읽기 → 쓰기(`error_code NONE`, `status success`) → 다시 읽어 변경 값 확인까지 구체적으로 검증한다. 참고로 실물 장비 EEPROM의 production_date를 바꾸므로 원래 값으로 되돌리는 스텝을 끝에 추가하는 것을 권장한다.

## AGSRS-332 [SRS][SID1010] MQTT 연결 관리 (구형, 완료)
- 연결 TC: G2T-20
- REQ 커버리지: MQTT Broker 자동 재연결 ⚠️ #5(Expected 모호, 확인 수단 없음)

### G2T-20 [AC GEN2][Unified Edge Platform][Local Communication] MQTT 연결 관리 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [불일치·확인 필요] 스텝 #1·#2는 mosquitto PID를 kill하는데, 스텝 #4 Data는 `systemctl start docker`로 되어 있다. mosquitto 재시작 명령(`systemctl start mosquitto` 등)이 맞는지, mosquitto가 docker 안에서 도는지 [확인 필요].
  - [구체화] 스텝 #3 "MQTT error 메시지 확인"에 명령과 Expected가 없다. G2T-25 #2와 같은 `journalctl -f` / "`[W][DM] MQTT client not connected. Cannot publish_request`"를 넣을 것을 제안한다.
  - [구체화] 스텝 #5 Expected "Broker 재연결 된다"를 "재시작 후 앱이 수동 조치 없이 재연결되어 `mosquitto_sub -h 127.0.0.1 -v -t 'emsp/device_manager/energy_link/noti/device_cycle_data' -W 10`에 데이터가 다시 수신되고, `MQTT client not connected` 로그가 멈춰야 함"으로 바꿀 것을 제안한다(재연결 로그 문구는 [확인 필요]).
  - [구체화] 스텝 #1 Action "systemctl status"에 대상 서비스 이름이 없다. `systemctl status mosquitto`로 명시할 것을 제안한다([확인 필요]).

## AGSRS-334 [SRS][SID1010] MQTT Disconnect 처리 (구형, 완료)
- 연결 TC: G2T-25
- REQ 커버리지: MQTT Disconnect 시 에러 처리 ✅ #2

### G2T-25 [AC GEN2][Unified Edge Platform][Local Communication] MQTT Disconnect 처리 — 판정: 양호
- 근거: broker 종료 시 `[W][DM] MQTT client not connected. Cannot publish_request` 로그를 구체적으로 확인한다. 참고로 끝나면 mosquitto 복구 스텝(G2T-20 #4)을 함께 두면 장비 상태가 원복된다.

## AGSRS-318 [SRS][SID1002] Logging (구형, 완료)
- 연결 TC: G2T-32
- REQ 커버리지: 24시간마다 로그 저장 ⚠️ #1(Expected·확인 방법 없음) / 부팅 시작·저장 시간 기준 파일명 ⚠️ #2(Expected 없음) / 파일명에 시작 시간 표시 ⚠️ #3(확인 경로 없음) / 요청 시 현재 로그 파일 출력 ⚠️ #4(요청 방법 없음)

### G2T-32 [AC GEN2][Unified Edge Platform][System Log] Logging — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [확인 수단] 모든 스텝이 요구 문장과 개발 메모만 있고 확인 명령이 없다. TC 메모의 "부팅 시에도 저장"을 활용해 스텝 #1 Action에 "장비 재부팅 → 로그 저장 디렉터리에서 `ls -l <로그 저장 경로>`"를 추가할 것을 제안한다. 저장 경로는 [확인 필요].
  - [구체화] 스텝 #1~#2 Expected(빈칸): "`systemlog_{시작시간}_{종료시간}.log.xz` 형식 파일이 생성되고, 시작시간은 이전 부팅(또는 이전 저장) 시각, 종료시간은 저장 시각과 같아야 함"을 제안한다.
  - [구체화] 스텝 #4: "Engineer page의 Journal 요청 실행 → 생성된 파일 다운로드/확인" / Expected "요청 시점까지의 journal(`journalctl -o cat` 형식) 내용이 파일에 들어 있어야 함"처럼 요청 방법을 명시할 것을 제안한다. 메뉴 경로는 [확인 필요].
- TC에만 있는 내용 (유지 권장): journal만 저장, xz 압축, 30일 보관, Blob 업로드 성공 시 삭제, 파일명 규칙. SRS에는 없으므로 SRS 반영 제안.

## AGSRS-319 [SRS][SID1002] Rotation (구형, 완료)
- 연결 TC: G2T-33
- REQ 커버리지: 24시간마다 저장 후 남은 로그 초기화 ⚠️ #1 / 로그 파일 압축 ⚠️ #2 / 지정 기간 지난 로그 삭제 ⚠️ #3 (세 스텝 모두 요구 문장 그대로, Expected·확인 방법 없음)

### G2T-33 [AC GEN2][Unified Edge Platform][System Log] Rotation — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] 스텝 #1 Expected(빈칸): "저장(부팅 시 또는 24시간 경과) 후 journal이 rotate/vacuum되어 저장 이전 로그가 현재 journal에서 정리되어야 함"을 제안한다. 확인 명령(예: `journalctl --list-boots`, `journalctl --disk-usage`)은 SRS에 없어 [확인 필요].
  - [구체화] 스텝 #2 Expected(빈칸): "저장된 파일 확장자가 `.xz`이고 `xz -t <파일>`이 오류 없이 끝나야 함"을 제안한다(장비에 `xz`가 있는지 [확인 필요]).
  - [구체화] 스텝 #3 Expected(빈칸): "Blob 업로드에 성공한 파일은 로컬에서 삭제되어야 함"을 제안한다. 30일 초과 삭제는 실시간 검증이 어려우므로 재현 방법(시간 변경 등)을 [확인 필요]로 둔다.
- TC에만 있는 내용 (유지 권장): 삭제 조건(Blob 업로드 성공 또는 30일 초과)과 xz 압축 용도. SRS의 "외부 설정한 지정 기간"이 30일인지 SRS 반영 제안.

## AGSRS-320 [SRS][SID1002] Cloud Upload (구형, 완료)
- 연결 TC: G2T-40
- REQ 커버리지: 업로드 디렉터리 생성 ✅ #1 / Azure Blob 업로드 ⚠️ #2(Data "실제 테스트 진행 후 보완 예정", 확인 수단 없음)

### G2T-40 [AC GEN2][Unified Edge Platform][System Log] Cloud Upload — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] 스텝 #1 Action에 toupload 디렉터리의 전체 경로와 "Log Upload 시도" 방법(재부팅/수동 트리거)을 명시할 것을 제안한다([확인 필요]).
  - [확인 수단] 스텝 #2: "업로드 전 toupload 안의 파일명 기록 → 업로드 후 같은 파일이 toupload에서 삭제됨"을 장비 쪽 보조 확인으로 추가할 것을 제안한다(G2T-32/33 메모의 "업로드 성공 시 삭제" 근거). Azure Blob 쪽 확인 방법(Storage 컨테이너 경로)은 [확인 필요].
  - [구체화] 스텝 #2 Data의 "실제 테스트 진행 후 보완 예정"을 정리한다.
