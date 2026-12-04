# 09-cmc-energy-control 점검 결과
- TC 29건 / SRS 28개 / 양호 1 · 보완 권장 24 · 확인 필요 4
- 그룹 요약:
  - **CMC 구형 SRS TC는 대부분 1스텝이다** (PCS/BMS Protection 해제, IRD Clear, 재부팅, 운영 모드 변경). 대상: G2T-1458, 1459, 1460, 1952, 367.
    - Expected가 SRS 문장을 반복하거나 "Release되어야 함" 수준이다.
    - Data에 "실제 테스트 후 보완 예정"이 남아 있다.
    - 명령 전송 경로, 결과 확인 위치, 사전 조건(Fault를 만드는 방법)을 구체화해야 한다.
  - **본문이 비었거나 구형인 SRS는 개발 답변 코멘트(Haseok Seong, HubStub 기준)가 사실상 판정 기준이다.** 대상: AGSRS-477, 496, 72, 476, 550.
    - 코멘트를 그대로 반영한 TC(G2T-1958, G2T-1969)는 충실하다.
    - G2T-1964는 Device Info가 아니라 Setting 동기화 기준으로 쓰여 있다.
    - 코멘트 내용을 SRS 본문에 옮기는 SRS 보강이 필요해 보인다.
  - **TC는 Fleet·모바일 UI 경로로, SRS는 HubStub·Direct Method 절차로 쓰여 있다.** 대상: 원격 접속(AGSRS-75/79), Engineer 제어(AGSRS-74), Timezone(AGSRS-92).
    - 그래서 SRS 절차에 있는 세션 연장·만료·오류 응답, 잘못된 요청(code 400), 같은 값 재전송, 재부팅 유지 시험이 빠져 있다.
  - **Energy Control 신규 SRS(SID06xx) TC는 REQ 커버리지가 높다.** 반복되는 누락은 아래 네 가지다.
    - "로그를 남겨야 한다" REQ의 로그 문구
    - DB 확인 명령
    - "같은 값이면 다시 보내지 않음"·"종료 후 60초/2초 안에 복귀" 같은 부정·시간 기준
    - 정의된 운전 방식·mode 중 일부(TOU 6, VPP mode별)
  - **실행 관련 참고:**
    - `sqlite3`를 `docker exec` 없이 쓴 스텝이 있다(G2T-2721).
    - 구독 명령에 둥근 따옴표가 섞여 있다(G2T-2816 #1).
    - 평문 비밀번호가 기재돼 있다(G2T-2390).

## AGSRS-477 [SRS][SID0405] Device Info 서버 동기화 (구형·본문 비어 있음, 완료)
- 연결 TC: G2T-1964
- 비교 기준: SRS 본문(description)이 비어 있다. 개발 답변 코멘트(Haseok Seong, 2026-09-14)의 PASS 기준으로 비교했다. 코멘트 내용을 본문으로 옮기는 SRS 보강이 필요할 수 있다.
- REQ 커버리지 (코멘트 기준):
  - IoT Hub 연결(재부팅·재연결) 시 Device Info 전체를 서버로 전송(`IoT Hub connected; triggering full D2C sync` → `[PointInfoManager] SyncPointInfoRequest, points count: N`): ❌
  - 이후 device_info 값이 바뀌면 바뀐 항목만 전송: ❌
  - 서버의 Device Info 조회(RetrievalPointInfoRequest → `RetrievalPointInfoSuccessResponse sent`): ❌

### G2T-1964 [AC GEN2][CMC][Device Information Synchronization With Server] Device Info 서버 동기화 — 판정: 확인 필요
- 보완점 (기존 스텝 유지 전제):
  - [불일치·확인 필요] TC와 SRS 코멘트가 서로 다른 기능을 확인한다.
    - TC: Fleet 설정 변경 후 `UpdatePointSettingSuccessResponse`, `PointSettingManager] UpdatePointSettingRequest: applied N update(s)`를 확인한다. 이는 서버 → EMS **설정** 전달이다.
    - SRS(코멘트): EMS → 서버 **Device Info** 동기화(`PointInfoManager`)를 확인해야 한다.
    - 근거: TC Expected 문구가 AGSRS-476(서버를 통한 Setting 동작 처리) 코멘트의 "서버 → EMS 설정 변경" PASS 기준과 같다. Setting 기준으로 작성된 것으로 보이므로 작성자 확인이 필요하다.
  - [누락] 전체 동기화: 스텝 #1 뒤에 아래 스텝을 추가한다.
    - Action 초안: "dev 서버에 등록된 보드 재부팅(IoT Hub 재연결) > CB 로그 및 HubStub 수신 값 확인"
    - Expected 초안: "`IoT Hub connected; triggering full D2C sync` 이후 `[PointInfoManager] SyncPointInfoRequest, points count: N` 출력, HubStub에서 받은 값(Serial Number, 버전 등)이 EMS 값과 일치 해야 함"
  - [누락] 서버 조회
    - Action 초안: "HubStub > RetrievalPointInfoRequest 전송 > CB 로그 확인"
    - Expected 초안: "`[PointInfoManager] RetrievalPointInfoSuccessResponse sent, points count: N` 출력, 받은 값이 EMS 값과 일치 해야 함"
  - [누락] 변경분 전송
    - Action 초안: "device_info 값 변경 > HubStub 수신 확인"
    - Expected 초안: "바뀐 항목만 SyncPointInfoRequest로 전송 되어야 함"
    - device_info 값을 바꾸는 방법은 [확인 필요]이다.
- TC에만 있는 내용 (유지 권장): Fleet 설정 변경 → EMS 반영 로그 확인(#1). 설정 동기화 검증으로는 유효하므로 유지한다. 같은 확인이 G2T-1953 #2와 겹친다(참고).

## AGSRS-501 [SRS][SID1003] Telemetry feature for Azure (구형·REQ ID 없음, 요구사항 상세·TC 작성 정보 있음, 완료)
- 연결 TC: G2T-1965
- REQ 커버리지 (요구사항 상세 기준):
  - metric별 주기(기본 약 60초)로 ReportCommonTelemetry 전송: ✅ G2T-1965 #1
  - 본문에 sendTimestamp(UTC)·siteId 포함: ✅ #1
  - siteId가 없거나 빈 값이면 전송·보관하지 않음: ✅ #3
  - IoT Hub 연결이 끊긴 동안 영속 큐(`/edge/db/iothub_messages.db`)에 보관하고 복구 후 순서대로 전송: ❌
  - 보관 메시지는 재부팅 후에도 유지돼 전송: ❌
  - 서버 수신 확인을 받은 메시지만 큐에서 삭제: △ #2 (큐 0 또는 1로 간접 확인)
  - 큐 최대 196,000건, 넘치면 가장 오래된 것부터 삭제: ❌ (SRS에 시험 절차가 없어 제안하지 않음)

### G2T-1965 [AC GEN2][CMC][Periodic Telemetry Data Upload to Server] Telemetry feature for Azure — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [누락] 연결이 끊긴 동안 보관하고 복구 후 전송: 스텝 #2 뒤에 SRS "2. 연결이 끊긴 동안 보관하고 복구 후 전송" 절차를 추가한다.
    - Action 초안: "SSH > 자동 해제 안전장치 설정 후 IoT Hub 포트(8883) 차단 > 차단 후 15분 동안 2분마다 #2 명령으로 큐 건수 조회 > 차단 해제"
      - 안전장치: `nohup sh -c "sleep 1200; iptables -D OUTPUT -p tcp --dport 8883 -j DROP" >/dev/null 2>&1 &`
      - 차단: `iptables -I OUTPUT -p tcp --dport 8883 -j DROP`
      - 해제: `iptables -D OUTPUT -p tcp --dport 8883 -j DROP`
    - Expected 초안: "연결이 끊긴 뒤(차단 후 4~7분) 큐 건수가 1분에 약 1건씩 늘어나야 함. 차단 해제 후 차단 기간의 ReportCommonTelemetry가 연달아 수신되고 sendTimestamp가 약 60초 간격으로 빠짐없이 이어져야 하며, 큐 건수가 0 또는 1로 돌아와야 함"
  - [누락] 재부팅 후 보관분 전송
    - Action 초안: "위 차단 상태에서 큐가 5건 넘게 쌓이면 `reboot` (iptables 규칙은 재부팅 시 사라짐)"
    - Expected 초안: "부팅 후 연결되면 재부팅 전 시각의 sendTimestamp를 가진 메시지가 수신되고, 큐 건수가 0 또는 1로 돌아와야 함"
  - [구체화] 스텝 #1 Expected에 SRS PASS/FAIL 기준을 추가한다.
    - sendTimestamp는 Z로 끝나는 UTC이고 연속 메시지 간격이 약 60초다.
    - 2분 넘게 수신이 없거나 siteId가 비어 있으면 FAIL이다.
  - [확인 수단] 스텝 #1: 보조 확인으로 HubStub(dev) D2C 수신 화면을 추가한다. SRS 로그 명령 `journalctl -u docker-loader -f | grep --line-buffered -e "ReportCommonTelemetry" -e "siteId"`를 병기한다.
  - [확인 수단] 스텝 #3: SRS 방식은 HubStub C2D `UpdateContextRequest` body `{"siteId": ""}`로 siteId를 비운 뒤 3분 관찰하고 원래 값으로 원복하는 것이다. 이를 보조 시험으로 추가할 수 있다.
    - Expected 초안: "비운 동안 `siteId not set, skipping ReportCommonTelemetry` 약 60초마다 출력, 큐 건수 증가 없음. 원복 시 `UpdateContextRequest: siteId set to` 출력 후 전송 재개, 비운 동안의 텔레메트리는 나중에도 전송되지 않아야 함"
- TC에만 있는 내용 (유지 권장):
  - IoT Hub에 등록되지 않은 보드로 siteId 없음 재현(#3). SRS 반영을 제안한다.
  - Azure Connector Log Level Debug 설정과 D2C 로그 예시(#1)

## AGSRS-496 [SRS][SID0401] 서버 간 Configuration & RegisterMap 송/수신 처리 (구형·본문 비어 있음, 완료)
- 연결 TC: G2T-1455
- 비교 기준: SRS 본문이 비어 있다. 개발 답변 코멘트(Haseok Seong, 2026-02-25)로 비교했다. SRS 보강이 필요할 수 있다.
- REQ 커버리지 (코멘트 기준):
  - Configuration을 보내고 같은 correlationId로 성공 응답 수신: ✅ G2T-1455 #1
  - RegisterMap을 보내고 같은 correlationId로 성공 응답 수신: ✅ #2
  - Error 응답 시 `Configuration sync failed for correlationId:` / `Register map sync failed for correlationId:` 로그: ❌

### G2T-1455 [AC GEN2][CMC][Setting From Cloud] 서버 간 Configuration & RegisterMap 송/수신 처리 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] #1·#2 Action: Configuration/RegisterMap 전송이 언제 일어나는지(트리거) 적어야 한다. SRS·코멘트에 없으므로 [확인 필요]이다. Data의 "실제 테스트 진행 후 보완 예정"도 정리해야 한다.
  - [구체화] #1·#2 Expected에 "전송 로그와 응답 로그의 correlationId가 같아야 함"을 명시한다. 코멘트 기준은 "A를 보내고 A에 대해 응답을 받는지 확인"이다.
  - [누락] 오류 응답: 서버 오류 응답을 유발하는 방법이 확인되면 아래 스텝을 추가한다. 유발 방법은 [확인 필요]이다.
    - Expected 초안: "`Configuration sync failed for correlationId: A` / `Register map sync failed for correlationId: B` 출력"
- TC에만 있는 내용 (유지 권장): 없음

## AGSRS-77 [SRS][SID0401] PCS Protection 해제 명령 수신 및 실행 (구형, 완료)
- 연결 TC: G2T-1458
- REQ 커버리지 (요구 문장 기준):
  - 서버로부터 PCS protection 해제 명령 수신·실행: ✅ G2T-1458 #1. 비고의 `set_release_pcs1_protection` / `set_release_pcs2_protection` 구분은 없다.

### G2T-1458 [AC GEN2][CMC][Site Control From Cloud] PCS Protection 해제 명령 수신 및 실행 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] #1 Action: SRS 비고의 두 명령(`set_release_pcs1_protection`, `set_release_pcs2_protection`)을 PCS1/PCS2 각각 Protection 발생 상태에서 보내도록 나눈다.
  - [구체화] #1 Expected "Release되어야 함"에 확인 위치를 명시한다. 예: 명령 응답 수신, Web HMI·Fleet의 해당 PCS Protection(Fault) 해제, PCS 운전 재개. SRS에 수용 기준이 없으므로 화면·로그 문구는 [확인 필요]이다.
  - [구체화] 사전 조건 "PCS 에러 발생 상태"를 만드는 방법은 [확인 필요]이다. Data의 "실제 테스트 후 보완 예정"도 정리해야 한다.
  - [확인 수단] AGSRS-455 코멘트(2026-08-06)에 "Fleet에 해당 기능이 없으면 dev 서버 등록 후 HubStub으로 시험"이라는 답변이 있다. Cloud 웹에 PCS Protection 해제 메뉴가 있는지 확인하고, 없으면 HubStub 경로를 병기한다.
  - SRS 보강 필요 가능: 구형이고 수용 기준·확인 수단이 없다.
- TC에만 있는 내용 (유지 권장): 없음

## AGSRS-76 [SRS][SID0401] BMS Protection 해제 명령 수신 및 실행 (구형, 완료)
- 연결 TC: G2T-1459
- REQ 커버리지 (요구 문장 기준):
  - 서버로부터 BMS protection 해제 명령 수신·실행: ✅ G2T-1459 #1. 비고의 "BPU Fault Release로 이름 변경"이 TC에 반영돼 있다.

### G2T-1459 [AC GEN2][CMC][Site Control From Cloud] BMS Protection 해제 명령 수신 및 실행 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] #1 Expected "BPU Fault가 Release되어야 함"에 확인 위치를 명시한다. 예: 명령 응답, Web HMI·Fleet의 BPU Fault 해제, 배터리 운전 재개. SRS에 수용 기준이 없으므로 [확인 필요]이다.
  - [구체화] 사전 조건 "BMS 에러 발생 상태"를 만드는 방법은 [확인 필요]이다. Data의 "실제 테스트 후 보완 예정"도 정리해야 한다.
  - [확인 수단] G2T-1458과 같다. Cloud 웹에 BPU Fault Release 메뉴가 있는지 확인하고, 없으면 HubStub 경로를 병기한다.
  - SRS 보강 필요 가능: 제목·내용은 여전히 "BMS protection"이고 비고에만 이름 변경이 있다.
- TC에만 있는 내용 (유지 권장): 없음

## AGSRS-455 [SRS][SID0401] IRD Clear 명령 수신 및 실행 (구형, 완료)
- 연결 TC: G2T-1460
- REQ 커버리지 (요구 문장 기준):
  - 서버로부터 IRD Clear(`set_release_mi_fault`) 수신·실행해 MI "Ground Fault Detected" 해제: ✅ G2T-1460 #1 (전송 경로는 확인 필요)

### G2T-1460 [AC GEN2][CMC][Site Control From Cloud]  IRD Clear 명령 수신 및 실행 — 판정: 확인 필요
- 보완점 (기존 스텝 유지 전제):
  - [불일치·확인 필요] TC 전송 경로와 SRS 코멘트가 다르다.
    - TC: "Cloud 웹 > set_release_mi_fault 명령 전송"
    - SRS 코멘트: 정한슬(2026-08-05)이 "Fleet에서 해당 명령을 전송하는 기능이 없습니다"라고 했고, Haseok Seong(2026-08-06)이 "dev 서버에 등록 후 hubstub을 이용해 테스트"하라고 답했다.
    - 근거: 코멘트가 실행 가능한 경로에 대한 최신 답변이다. TC 경로로 실행할 수 있는지 확인이 필요하다.
  - [구체화] HubStub 경로 스텝을 제안한다.
    - Action 초안: "dev 서버에 장비 등록 > HubStub에서 `set_release_mi_fault` 전송"
    - HubStub 메시지 종류(UpdatePointControlRequest의 pointRid 등)는 [확인 필요]이다.
  - [구체화] Expected "MI Groud Fault가 Clear 되어야 함"에 해제를 확인할 화면·로그를 명시한다. 사전 조건(Ground Fault 발생 방법)도 적는다. 둘 다 [확인 필요]이다.
- TC에만 있는 내용 (유지 권장): 없음

## AGSRS-78 [SRS][SID0401] 서버 재부팅 명령 수신 후 안전 종료 및 재시작 (구형, 완료)
- 연결 TC: G2T-1952
- REQ 커버리지 (요구 문장 기준):
  - 서버 재부팅 명령 수신 → 현재 작업 상태를 안전하게 종료한 뒤 재부팅: ✅ G2T-1952 #1 (Expected 모호)

### G2T-1952 [AC GEN2][CMC][Site Control From Cloud] 서버 재부팅 명령 수신 후 안전 종료 및 재시작 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] #1 Expected "정상적으로 재부팅"에 부팅 후 확인 항목을 넣는다. 예: IoT Hub 재연결(Fleet 온라인 복귀), Web HMI 접속, 재부팅 전 설정 유지. SRS에 수용 기준이 없으므로 [확인 필요]이다.
  - [확인 수단] "안전 종료" 확인: 부팅 후 이전 부팅 로그(`journalctl -b -1 --no-pager`)에서 Application이 정상 종료된 뒤 재부팅했는지 확인하는 스텝을 제안한다. 확인할 로그 문구는 [확인 필요]이다.
  - Data의 "실제 테스트 후 보완 예정"을 정리해야 한다.
- TC에만 있는 내용 (유지 권장): 없음

## AGSRS-476 [SRS][SID0402] 서버를 통한 Setting 동작 처리 (구형, 완료)
- 연결 TC: G2T-1953
- 비교 기준: 본문은 양방향 동기화 원칙만 있다. 개발 답변 코멘트(Haseok Seong, 2026-09-14)의 PASS 기준을 함께 봤다.
- REQ 커버리지:
  - EMS → 서버 설정 동기화: ✅ G2T-1953 #1
  - 서버 → EMS 설정 동기화: ✅ #2
  - 서버의 설정 조회(RetrievalPointSettingRequest): ❌ (코멘트)
  - 잘못된 요청 시 UpdatePointSettingErrorResponse: ❌ (코멘트)
  - 설정 항목을 명세 문서 기준으로 관리: 시험 대상 아님

### G2T-1953 [AC GEN2][CMC][Setting from Cloud] 서버를 통한 Setting 동작 처리 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] #1 Expected: "CB 로그 `[PointSettingManager] SyncPointSettingRequest, points count: N` 출력, 서버에서 변경된 값 수신"을 추가한다.
  - [구체화] #2 Expected: "CB 로그 `[PointSettingManager] UpdatePointSettingRequest: applied N update(s)` 출력, `UpdatePointSettingSuccessResponse` 수신"을 추가한다.
  - [누락] 서버 조회: #2 뒤에 아래 스텝을 추가한다.
    - Action 초안: "HubStub > RetrievalPointSettingRequest 전송 > CB 로그 확인"
    - Expected 초안: "`[PointSettingManager] RetrievalPointSettingSuccessResponse sent, points count: N` 출력, 받은 값이 Web HMI 값과 일치 해야 함"
  - [누락] 잘못된 요청
    - Action 초안: "HubStub > UpdatePointSettingRequest에 값 타입이 맞지 않는 값 전송"
    - Expected 초안: "UpdatePointSettingErrorResponse 수신, 설정이 바뀌지 않아야 함"
    - 예시 body는 [확인 필요]이다.
  - Data의 "실제 테스트 후 보완 예정"을 정리해야 한다.
- TC에만 있는 내용 (유지 권장): Fleet·Web HMI 화면으로 양방향 동기화 확인. SRS 반영을 제안한다.

## AGSRS-72 [SRS][SID0401] 실시간 에너지 모니터링 요청 처리 및 상태 응답 (구형, 완료)
- 연결 TC: G2T-1958
- REQ 커버리지 (요구 문장 + 코멘트 2026-09-14 기준):
  - 실시간 모니터링 start → 3초 주기 ReportRealtimeTelemetry, 15분 후 종료: ✅ G2T-1958 #2
  - stop → 전송 중단: ✅ #3
  - 잘못된 command → ErrorResponse: ✅ #4

### G2T-1958 [AC GEN2][CMC][Site Control From Cloud] 실시간 에너지 모니터링 요청 처리 및 상태 응답 — 판정: 양호
- 근거: #2~#4가 SRS 코멘트의 PASS 기준(시작 로그, SuccessResponse, 3초 주기, 15분 종료, stop, ErrorResponse)을 그대로 반영한다. SRS 본문은 구형 한 줄이므로 코멘트 내용을 본문에 옮기는 SRS 보강을 제안한다.

## AGSRS-74 [SRS][SID0401] Engineer Mode 수동 제어 명령 처리 (구형·REQ ID 없음, 요구사항 상세·TC 작성 정보 있음, 완료)
- 연결 TC: G2T-1959
- REQ 커버리지 (요구사항 상세 기준):
  - manual + 배터리 기준(powerControlPoint 0): ✅ G2T-1959 #1
  - manual + 인버터 기준(powerControlPoint 1, inverterLimitPower 적용, 생략 항목 0): ❌. Data에 "Battery / Inverter Target 모두 테스트"만 있다.
  - nop / auto: ✅ #3, #2
  - engineerControlMode false → 해제: ✅ #4
  - Engineer 켠 채 재부팅 → Engineer 유지, NOP, params 0: ✅ #5
  - 잘못된 요청 → ErrorResponse code 400: ❌
  - Engineer가 다른 에너지 제어보다 우선: △ (G2T-2813 #7에서 VPP 기준으로 확인)
  - 내부 응답 60초 초과 → code 504: 재현 방법이 없어 제안하지 않음

### G2T-1959 [AC GEN2][CMC][Site Control From Cloud] Engineer Mode 수동 제어 명령 처리 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [누락] 인버터 기준: #1 뒤에 아래 스텝을 추가한다.
    - Action 초안: "Fleet > Energy Policy 변경: Engineer Mode : Enable / MPU Operation CMD : Manual / Power Control Point : Inverter(System) / Inverter Target : 2000"
      - Fleet 필드 이름은 [확인 필요]이다.
      - HubStub value 예: `{"mode": "manual", "engineerControlMode": true, "params": {"powerControlPoint": 1, "inverterLimitPower": 2000}}`
      - SRS 예시는 5000 W이지만, 계통 수출 5000 W 이내를 지키도록 낮췄다.
    - Expected 초안: "UpdatePointControlSuccessResponse 수신, Web HMI 제어 표에서 Power Control Point = 1, System Target Power = 2000 W, Battery Target Power = 0 W, PV Power Limit = 0 W (생략한 항목은 0)"
  - [누락] 잘못된 요청(SRS에 명시된 예외): Fleet UI로는 보낼 수 없으므로 HubStub 스텝으로 추가한다.
    - Action 초안: "HubStub > UpdatePointControlRequest, pointRid `changeOperationMode`, value를 아래 3가지로 각각 전송"
      - `{"mode": "standby", "engineerControlMode": true}`
      - `{"engineerControlMode": true}`
      - `{"mode": "manual", "engineerControlMode": true, "params": {"batteryTargetPower": "500"}}`
    - Expected 초안: "모두 UpdatePointControlErrorResponse code 400. detail은 `Unsupported operation mode: standby. Accepted values: nop, auto, manual.` / `Missing or invalid required field: mode (expected string)` / `Invalid param: batteryTargetPower (expected number)`, Web HMI 값 변경 없음"
  - [구체화] #2·#3 Expected "설정한 Energy Policy로 변경"을 "Web HMI MPU Operation CMD = Auto / NOP, Energy Control Mode는 Engineer 유지(EnergyControl_Status 14)"로 구체화한다.
  - [확인 수단] #1에 보조 확인을 추가한다.
    - UpdatePointControlSuccessResponse 수신
    - Web HMI Monitoring › MPU 탭 제어 표에서 MPU Target과 MCU Applied 값이 같다.
    - 로그: `journalctl -u docker-loader -f | grep --line-buffered -e "changeOperationMode" -e "UpdatePointControl" -e "EnergyControl_Status"`
- TC에만 있는 내용 (유지 권장):
  - Fleet Energy Policy UI 경로. SRS는 HubStub 절차만 있으므로 SRS 반영을 제안한다.
  - #1의 실제 방전 동작 확인(Battery > Grid 2000W)

## AGSRS-550 [SRS][SID0401] 서버로의 로그 업로드 명령 처리 (구형, 완료)
- 연결 TC: G2T-1969
- REQ 커버리지 (요구 문장 + 코멘트 2026-09-14 기준):
  - 서버 로그 업로드 요청(`customLogUpload`) 수신: ✅ G2T-1969 #2
  - 기간 내 로그 이동(`Moved`, `Done. moved=N`): ✅ #2
  - Blob storage 업로드: ✅ #3 (Expected 모호)
  - HubStub UpdatePointControlSuccessResponse 수신: ❌

### G2T-1969 [AC GEN2][CMC][Site Control From Cloud] 서버로의 로그 업로드 명령 처리 (Hubstub) — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [누락] #2 Expected에 "HubStub에서 UpdatePointControlSuccessResponse 수신"을 추가한다. 코멘트 PASS 조건에 있다.
  - [구체화] #3 Action: Blob Storage를 확인하는 방법(컨테이너·경로)은 [확인 필요]이다. Expected는 "#2에서 `Moved:`로 찍힌 기간 내 로그 파일이 Blob에 업로드 되어야 함"으로 구체화한다.
  - 참고(코멘트 "주의"): 날짜 형식 오류나 없는 log_num에도 성공 응답이 온다. 판정은 DL 로그(`Invalid date range`, `Unknown log_num`, `Done, but no archived file matched`)와 Blob 업로드 여부로 한다. SRS 본문의 요구사항이 아니므로 스텝은 추가하지 않는다.
  - SRS 보강 필요 가능: 본문은 구형 한 줄이고 판정 기준은 코멘트에만 있다.
- TC에만 있는 내용 (유지 권장): Data의 log_num·날짜 형식 설명

## AGSRS-79 [SRS][SID0401] 서버 및 엔지니어 원격 Engineer Page 접속 기능 (구형·REQ ID 없음, 요구사항 상세·TC 작성 정보 있음, 완료)
- 연결 TC: G2T-2380, G2T-2413
- REQ 커버리지 (요구사항 상세·TC 작성 정보 기준):
  - HMI 세션(source_port 9111) 열기 → 원격 Web HMI 접속: ✅ G2T-2380 #1 (Fleet Launch HMI 경유, 응답 필드 미확인)
  - 원격 접속에서도 로컬과 같은 계정으로 로그인, 로컬과 같은 값: ❌
  - SSH 세션과 HMI 세션 동시 유지: ❌
  - 연장(extend type hmi, 10분 누적): ❌
  - 30분 자동 만료: ❌
  - 오류 처리(error_code, SESSION_NOT_FOUND 등): ❌

### G2T-2380 [AC GEN2][CMC][Site Control From Cloud] 서버 및 엔지니어 원격 Engineer Page 접속 기능 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] #1 Expected: "Web HMI 로그인 화면이 열리고 로컬과 같은 계정으로 로그인 후 Monitoring 화면이 로컬 Web HMI와 같은 값을 보여야 함"
  - [누락] 동시 유지
    - Action 초안: "#1 HMI 접속 유지 상태에서 Fleet > Remote Access > Open Command Panel > Reverse SSH Connection 실행 (G2T-2390 절차)"
    - Expected 초안: "Web HMI 원격 접속과 SSH 원격 접속이 둘 다 되어야 함 (한쪽을 열어도 다른 쪽이 닫히지 않음)"
  - [누락] 자동 만료
    - Action 초안: "HMI 세션을 연 뒤 연장하지 않고 Web HMI 화면을 연 채 30분 대기"
    - Expected 초안: "만료 시각 후 1분 안에 Web HMI 새로 고침이 실패해야 함, 로그 `Reverse SSH session expired type=hmi`"
  - [누락] 연장·상태 조회·오류: Fleet UI로 할 수 있는지는 [확인 필요]이다. 안 되면 SRS 절차대로 HubStub Direct Method `remoteSessionControl`로 시험한다.
    - `{"request_key": "extend", "type": "hmi"}` → error_code NONE, state EXTENDED, hmi expires_at +10분, ssh expires_at 변화 없음
    - HMI 세션이 없을 때 같은 요청 → SESSION_NOT_FOUND, `No hmi reverse SSH session is running`
- TC에만 있는 내용 (유지 권장): Fleet Manage Site > Remote Access > Launch HMI 경로. SRS는 HubStub 절차만 있으므로 SRS 반영을 제안한다.

### G2T-2413 [AC GEN2][CMC][Site Control From Cloud] Reverse SSH를 통한 WebHMI Page 접속 기능 추가 — 판정: 확인 필요
- 보완점 (기존 스텝 유지 전제):
  - [불일치·확인 필요] TC 제목과 스텝이 확인하는 대상이 다르다.
    - TC 제목: "Reverse SSH를 통한 WebHMI Page 접속"
    - TC 스텝: Reverse SSH Connection 명령(`-p 50051 root@localhost`)으로 보드 셸 로그인까지만 확인한다. 이는 SSH 세션(source_port 22)으로 AGSRS-75 내용이다.
    - SRS(AGSRS-79)의 HMI 세션 절차: source_port 9111로 연다. PC에서 `ssh -L 9111:localhost:<포트> <계정>@<접속 서버>`로 포워딩한 뒤 브라우저로 http://localhost:9111 에 접속한다.
    - SSH 세션을 거쳐 Web HMI를 확인하려는 의도인지 작성자 확인이 필요하다.
  - [누락] HMI 확인이 의도라면 #2 뒤에 아래 스텝을 추가한다. Fleet에서 HMI 세션 포트를 얻는 방법은 [확인 필요]이다.
    - Action 초안: "PC > `ssh -L 9111:localhost:<포트> <계정>@<접속 서버>` > 브라우저에서 http://localhost:9111 접속"
    - Expected 초안: "Web HMI 로그인 화면이 열리고, 로그인 후 Monitoring 값이 로컬 Web HMI와 같아야 함"
  - [구체화] #2 Action "정상 작동한다"를 "#1에서 출력된 명령어를 PC 터미널에 입력 > 호스트 키 확인 yes > key passphrase 입력"으로 바꾼다. Expected는 "보드 셸(`root@qcells-emsplus`)에 로그인 되어야 함"으로 정리한다. 기존 접속 로그는 Data로 옮겨 유지한다.
  - [불일치·확인 필요] 접속 환경이 스텝마다 다르다. #1 예시는 `remote-access.int.es.qcells.com`, #2 로그는 `remote-access.dev.es.qcells.com`이다. 시험 환경(int/dev)을 명시해야 한다.
- TC에만 있는 내용 (유지 권장): 실제 접속 로그(호스트 키 경고, passphrase 입력) 예시

## AGSRS-75 [SRS][SID0401] Reverse SSH 기반 EMS 원격 접속 기능 (구형·REQ ID 없음, 요구사항 상세·TC 작성 정보 있음, 완료)
- 연결 TC: G2T-2390
- REQ 커버리지 (요구사항 상세·TC 작성 정보 기준):
  - set(SSH 세션 열기, 보드 셸 접속): ✅ G2T-2390 #1·#2 (Fleet 경유, 응답 필드 미확인). G2T-2413 #1·#2도 같은 내용이다.
  - status: ❌
  - extend(10분씩 누적): ❌
  - 30분 자동 만료: ❌
  - 세션 교체: ❌
  - 오류 처리(error_code): ❌
  - prepare: ❌

### G2T-2390 [AC GEN2][CMC][Site Control From Cloud] Reverse SSH 기반 EMS 원격 접속 기능 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] #2 Expected: "접속 후 hostname이 보드 것이어야 함"을 추가한다.
  - [누락] 자동 만료
    - Action 초안: "#2 접속 상태에서 연장 없이 30분 대기"
    - Expected 초안: "만료 시각 후 1분 안에 보드 셸이 끊기고 재접속이 실패해야 함, 로그 `Reverse SSH session expired type=ssh`"
    - 로그 명령: `journalctl -u docker-loader -f | grep --line-buffered -i "reverse ssh"`
  - [누락] status·extend·세션 교체·오류·prepare: Fleet Command Panel로 할 수 있는지는 [확인 필요]이다. 안 되면 SRS 절차대로 HubStub Direct Method `remoteSessionControl`로 시험한다. HubStub 기본 목록의 openReverseSsh는 예전 이름이라 동작하지 않는다.
    - `{"request_key": "status"}` → ssh UP, hmi CLOSED
    - `{"request_key": "extend", "type": "ssh"}` 2회 → EXTENDED, expires_at이 10분씩 늘어남
    - 오류 요청별 기대 결과
      - source_port 2222 → INVALID_REQUEST, `source_port must be 22 or 9111`
      - 틀린 password → AUTH_FAILED
      - 세션 없을 때 extend → SESSION_NOT_FOUND
      - `{"request_key": "stop"}` → INVALID_REQUEST
- TC에만 있는 내용 (유지 권장): Fleet Remote Access > Open Command Panel 경로와 Bastion 경유 접속. SRS 반영을 제안한다.
- 참고: #2에 Bastion 계정 비밀번호가 평문으로 적혀 있다. TC 본문에 노출해도 되는지 검토가 필요하다.

## AGSRS-73 [SRS][SID0401] 서버 기반 에너지 운영 모드 변경 명령 처리 (구형, 완료)
- 연결 TC: G2T-367
- REQ 커버리지 (요구 문장 기준):
  - 서버의 운영 모드 변경 명령 수신 → NOP / Auto / VPP 등으로 전환: ✅ G2T-367 #1 (Expected가 SRS 문장 그대로)

### G2T-367 [AC GEN2][CMC][Site Control From Cloud] 서버 기반 에너지 운영 모드 변경 명령 처리 — 판정: 확인 필요
- 보완점 (기존 스텝 유지 전제):
  - [불일치·확인 필요] SRS가 낡아 비교 기준으로 쓰기 어렵다.
    - SRS는 구형 한 줄이고 수용 기준이 없다.
    - 코멘트(2026-09-14): "Fleet 요구사항은 몰라 특정할 수 없지만 필요 시 서버에서 내려올 수 있어야 합니다"
    - NOP/Auto 전환은 AGSRS-74 `changeOperationMode`(G2T-1959)와 겹친다. VPP 전환은 AGSRS-136/137 dispatch와 겹친다.
    - 이 SRS만의 범위를 확인해야 한다. SRS 보강이 필요할 수 있다.
  - [구체화] #1을 모드별 하위 스텝으로 나누고 확인값을 적는다. 값은 다른 SRS 정의를 따른다.
    - NOP: Web HMI MPU Operation CMD = NOP (MPU_Operation_CMD 0, AGSRS-74)
    - Auto: Auto(1) (AGSRS-74)
    - VPP: EnergyControl_Status 12 (AGSRS-343)
    - DB 확인: `docker exec -it ac_system_gen2 sqlite3 /edge/db/edge_storage.db "SELECT value FROM persistent_state WHERE key='EnergyControl_Status';"`
- TC에만 있는 내용 (유지 권장): Fleet > Site > Operation Mode 경로

## AGSRS-92 [SRS][SID0403] UTC / Timezone 처리 (구형·REQ ID 없음, 요구사항 상세·TC 작성 정보 있음, 완료)
- 연결 TC: G2T-2394
- REQ 커버리지 (요구사항 상세 기준):
  - 서버 Timezone 적용(재부팅 없이 장치·앱 변경): ✅ G2T-2394 #1 (모바일 커미셔닝 경유, 확인 수단 없음)
  - 같은 Timezone이면 다시 적용하지 않음: ❌
  - 텔레메트리 sendTimestamp UTC 유지: ❌
  - 재부팅 후 유지: ❌
  - 현지 시각 기준 스케줄 판단: △ (G2T-2816이 장치 현지 시각 기준으로 동작하는지 간접 확인)
  - Web HMI Service › Time에서 변경: ❌

### G2T-2394 [AC GEN2][CMC][Update The Data from Cloud] UTC / Timezone 처리 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] #1 Expected "선택한 나라의 Timezone으로 정상 설정"에 아래 확인 항목을 추가한다.
    - `cat /etc/timezone` 결과가 선택한 Timezone(IANA 이름)이다.
    - `date`는 현지 시각이고 `date -u`는 변경 전과 이어진다.
    - Web HMI Service › Time의 Time Zone이 같다.
    - 로그 `Timezone changed via DB settings: <TZ>`, `Timezone changed to <TZ>, tzset() called`가 출력된다.
    - 로그 명령: `journalctl -u docker-loader -f | grep --line-buffered -e "PointSettingManager" -e "Timezone changed" -e "timezone already set"`
  - [누락] 같은 값 재전송
    - Action 초안: "HubStub > UpdatePointSettingRequest `[{"pointRid": "timezone", "value": "<현재 TZ>"}]` 전송"
    - Expected 초안: "UpdatePointSettingSuccessResponse 수신, 로그 `Host timezone already set to <TZ>, skipping`, Timezone 변화 없음"
  - [누락] 텔레메트리 UTC
    - Action 초안: "Timezone 변경 후 HubStub에서 ReportCommonTelemetry의 sendTimestamp를 보드 `date -u`와 비교"
    - Expected 초안: "Z로 끝나고 `date -u`와 1분 이내로 같아야 함"
  - [누락] 재부팅 유지
    - Action 초안: "보드 재부팅 > `cat /etc/timezone`, `date`, Web HMI Service › Time 확인"
    - Expected 초안: "세 곳 모두 변경한 Timezone 기준이어야 함 (기본값 Asia/Seoul로 돌아가지 않음)"
  - [누락] 원복: 시작 전에 `cat /etc/timezone` 값을 적어 두고 시험 후 원복하는 단계를 추가한다.
- TC에만 있는 내용 (유지 권장): 모바일 앱 커미셔닝으로 Timezone 설정. SRS는 HubStub 절차만 있으므로 SRS 반영을 제안한다.

## AGSRS-508 [SRS][SID0102] Configuration-Basic power control (신규·BPC-01~05 ID, 완료)
- 연결 TC: G2T-152
- REQ 커버리지:
  - BPC-01 Parameters: △ G2T-152 #1 (EMS_Energy_Policy 7개 항목만 확인. 다른 파라미터 그룹은 확인하지 않음)
  - BPC-02 Engineer Control Mode Interlock: ❌
  - BPC-03 Input Validation: ❌
  - BPC-04 TOU Schedule: ❌ (G2T-2816 #3~#12가 TOU UI를 확인하지만 다른 SRS에 연결돼 있음)
  - BPC-05 Apply and Persistence: ❌

### G2T-152 [AC GEN2][WebHMI][Configuration-Basic power control] Basic Energy Policy Operation 지원 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] #1 Expected의 정책 목록은 SRS와 일치한다. SRS 값을 병기할 수 있다: STANDBY(0), SELF_CONSUMPTION(1), MANUAL_CHARGE(3), MANUAL_DISCHARGE(4), TIME_OF_USE(5), CHARGE_FROM_SOLAR(6), CHARGE_FROM_SOLAR_AND_GRID(7).
  - [누락] BPC-02
    - Action 초안: "Engineer Control Mode : Disable / Enable 각각에서 Operation Mode 항목 확인 > Enable + MPU Operation CMD : Manual에서 Power Control Point : Battery / System 각각 확인"
    - Expected 초안
      - Disable: EMS Energy Policy만 편집 가능하고, MPU Operation CMD 등은 비활성이며 툴팁으로 사유를 표시해야 함
      - Enable: EMS Energy Policy는 비활성, MPU Operation CMD는 편집 가능
      - Manual + Battery: Battery Target Power·PV Power Limit 편집 가능, System Target Power 비활성
      - Manual + System: System Target Power만 편집 가능
  - [누락] BPC-03
    - Action 초안: "Battery Target Power에 범위 밖 값(예: 30000) 입력"
    - Expected 초안: "인라인 오류가 표시되고 Apply가 막혀야 함"
    - 범위 밖 값은 적용되지 않으므로 ±3000 W 규칙과 충돌하지 않는다.
  - [누락] BPC-05
    - Action 초안: "EMS Energy Policy 변경 > Apply Changes > 확인 다이얼로그 확인 > 보드 재부팅 후 다시 확인"
    - Expected 초안: "확인 후에만 적용되고 성공/실패 메시지 표시, 적용 후 장치 값으로 다시 로드, 재부팅 후에도 유지"
  - [누락] BPC-04: TIME_OF_USE를 선택하면 TOU 패널이 표시되는지 한 줄 추가를 제안한다. 상세 규칙(12개 스케줄·10개 구간 한도 등)은 G2T-2816 UI 스텝에서 일부 확인한다. 한도 개수는 확인하지 않는다.
  - [누락] BPC-01의 다른 그룹(External PV / Feed In / FCOC·BBOC / MI Setting) 표시·범위: 이 TC가 Energy Policy만 다루려는 것인지 범위 확인이 필요하다.
- TC에만 있는 내용 (유지 권장): 없음

## AGSRS-382 [SRS][SID0601] Pre-PTO Mode (신규, 완료)
- 연결 TC: G2T-2745
- REQ 커버리지:
  - REQ-SID0601-30: ✅ G2T-2745 #2 (운전 명령 NOP·2초 확인 없음)
  - REQ-SID0601-31: ✅ #3
  - REQ-SID0601-32: △ #5 (`update_energy_settings` 경로만. WebHMI·`update_records` 경로 없음)
  - REQ-SID0601-33: ✅ #4 (Expected 모호)

### G2T-2745 [AC GEN2][Energy Control][Energy Policy Operation] Pre-PTO Mode — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] #2 Expected에 "2초 안에 send_write_metric 구독 창에 MPU_Operation_CMD 0(NOP)"을 추가한다. 구독은 #1에서 이미 하고 있다.
    - Action "DB 확인"에 명령을 병기한다: `docker exec -it ac_system_gen2 sqlite3 /edge/db/edge_storage.db "SELECT value FROM persistent_state WHERE key='EnergyControl_Status';"`
  - [구체화] #3 Expected: "send_write_metric에 VPP 운전 명령이 나오지 않아야 함 (스케줄 실행 안 됨)"
  - [구체화] #4 Expected "설정 유지"를 "기동 후 EnergyControl_Status 11, 운전 명령 0(NOP)"으로 구체화한다.
  - [구체화] #5 Expected에 "2초 안에"를 추가한다.
  - [누락] REQ-SID0601-32 DB 경로: #5 뒤에 아래 스텝을 추가한다.
    - Action 초안: "Pre-PTO 다시 켬(#2) > DB 경로로 끔: `mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-1402 -t 'emsp/db_manager/sqa_tester/req/update_records' -m '{"db":"edge_storage.db","table":"system_setting","records":[{"key":"Pre_PTO_Mode","value":"0"}]}'`"
    - Expected 초안: "2초 안에 이전 정책·스케줄로 복귀해야 함 (#5와 같은 결과)"
  - [불일치·확인 필요] 켜고 끄는 경로가 다르다.
    - SRS 검증 방법 30·32: "WebHMI에서 Pre-PTO 켬/끔"
    - TC: "현재 Web HMI에 미구현"이라 MQTT를 쓴다.
    - Web HMI 구현 여부를 확인해야 한다. 미구현이 맞다면 SRS 검증 방법 보강이 필요할 수 있다.
- TC에만 있는 내용 (유지 권장): 없음

## AGSRS-343 [SRS][SID0601] Control Mode Arbitration and Status Reporting (신규, 완료)
- 연결 TC: G2T-2809
- REQ 커버리지:
  - REQ-SID0601-23: ✅ G2T-2809 #2 (강제 충·방전을 Engineer로 취급하는지는 확인하지 않음)
  - REQ-SID0601-24: ✅ #2
  - REQ-SID0601-25: △ #2 (같은 상태 재설정 시 기록하지 않는지 확인하는 스텝 없음)
  - REQ-SID0601-26: ✅ #3 (Expected 모호)
  - REQ-SID0601-27: ✅ #3 (Expected 모호)
  - REQ-SID0601-28: ✅ #4
  - REQ-SID0601-29: △ #5 (정시 로그 문구 없음, 변경 로그 없음)

### G2T-2809 [AC GEN2][Energy Control][Energy Policy Operation] Control Mode Arbitration and Status Reporting — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] #3 Expected "정상적으로 조회"에 조회 시점 상태 기준 기대값을 명시한다.
    - get_energy_control_mode 응답 payload: Engineer 0 / Pre-PTO 1 / Storm Cover 3 / VPP 4 / Energy Policy 6
    - get_pcs_command 응답 `{"pms_cmd": n}`: NOP 0 / AUTO 1 / MANUAL 2
  - [구체화] #2 Expected에 아래 확인을 추가한다.
    - 모드 변경 로그 `set_energy_control_mode() control_mode: <값>`, `EnergyControl_Status updated to <값>`
    - 알림 payload `{"energy_control_mode": <값>}`가 4 → 3 → 1 → 0 순서
    - Action "DB 확인"에 명령을 병기한다: `docker exec -it ac_system_gen2 sqlite3 /edge/db/edge_storage.db "SELECT value FROM persistent_state WHERE key='EnergyControl_Status';"`
  - [누락] REQ-SID0601-25 같은 값
    - Action 초안: "#2 마지막 상태(Engineer Mode : Enable)에서 같은 설정을 다시 적용"
    - Expected 초안: "energy_control_mode_changed 알림과 `EnergyControl_Status updated to` 로그가 추가로 나오지 않아야 함"
  - [구체화] #4 Expected에 단계별 기대값을 적는다: Engineer 해제 → 11(Pre-PTO), Pre-PTO 해제 → 13(Storm Protect).
  - [구체화] #5 Expected: "매 정시에 `[Status]` 요약 로그가 출력 되어야 함"
  - [누락] REQ-SID0601-23 강제 충·방전(SID0607)을 Engineer로 취급: 강제 충·방전 실행 방법은 [확인 필요]이다.
- TC에만 있는 내용 (유지 권장): 없음

## AGSRS-680 [SRS][SID0601] ESS Operating Mode and Power Limits (신규, 완료)
- 연결 TC: G2T-2812
- REQ 커버리지:
  - REQ-SID0601-17: ✅ G2T-2812 #2
  - REQ-SID0601-18: ✅ #3 (Expected 모호)
  - REQ-SID0601-19: ✅ #4 (Expected가 SRS 문장 그대로)
  - REQ-SID0601-20: ✅ #3
  - REQ-SID0601-21: △ #3 (같은 값 재설정 스텝 없음)
  - REQ-SID0601-22: △ #5 (`Grid_Load_Backup_Priority_Mode`만 있고 Data "확인 필요". `Battery_Installation_Status`·충방전 전류 한도는 없음)
  - 예외(`ESS_Operating_Mode`=9): ✅ #6

### G2T-2812 [AC GEN2][Energy Control][Energy Policy Operation]  ESS Operating Mode and Power Limits — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] #2 Expected: send_write_metric `PMU_Control_Data_01`의 Tot_ESS_to_Grid_Ex/Im_P_Limit 값으로 확인한다. 로그 `Set ESS operating mode: <값>`을 추가한다.
  - [구체화] #3 Expected "설정 값으로 정상 변경"을 "2초 안에 send_write_metric `PMU_Control_Data_01` Grid_Ex_P_Limit 5000"으로 구체화한다.
  - [구체화] #4 Expected: "CHARGE_FROM_SOLAR 동안 Tot_ESS_to_Grid_Im_P_Limit 0, SELF_CONSUMPTION 전환 후 사용자 값으로 복귀 (send_write_metric 확인)"
  - [누락] REQ-SID0601-21: #3 뒤에 아래 스텝을 추가한다.
    - Action 초안: "Grid Ex P Limit를 같은 값(5000)으로 다시 Apply"
    - Expected 초안: "send_write_metric 제어 데이터가 다시 나가지 않아야 함"
  - [구체화] #5: 변경 방법을 정해야 한다. Web HMI 메뉴 또는 `update_energy_settings` key `Grid_Load_Backup_Priority_Mode`이며 [확인 필요]이다. SRS 예시에 이 key가 없다.
    - Expected 초안: "send_write_metric 제어 데이터에 같은 값이 담겨야 함"
    - `Battery_Installation_Status`, `ESS_Charge_Current_Limit`, `ESS_Discharge_Current_Limit`도 같은 방식으로 추가한다.
  - [구체화] #6 Expected에 "DB의 ESS_Operating_Mode와 send_write_metric 제어 데이터가 바뀌지 않아야 함"을 추가한다.
- TC에만 있는 내용 (유지 권장): 없음

## AGSRS-681 [SRS][SID0601] Engineer Manual Control (신규, 완료)
- 연결 TC: G2T-2813
- REQ 커버리지:
  - REQ-SID0601-34: ✅ G2T-2813 #2
  - REQ-SID0601-35: ✅ #3
  - REQ-SID0601-36: ✅ #7 (VPP. Storm Cover는 G2T-2729 #9)
  - REQ-SID0601-37: ✅ #8 (Expected 모호)
  - REQ-SID0601-38: △ #9 (수동값 0, DB·조회 값 일치 확인 없음)
  - REQ-SID0601-39: ❌

### G2T-2813 [AC GEN2][Energy Control][Energy Policy Operation] Engineer Manual Control — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] #2 Expected에 "2초 안에 send_write_metric에 MPU_Operation_CMD 2, PMU_Control_Data_01 Battery_Target_Power -2000"을 추가한다.
  - [누락] REQ-SID0601-39: #2·#3 Expected에 로그 `set_engineer_mode_control() mcu_command[2], control[0]`을 추가한다.
    - 로그 명령: `journalctl -b -f --no-pager | grep -a '\[ED\]'`
  - [구체화] #8 Expected "이전 제어 모드로 동작"을 "2초 안에 다음 순위 제어로 복귀(EnergyControl_Status가 14가 아닌 값)"로 구체화한다.
  - [구체화] #9 Expected에 아래 항목을 추가한다.
    - Power Control Point / System Target Power / Battery Target Power / PV Power Limit = 0
    - 로그 `Engineer mode active on boot`
    - DB와 Web HMI 값 일치
    - DB 명령: `docker exec -it ac_system_gen2 sqlite3 /edge/db/edge_storage.db "SELECT key,value FROM persistent_state WHERE key IN ('Engineer_Control_Mode','MPU_Operation_CMD','Battery_Target_Power');"`
  - [누락] SRS 4장 예외 "강제 충·방전 중에는 Engineer 모드를 끌 수 없다(SID0607)": 강제 충·방전 실행 방법은 [확인 필요]이다.
- TC에만 있는 내용 (유지 권장): #4~#6 (방전, PV Power Limit, System 기준 Target)

## AGSRS-684 [SRS][SID0601] Installer Reset of Energy Settings (신규, 완료)
- 연결 TC: G2T-2817
- REQ 커버리지:
  - REQ-SID0601-53: △ G2T-2817 #1 (4개 키 기본값·`NONE` 응답 확인 없음)
  - REQ-SID0601-54: ✅ #2
  - REQ-SID0601-55: ✅ #3
  - REQ-SID0601-56: ✅ #4 (재현 방법 "확인 필요", "변경 없음" 확인 없음)
  - REQ-SID0601-57: ✅ #1

### G2T-2817 [AC GEN2][Energy Control][Energy Policy Operation] Installer Reset of Energy Settings — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] #1 Expected에 아래 항목을 추가한다.
    - 4개 키(EMS_Energy_Policy, ESS_Operating_Mode, Grid_Ex_P_Limit, Tot_ESS_to_Grid_Ex_P_Limit)가 register map 기본값이다.
    - 스케줄 3종이 `[]`이다.
    - DB 명령: `docker exec -it ac_system_gen2 sqlite3 /edge/db/edge_storage.db "SELECT key,value FROM system_setting WHERE key IN ('EMS_Energy_Policy','ESS_Operating_Mode','Grid_Ex_P_Limit','Tot_ESS_to_Grid_Ex_P_Limit','energy_tou_schedules','energy_vpp_schedules','energy_storm_cover_schedules');"`
    - 응답 `NONE`은 보조로 SRS MQTT 요청(`perform_installer_reset`, sqa-1801)과 `emsp/sqa_tester/+/res/#` 구독으로 확인한다.
  - [구체화] #2 Expected에 "DB의 energy_tou_schedules / energy_vpp_schedules / energy_storm_cover_schedules가 `[]`"를 추가한다.
  - [구체화] #3: SRS 수용 기준대로 "Grid Im P Limit = 3000 설정 후 Installer Reset → 3000 유지"로 값을 명시한다.
  - [구체화] #4 Expected에 "아무 값도 바뀌지 않아야 함(DB 확인)"을 추가한다. register map 기본값을 잘못 만드는 방법은 [확인 필요]이다.
- TC에만 있는 내용 (유지 권장): 없음

## AGSRS-403 [SRS][SID0608] JA12 Backup SoC Limit Enforcement (신규, 완료)
- 연결 TC: G2T-2811
- REQ 커버리지:
  - REQ-SID0608-01: ✅ G2T-2811 #2·#6·#10
  - REQ-SID0608-02: ✅ #1 (확인 수단 없음)
  - REQ-SID0608-03: ✅ #5·#7·#8
  - REQ-SID0608-04: △ #2 (DB 시작 시각 기록 확인 없음)
  - REQ-SID0608-05: ✅ #10·#11
  - REQ-SID0608-06: △ #4 (DB `Battery_Backup_SOC` 확인 없음)
  - REQ-SID0608-07: ✅ #3
  - REQ-SID0608-08: ✅ #2·#4·#10

### G2T-2811 [AC GEN2][Energy Control][JA12 Backup SoC Limit] JA12 Backup SoC Limit Enforcement — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [확인 수단] #1: 한도는 로그 `[JA12] 72h countdown started, SOC: 90%, MaxLimit: <한도>%`로 확인할 수 있다. 배터리 1개·2개 상태에서 각각 #2를 수행해 MaxLimit 68 / 84를 확인하는 방법을 병기한다.
    - 단위 "5000W"는 SRS `ja12_compliance_capacity` 단위인 Wh와 다르다(용어 확인).
  - [구체화] #2 Expected에 "`ja12_override_timer_start`에 현재 시각(epoch 초)이 기록 되어야 함"을 추가한다. #8의 조회 명령을 쓴다.
  - [구체화] #4 Expected "60이내"를 아래처럼 구체화한다.
    - 60초 안에 `Battery_Backup_SOC`가 한도(68)로 저장되고 `ja12_override_timer_start`가 지워진다.
    - DB 명령: `docker exec -it ac_system_gen2 sqlite3 /edge/db/edge_storage.db "SELECT key,value FROM system_setting WHERE key='Battery_Backup_SOC';"`
    - 보조 확인: Web HMI·앱·Fleet 표시
  - [구체화] #5 Action "DB 확인"에 #8과 같은 조회 명령을 병기한다.
- TC에만 있는 내용 (유지 권장): #9 Battery 충방전 limit 제한(실험실 계통 한도 준수)

## AGSRS-141 [SRS][SID0604] Storm Cover Schedule Registration (신규, 완료)
- 연결 TC: G2T-2724
- REQ 커버리지:
  - REQ-SID0604-01: △ G2T-2724 #2 (빈 배열 삭제는 Expected에만 있고 실행 스텝 없음)
  - REQ-SID0604-02: ✅ #3·#4·#5
  - REQ-SID0604-03: ❌ (#3 "형식 오류"가 모호하고 응답 기준 없음)
  - REQ-SID0604-04: ❌
  - REQ-SID0604-05: ✅ #6·#7
  - REQ-SID0604-06: ✅ #8 (Expected 모호)
  - REQ-SID0604-07: ✅ #7 (결과 로그 문구 없음)
  - 시간대(`Z` → UTC 해석): ❌

### G2T-2724 [AC GEN2][Energy Control][Storm Protect Operation Handling] Storm Protect Schedule Registration — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [누락] REQ-SID0604-01 빈 배열: #2 뒤에 아래 스텝을 추가한다.
    - Action 초안: "`mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-4002 -t 'emsp/energy_dispatcher/sqa_tester/req/update_storm_cover_schedule_request' -m '{"schedules":[]}'` > #2 DB 조회"
    - Expected 초안: "모든 이벤트가 삭제 되어야 함"
  - [구체화] REQ-SID0604-03: #3 "형식 오류인 경우"에 `{}` 요청을 명시한다.
    - Expected 초안: "INVALID_REQUEST, result:false 응답, 기존 이벤트 유지(DB 변화 없음)"
  - [누락] REQ-SID0604-04
    - Action 초안: "종료된 이벤트가 DB에 남아 있는 상태(G2T-2729 #7 이후)에서 새 이벤트 등록"
    - Expected 초안: "종료된 이벤트는 지워지고 새 이벤트만 저장 되어야 함"
  - [구체화] #8 Expected: "`ja12_override_timer_start`가 가장 늦게 끝나는 이벤트의 종료 시각(epoch 초)이어야 함". G2T-2811 #10·#11과 같은 확인이다.
  - [구체화] #7 Expected에 SRS 로그 문구 "Received Storm Cover schedule update request"와 결과 로그를 추가한다. #2 Action의 "Storm Protect 수신" 경로(Fleet 또는 SRS MQTT 예시 sqa-4001)도 명시한다.
  - [누락] 시간대
    - Action 초안: "시각 끝에 Z를 붙인 이벤트 등록"
    - Expected 초안: "UTC로 해석 되어야 함"
    - 현지 시각 환산을 Web HMI·로그 어디서 확인하는지는 [확인 필요]이다.
- TC에만 있는 내용 (유지 권장): #4~#6 존재하지 않는 날짜(평년 2월 29일) 이벤트의 등록 거부와 부팅 복원 검증

## AGSRS-142 [SRS][SID0604] Storm Cover Execution (신규, 완료)
- 연결 TC: G2T-2729
- REQ 커버리지:
  - REQ-SID0604-08: ✅ G2T-2729 #3·#4
  - REQ-SID0604-09: △ #4 (규칙만 적혀 있고 charge_type 0/1 각각 실행하는 스텝 없음)
  - REQ-SID0604-10: ✅ #4
  - REQ-SID0604-11: ✅ #6
  - REQ-SID0604-12: ✅ #8
  - REQ-SID0604-13: △ #9 (Engineer만. Pre-PTO 없음)
  - REQ-SID0604-14: ✅ #4·#6

### G2T-2729 [AC GEN2][Energy Control][Storm Protect Operation Handling] Storm Protect Execution — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [누락] 사전 조건: #2 뒤에 기능 켜기 스텝을 추가한다.
    - Action 초안: "`mosquitto_pub -h localhost -V mqttv5 -q 1 -D publish correlation-data sqa-4101 -t 'emsp/db_manager/sqa_tester/req/update_records' -m '{"db":"edge_storage.db","table":"system_setting","records":[{"key":"storm_cover_flag","value":"1"},{"key":"storm_cover_charge_type","value":"1"}]}'`"
  - [누락] REQ-SID0604-09: storm_cover_charge_type 0 / 1 각각으로 이벤트를 시작한다.
    - Expected 초안: "0: send_write_metric에서 계통 → ESS 수입 한도 0(계통 충전 차단) / 1: 차단 없음. 둘 다 MPU_Operation_CMD 2, Battery_Target_Power -23000"
  - [구체화] #4 Expected 확인 수단에 DB `EnergyControl_Status` 조회를 추가한다: `docker exec -it ac_system_gen2 sqlite3 /edge/db/edge_storage.db "SELECT value FROM persistent_state WHERE key='EnergyControl_Status';"`
  - [구체화] #8 Action에 명령을 병기한다. 위 update_records로 `storm_cover_flag` 값을 "0"으로 보낸다.
  - [누락] REQ-SID0604-13 Pre-PTO
    - Action 초안: "Pre-PTO 켠 상태에서 이벤트 시작"
    - Expected 초안: "Storm Protect로 진입하지 않고 EnergyControl_Status 11 유지"
- TC에만 있는 내용 (유지 권장):
  - #5 충전 중 배터리가 방전하지 않는지 확인
  - #7 종료 이벤트가 DB에 남아 있는지 확인. AGSRS-141 REQ-04와 짝이므로 SRS 반영을 제안한다.

## AGSRS-135 [SRS][SID0602] TOU Schedule Registration and Query (신규, 완료)
- 연결 TC: G2T-2718
- REQ 커버리지:
  - REQ-SID0602-01: ✅ G2T-2718 #1
  - REQ-SID0602-02: ✅ #2·#5
  - REQ-SID0602-03: ❌
  - REQ-SID0602-04: △ #3 (payload에 맞닿은 구간이 없음)
  - REQ-SID0602-05: ✅ #4·#5
  - REQ-SID0602-06: ✅ #6
  - REQ-SID0602-07: ❌ (G2T-2816에서 실행으로 확인)
  - REQ-SID0602-08: ✅ #7
  - REQ-SID0602-09: ✅ #8
  - REQ-SID0602-10: ✅ #9
  - REQ-SID0602-11: ❌

### G2T-2718 [AC GEN2][Energy Control][TOU Support] TOU Schedule Registration and Query — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] #2 Expected "그외의 구간만 섹션 등록"을 고친다.
    - 예시 payload의 세 구간이 모두 거부 대상이다(22:00~02:00 자정 넘김, 25:00~26:00, operation 50). 그래서 "그외의 구간"이 없다.
    - Expected 초안: "BAD 스케줄에 등록되는 구간이 없어야 하며, 거부 내용이 응답·로그에 남아야 함(REQ-05)"
    - 또는 정상 구간 하나를 payload에 더해 그 구간만 등록되는지 확인한다.
  - [구체화] #3 설명과 payload가 맞지 않는다(TC 안의 불일치).
    - 설명: 맞닿은 구간 예 "00:00~04:00 > 04:00~06:00"
    - payload: 00:00~02:00, 00:00~02:00, 04:00~06:00. 02:00과 04:00이 이어지지 않아 맞닿은 구간이 없다.
    - 맞닿은 구간 확인을 위해 `{"startTime":"02:00","endTime":"04:00","operation":7}`을 넣은 요청 스텝 추가를 제안한다.
    - Expected 초안: "00:00~02:00(첫 구간)과 02:00~04:00이 모두 등록 되어야 함"
  - [누락] REQ-SID0602-03
    - Action 초안: "`"Tue":{"section":[{"startTime":"9:00","endTime":"10:00","operation":7}]}`가 포함된 스케줄 등록 (SRS 예시 sqa-2001)"
    - Expected 초안: "9:00~10:00 구간이 정상 등록 되어야 함 (get_tou_schedules 응답에 포함)"
  - [구체화] #4 Expected: "INVALID_REQUEST, result:false 응답, 기존 스케줄 유지(DB energy_tou_schedules 변화 없음)"
  - [누락] REQ-SID0602-11: #1 Expected에 로그 "Received TOU schedule update request", "TOU schedule updated successfully"를 추가한다.
  - [확인 수단] #1 DB 확인 명령을 병기한다: `docker exec -it ac_system_gen2 sqlite3 /edge/db/edge_storage.db "SELECT value FROM system_setting WHERE key='energy_tou_schedules';"`
  - REQ-SID0602-07(등록 후 60초 안에 새 스케줄 판정)은 G2T-2816 #15에서 실제로 확인한다. 참고로만 적는다.
- TC에만 있는 내용 (유지 권장): #3 Data의 MQTT 주입 사유(앱·Fleet 무결성), #5 잘못된 계절 혼합 시 정상 계절만 등록하는지 확인

## AGSRS-685 [SRS][SID0602] TOU Schedule Execution (신규, 완료)
- 연결 TC: G2T-2816
- REQ 커버리지:
  - REQ-SID0602-12: △ G2T-2816 #14~#18·#19 (운전 방식 6 Charge from Solar and Grid를 실행하는 스텝 없음)
  - REQ-SID0602-13: △ #19 (기본 운전 방식 적용 실행 스텝 없음)
  - REQ-SID0602-14: ✅ #15~#18
  - REQ-SID0602-15: ✅ #5·#21~#26
  - REQ-SID0602-16: ✅ #15~#18 (같은 구간이 이어질 때 다시 보내지 않는지는 확인 없음)
  - REQ-SID0602-17: ✅ #20

### G2T-2816 [AC GEN2][Energy Control][TOU Support] TOU Schedule Execution — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [누락] 운전 방식 6: #14 구간에 Charge from Solar and Grid 구간을 하나 더하거나 별도 구간을 추가한다.
    - Expected 초안: "60초 안에 send_write_metric에 MANUAL 명령·배터리 목표값 -23000 W, 계통 수입 한도는 사용자 값(계통 충전 허용), schedule_executed 1건"
    - 계통 수입은 #2 limit 제한으로 5000 W 이내를 유지한다.
  - [누락] REQ-SID0602-13: #18 뒤에 아래 스텝을 추가한다.
    - Action 초안: "네 번째 구간 종료 시각(예: 11:00)이 될 때까지 기다린다"
    - Expected 초안: "60초 안에 DEFAULT MODE 운전 방식 명령(Auto·Maximize Self-Consumption이면 AUTO)과 schedule_executed 알림 1건이 출력 되어야 함"
  - [구체화] #15~#18 Expected에 "같은 구간이 이어지는 동안 schedule_executed 추가 알림이 없어야 함"을 추가한다(REQ-16).
  - [구체화] #20 Action에 VPP dispatch 방법을 적는다(G2T-2722 #4 MQTT 예시). Expected에 확인 수단(DB EnergyControl_Status 12 → 5, send_write_metric)을 추가한다.
- TC에만 있는 내용 (유지 권장):
  - #3~#12 Web HMI TOU UI 검증. AGSRS-508 BPC-04 확인에도 해당한다.
  - #13·#15~#18 실측 Grid 전력 확인
  - #24~#26 윤년 2월 29일 실행 확인
- 참고: #1 첫 번째 구독 명령에 둥근 따옴표(‘ ’)가 섞여 있어 그대로 붙여 넣으면 실행되지 않는다.

## AGSRS-136 [SRS][SID0603] VPP Dispatch Execution and Status (신규, 완료)
- 연결 TC: G2T-2721
- REQ 커버리지:
  - REQ-SID0603-08: △ G2T-2721 #2 (mode별 구분 없음, 명령값 확인 없음)
  - REQ-SID0603-09: ✅ #3
  - REQ-SID0603-10: ✅ #2
  - REQ-SID0603-11: △ #4 (60초 기준·이전 제어 복귀 확인 없음)
  - REQ-SID0603-12: ✅ #5 (Storm. Engineer·Pre-PTO는 Data에만 있음)
  - REQ-SID0603-13: ✅ #2·#4

### G2T-2721 [AC GEN2][Energy Control][VPP Operation & Status Reporting] VPP Dispatch Execution and Status — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] #2 Expected에 "send_write_metric에 MPU_Operation_CMD 2, PMU_Control_Data_01 Power_Control_Point 1, System_Target_Power <power>"를 추가한다(discharge_to_grid 기준, SRS 예시).
  - [누락] REQ-SID0603-08 mode별: charge_from_solar / charge_from_solar_and_grid / self_consumption dispatch를 각각 보낸다.
    - Expected 초안
      - charge_from_solar: MANUAL, 배터리 -power, 계통 충전 차단
      - charge_from_solar_and_grid: MANUAL, 배터리 -power
      - self_consumption: AUTO
  - [구체화] #3 Expected: power 0/50000일 때 기대값을 mode에 맞춰 적는다(충전 mode → -23000 W, 방전 mode → +38400 W).
  - [구체화] #4 Expected에 "종료 시각 후 60초 안에 VPP가 끝나고 이전 제어로 복귀(EnergyControl_Status가 12가 아닌 값)"를 추가한다.
- TC에만 있는 내용 (유지 권장): 없음
- 참고:
  - #2·#5에서 `sqlite3`를 `docker exec` 없이 쓴다. `docker exec -it ac_system_gen2 sqlite3 /edge/db/edge_storage.db "..."` 형태로 바꿔야 한다.
  - #3 최대 전력 방전(+38400 W)을 할 때 계통 수출 5000 W 이내를 지키는 배터리 충방전 limit 제한 스텝이 없다(G2T-2729 #2와 같은 스텝).

## AGSRS-137 [SRS][SID0603] VPP Dispatch Registration and Stop (신규, 완료)
- 연결 TC: G2T-2722
- REQ 커버리지:
  - REQ-SID0603-01: ✅ G2T-2722 #2
  - REQ-SID0603-02: △ #3·#9 (종료 ≤ 시작, `schedules` 없음은 확인하지 않음)
  - REQ-SID0603-03: ✅ #4
  - REQ-SID0603-04: ✅ #5
  - REQ-SID0603-05: ✅ #6
  - REQ-SID0603-06: ✅ #7 (Expected 모호)
  - REQ-SID0603-07: ✅ #2·#5 (로그 문구 없음)

### G2T-2722 [AC GEN2][Energy Control][VPP Operation & Status Reporting] VPP Dispatch Registration and Stop — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] #3 Expected "요청이 거부"를 "INVALID_REQUEST, result:false 응답, energy_vpp_schedules 변화 없음"으로 구체화한다.
  - [누락] REQ-SID0603-02: #3 뒤에 종료 ≤ 시작 dispatch를 보내는 스텝을 추가한다.
    - Action 초안: "#3 예시에서 mode는 discharge_to_grid로 두고 endTime을 startTime과 같게 전송"
    - Expected 초안: "INVALID_REQUEST, result:false, 기존 dispatch 유지"
  - [구체화] #4: dispatchTime이 같을 때 내용이 갱신됐는지 #2 DB 조회로 확인한다고 명시한다.
  - [구체화] #7 Expected "복원"을 "부팅 후 energy_vpp_schedules 그대로, 시작 시각 이후 VPP 운전(EnergyControl_Status 12)"으로 구체화한다. 복원 로그 문구는 [확인 필요]이다.
  - [구체화] #2·#5 Expected에 로그 "Received VPP schedule update request"와 결과 로그를 추가한다.
- TC에만 있는 내용 (유지 권장): #8 자정을 넘는 dispatch, #9·#10 존재하지 않는 날짜 dispatch 거부와 로그. SRS 반영을 제안한다.
