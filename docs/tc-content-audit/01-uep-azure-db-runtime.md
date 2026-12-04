# 01-uep-azure-db-runtime 점검 결과
- TC 32건 / SRS 31개 / 양호 3 · 보완 권장 27 · 확인 필요 2
- 그룹 요약:
  - SRS 31개 중 28개는 한 줄짜리 구형 요구사항(REQ ID 없음)이라 TC가 사실상 기준 역할을 한다. AGSRS-479/480만 `요구사항 상세`와 `TC 작성 정보`가 있고, AGSRS-229는 TC 본문이 SRS에 그대로 들어 있다.
  - "테이블 생성/초기화" TC(G2T-255/63/64/82/83)는 Postman `select_all_records` 조회만 하고, SRS 핵심 동작인 "없으면 생성"과 "없는 key 재삽입"은 검증하지 않는다. G2T-2393/2392에서 쓰는 sqlite3 rename/delete → `systemctl restart docker-loader` → 재조회 패턴을 옮겨 쓰도록 제안했다.
  - "다른 모든 application이 전달 받음" 계열(AGSRS-238/239/240/241/481)은 DM 로드 완료 로그나 HMI 표시만 확인하고, 앱이 실제로 받았는지 확인하는 수단은 없다. 확인 방법(로그 문구·토픽)은 [확인 필요]로 남겼다.
  - Edge Runtime 이상 케이스(G2T-22/24/26)는 Expected가 비었거나 모호하다. G2T-19 #3의 `[I][ER] Reboot Now!!! Requested by edge_runtime, {"reason":"watchdog"}` 로그와 G2T-21의 `App is ready` 로그로 구체화할 수 있다. `/edge/devapp` 아래에 파일을 넣은 뒤 원복하는 단계도 없다.
  - Azure 계열은 연결 성공 로그 위주로 확인한다. SRS에 있는 재연결(AGSRS-224), 앱 전달(AGSRS-226), Queue 재전송 소진(AGSRS-227) 확인이 빠져 있다.

---

## AGSRS-222 [SRS][SID1003] Azure IoT Hub 연결 (구형, 완료)
- 연결 TC: G2T-44
- REQ 커버리지: "Azure IoT SDK로 MQTT 연결" — 연결 성공 ✅ G2T-44 #1 / MQTT 프로토콜 사용 확인 ❌

### G2T-44 [AC GEN2][Unified Edge Platform][Azure Communication] Azure IoT Hub 연결 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [확인 수단] SRS는 "MQTT 연결"을 명시하는데, TC는 연결 로그만 보고 프로토콜은 확인하지 않는다. 스텝 #1 Expected에 MQTT(MQTTS 8883) 연결 여부를 확인하는 보조 수단 추가를 제안한다. 명령어·로그 문구는 [확인 필요].
  - [구체화] 스텝 #1 Action "Cloud 연결"에 사전 조건(Provisioning 완료, 네트워크 연결 상태)과 로그 확인 명령(`journalctl -f`)을 명시하는 것을 제안한다. 다른 TC(G2T-46 등)와 같은 방식이다.
- TC에만 있는 내용 (유지 권장): `[I][AZ] Connected to Azure IoT Hub` 로그 문구. SRS 반영을 제안한다.

## AGSRS-223 [SRS][SID1003] X.509 인증서를 통한 연결 및 관리 (구형, 완료)
- 연결 TC: G2T-45
- REQ 커버리지: "IoT Hub에 인증서로 인증" — 인증서 존재·유효성 ✅ G2T-45 #1~#3 / 인증 후 연결 ✅ G2T-45 #4

### G2T-45 [AC GEN2][Unified Edge Platform][Azure Communication] X.509 인증서를 통한 연결 및 관리 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] 스텝 #2 명령이 `-untrusted cacert_1.pem`을 쓰는데, 스텝 #1의 생성 파일 목록에는 `cacert_1.pem`이 없다. 스텝 #1 목록에 `cacert_1.pem`을 추가할지, 스텝 #2 명령을 수정할지 확인이 필요하다. 실제 `/edge/sp/secrets/dp`의 파일 목록이 판단 근거다.
  - [구체화] 스텝 #3 명령은 `KEYPAIR_OK`를 출력하는데, Expected는 `KEYPAIR OK`이다. Expected를 실제 출력 문자열 `KEYPAIR_OK`로 맞추는 것을 제안한다.
  - [확인 수단] 스텝 #4 Expected에 로그 태그를 붙여 `[I][AZ] Connected to Azure IoT Hub`로 표기하는 것을 제안한다(G2T-44와 동일). X.509 방식으로 인증했음을 보여 주는 로그가 있으면 보조 확인으로 추가한다. 문구는 [확인 필요].
- TC에만 있는 내용 (유지 권장): `openssl verify`로 하는 체인 검증과 공개키 diff 검증. SRS 반영을 제안한다.

## AGSRS-224 [SRS][SID1003] 연결 상태 모니터링 (구형, 완료)
- 연결 TC: G2T-46
- REQ 커버리지: 연결 상태 모니터링 ✅ G2T-46 #1, #2 / 이상 시 각 application에 Report △ G2T-46 #2(DB 로그만) / 이상 후 재연결 ❌

### G2T-46 [AC GEN2][Unified Edge Platform][Azure Communication] 연결 상태 모니터링 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [누락] 재연결: 스텝 #2 뒤에 "네트워크 복구(연결 해제 원인 제거) > EMS+ 로그 확인" 스텝 추가를 제안한다. Expected 초안은 "Azure IoT Hub에 자동으로 재연결 되어야 함 * [I][AZ] Connected to Azure IoT Hub * [I][DB] Azure IoT Hub connection status: connected"이다.
  - [구체화] 스텝 #2 Action에 연결 해제 방법(예: LAN 케이블 분리)을 명시하는 것을 제안한다. 현재 TC의 방법은 [확인 필요].
  - [확인 수단] SRS는 "각 application에게 Report"를 요구하지만, TC는 `[I][DB]` 로그만 확인한다. DB 외 앱에서 상태를 수신했음을 보여 주는 로그가 있으면 보조 확인으로 추가한다. 문구는 [확인 필요].
- TC에만 있는 내용 (유지 권장): `[I][DB] Azure IoT Hub connection status: connected/disconnected` 로그 문구.

## AGSRS-226 [SRS][SID1003] 서버 메시지 수신 (구형, 완료)
- 연결 TC: G2T-49
- REQ 커버리지: IoT Hub 메시지 수신 ✅ G2T-49 #1 / 각 앱에 전달 ❌ / 앱별 매핑을 시작 시점에 Azure Connector에 등록 ❌

### G2T-49 [AC GEN2][Unified Edge Platform][Azure Communication] 서버 메시지 수신 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [누락] 앱 전달: 스텝 #1 뒤에 "수신 메시지의 대상 앱 로그 확인" 스텝 추가를 제안한다. Expected 초안은 "AZ가 수신한 메시지가 매핑된 앱에 전달 되어야 함"이다. 대상 앱과 로그 문구는 [확인 필요].
  - [누락] 매핑 등록: "컨테이너 재시작(`docker stop ac_system_gen2`) > AZ 로그 확인" 스텝 추가를 제안한다. Expected 초안은 "각 앱이 시작 시 Azure Connector에 메시지 매핑을 등록해야 함"이다. 로그 문구는 [확인 필요].
  - [구체화] 스텝 #1 Data가 비어 있다. 전송할 메시지 예시(대상 앱이 처리하는 메시지 타입)를 적는 것을 제안한다. 예시는 [확인 필요].
- TC에만 있는 내용 (유지 권장): Azure IoT Explorer 사용 절차와 가이드 문서 링크.

## AGSRS-227 [SRS][SID1003] Message Queueing Logic (구형, 완료)
- 연결 TC: G2T-50
- REQ 커버리지: 끊긴 상태에서 NVM 저장 ✅ G2T-50 #1 / 재연결 시 Queue 메시지 재전송 △ G2T-50 #2(재전송 여부 모호) / 순차 전송 ❌

### G2T-50 [AC GEN2][Unified Edge Platform][Azure Communication] Message Queueing Logic — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] 스텝 #1 Expected에 저장 건수 확인 명령을 추가하는 것을 제안한다: `docker exec -it ac_system_gen2 sqlite3 /edge/db/<DB> "SELECT COUNT(*) FROM iothub_message_telemetry;"`. Expected 초안은 "Offline 유지 시간 동안 건수가 증가해야 함"이다.
  - [구체화] 스텝 #2 Expected "1분 telemetry data가 다시 서버로 발송"이 모호하다. 같은 COUNT 조회로 "재연결 후 Queue에 쌓인 메시지가 재전송되어 건수가 감소(최종 0)해야 함"을 확인하도록 제안한다.
  - [누락] 순차 재전송: 서버 측(Azure IoT Explorer 등)에서 재전송된 telemetry의 timestamp가 오래된 순으로 도착하는지 확인하는 단계를 제안한다. 확인 방법은 [확인 필요].
  - [구체화] 스텝 #1 Action "Cloud Offline 상태"에 전환 방법(예: LAN 케이블 분리)과 Offline 유지 시간을 명시하는 것을 제안한다.
  - [불일치·확인 필요] 이 TC는 Queue 테이블 위치를 `/edge/db/edge_storage.db`로 적었지만, G2T-62는 `/edge/db/`에 별도 `iothub_messages.db`가 있다고 적었다. 테이블이 실제로 어느 DB 파일에 있는지 확인이 필요하다. 근거: 파일명상 `iothub_messages.db` 쪽일 가능성이 있으나 미확인.

## AGSRS-229 [SRS][SID0403] ACR 인증 정보 수신 및 업데이트 데이터 전달 (구형+SRS 내 TC 본문 포함, 완료)
- 연결 TC: G2T-52
- REQ 커버리지: TC-SID0705-01 ACR 토큰 생성·저장 ✅ G2T-52 #2~#8 / TC-SID0705-02 ACR 토큰으로 Docker Pull 업데이트 ✅ G2T-52 #9~#14

### G2T-52 [AC GEN2][CMC][Update the data from Cloud] ACR 인증 정보 수신 및 업데이트 데이터 전달 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [누락] SRS TC-SID0705-02의 `Test Data / Inputs`가 TC에 없다. 스텝 #9 Data에 다음을 추가하는 것을 제안한다: "업데이트 패키지: SWUPDATE-IMAGE-DOCKER-PULL / ACR 이미지: ACR에 등록된 컨테이너 이미지 / 목표 이미지 태그: 업데이트 대상 버전(예: `v1.2.3`)".
  - [구체화] 스텝 #8 Pass Criteria에는 `"Saving ACR token to file"` 로그가 있지만, 스텝 #4 Expected에는 없다. 스텝 #4에 이 로그를 추가하는 것을 제안한다.
  - [구체화] 스텝 #3(방법 A 절차)의 Expected가 비어 있다. "업데이트 수신 후 자동으로 ACR 토큰 요청이 시작되어야 함" 추가를 제안한다.
  - [구체화] 스텝 #10 Expected의 "ACR 토큰 파일 읽기 성공", "Docker login 성공"에는 실제 로그 문구가 없다. SRS에도 문구가 없어 [확인 필요]로 두고, 확인되면 기재하도록 제안한다.
  - [불일치·확인 필요] 스텝 #7과 SRS는 연결 로그를 `"IoT Hub connected"`로 적었지만, G2T-44/45는 `Connected to Azure IoT Hub`로 적었다. 현재 펌웨어의 실제 문구 확인이 필요하다. 두 문구가 모두 SRS·TC에 근거가 있어 어느 쪽이 최신인지 판단할 수 없다.
- TC에만 있는 내용 (유지 권장): 없음. 내용은 SRS 본문과 동일하다.
- 참고: SRS 제목은 SID0403이고 본문 TC ID는 TC-SID0705로, SID 표기가 서로 다르다(SRS 보강 필요 가능). 토큰 경로 `/edge/acr/acr_token.json`이 호스트 경로인지 컨테이너 경로인지도 명시되어 있지 않다.

## AGSRS-230 [SRS][SID1003] EST 서버 x.509 인증서 요청 (구형, 완료)
- 연결 TC: G2T-53
- REQ 커버리지: EST 서버에 인증서 요청 △ G2T-53 #1, #2(재요청 조건만, 확인 수단 없음) / 인증서 관리(만료 전 재발급) ✅ G2T-53 #3

### G2T-53 [AC GEN2][Unified Edge Platform][Azure Communication] EST 서버 x.509 인증서 요청 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] 스텝 #1, #2 Action에 재요청을 일으키는 동작(예: 컨테이너 재시작 `docker stop ac_system_gen2`)과 대기 시간을 명시하는 것을 제안한다. 재요청 트리거 방식은 [확인 필요].
  - [확인 수단] 스텝 #1, #2 Expected "다시 얻어와야 함"에 확인 수단 추가를 제안한다: `ls -la /edge/sp/secrets/dp`로 파일 재생성(수정 시각 갱신)을 확인하고, G2T-45 #2의 `openssl verify ... full_chain_cert.pem` 결과가 `OK`인지 본다. EST 재요청 로그 문구는 [확인 필요].
  - [구체화] 스텝 #3은 시간을 고정값(2030-01-01)으로 바꾼다. 먼저 `openssl x509 -in /edge/sp/secrets/dp/leafcert_0.pem -noout -enddate`로 만료일을 확인한 뒤 "만료 직전"으로 설정하는 것을 제안한다.
  - [누락] 스텝 #3 뒤에 시간 원복 스텝 추가를 제안한다: "`timedatectl set-ntp 1` > 시간 동기화 확인". Expected 초안은 "현재 시간으로 복구 되어야 함"이다.
- TC에만 있는 내용 (유지 권장): 인증서 손상·삭제 시 재발급 시나리오와 `[perform_simplereenroll] Certificate renewal completed successfully` 로그. SRS 반영을 제안한다.

## AGSRS-231 [SRS][SID1003] Device Provisioning 요청 (구형, 완료)
- 연결 TC: G2T-54
- REQ 커버리지: DPS Provisioning 요청 ✅ G2T-54 #2, #3

### G2T-54 [AC GEN2][Unified Edge Platform][Azure Communication] Device Provisioning 요청 — 판정: 양호
- 근거: 요청 로그(`Attempting device registration with DPS...` → `Device registration successful`)와 Azure Portal 등록 확인까지 구체적이다.

## AGSRS-232 [SRS][SID1003] TLS 1.2 이상 지원 (구형, 완료)
- 연결 TC: G2T-55
- REQ 커버리지: TLS 1.2 이상 연결 ✅ G2T-55 #1

### G2T-55 [AC GEN2][Unified Edge Platform][Azure Communication] TLS 1.2 이상 지원 — 판정: 양호
- 근거: `[I][AZ] TLS Version Check Result: Protocol : TLSv1.2` 로그로 SRS 요구를 직접 확인한다. Expected 문장도 "1.2 이상"으로 SRS와 일치한다.

## AGSRS-247 [SRS][SID1004] 최신 정보 Cloud sync (구형, 완료)
- 연결 TC: G2T-23
- REQ 커버리지: Cloud 연결 시 최신 RegisterMap 전달 ✅ G2T-23 #2, #3(재시작으로 확인) / 변경 시 전달 ❌(변경 후 재시작에 의존)

### G2T-23 [AC GEN2][Unified Edge Platform][DB Manager] 최신 정보 Cloud sync — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] 스텝 #1~#3의 Expected 칸이 비어 있고, 기대 결과가 Action 안에 섞여 있다. Expected로 옮기는 것을 제안한다. #2 초안은 "AZ 로그에 SyncRegisterMapRequest 송신이 출력 되어야 함", #3 초안은 "AZ 로그에 SyncRegisterMapSuccessResponse 수신이 출력 되어야 함"이다. Happy case 기준으로 ErrorResponse는 Fail로 본다.
  - [누락] 변경 시 전달: Cloud 연결을 유지한 채 register_map 값을 변경한 뒤, 재시작 없이 SyncRegisterMapRequest가 송신되는지 확인하는 스텝을 제안한다. DB 직접 수정으로도 전송이 트리거되는지는 [확인 필요].
  - [누락] Cloud 재연결 시 전달: 네트워크 분리 → 복구 후 SyncRegisterMapRequest가 송신되는지 확인하는 스텝을 제안한다(재시작과 구분되는 "연결 시" 케이스).
  - [확인 수단] 스텝 #1에 조회 명령을 추가하는 것을 제안한다: `docker exec -it ac_system_gen2 sqlite3 /edge/db/edge_storage.db "SELECT key FROM system_setting WHERE key='register_map';"`.
  - [불일치·확인 필요] TC는 02.00.07 기준(system_setting 테이블의 `register_map` key)으로 쓰였고, "향후 register_map 테이블로 분리 예정"이라고 적혀 있다. 현재 펌웨어의 저장 위치 확인이 필요하다.
- TC에만 있는 내용 (유지 권장): 버전별 저장 위치 메모와 "임시 방법" 주석.
- 참고: "아무 값이나 insert"하면 register map이 손상될 수 있으므로, 시험 전 값을 백업하고 시험 후 원복하는 단계를 두는 것이 좋다.

## AGSRS-481 [SRS][SID1004] Device info 시작 시점 정보 전달 (구형, 완료)
- 연결 TC: G2T-2318
- REQ 커버리지: 시작 시 device_info 로드 ✅ G2T-2318 #1 / 다른 모든 application의 수신 △(DM 로드 로그와 HMI 표시만 확인)

### G2T-2318 [AC GEN2][Unified Edge Platform][DB Manager] Device info 시작 시점 정보 전달 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [확인 수단] `[I][DM] DB initialization completed ...` 로그는 DM의 로드 완료를 보여 줄 뿐, 다른 앱이 수신했는지는 보여 주지 않는다. 앱 측 수신 로그나 device_info 값을 쓰는 앱 동작을 보조 확인으로 추가할 것을 제안한다. 확인 방법은 [확인 필요].
  - [구체화] 스텝 #2 Expected "정상적으로 표시"를 "DB 조회 결과와 같은 key/value가 표시"로 구체화하는 것을 제안한다. 비교 명령은 `docker exec -it ac_system_gen2 sqlite3 /edge/db/edge_storage.db "SELECT key, value, type FROM device_info;"`이다.
- TC에만 있는 내용 (유지 권장): Web HMI > DB Records 확인.

## AGSRS-480 [SRS][SID1004] Device info 초기화 (구형+요구사항 상세·TC 작성 정보 포함, 완료)
- 연결 TC: G2T-2392
- REQ 커버리지: 없는 key 추가 ✅ G2T-2392 #1~#3 / 이미 있는 key 값 유지 ✅ G2T-2392 #4~#6 / resetOnStart 항목 초기화 ✅ G2T-2392 #7~#9

### G2T-2392 [AC GEN2][Unified Edge Platform][DB Manager] Device info 초기화 — 판정: 보완 권장 (경미)
- 보완점 (기존 스텝 유지 전제):
  - [구체화] 스텝 #3, #5, #9 Action "docker-loader 재시작"에 SRS 명령 `systemctl restart docker-loader`를 명시하는 것을 제안한다.
  - [구체화] 스텝 #9 Action에 조회 명령(`... "SELECT key, value, type FROM device_info WHERE key='c_box_sn';"`)이 빠져 있다. 추가를 제안한다.
  - [구체화] 스텝 #9 Expected의 첫 문장 "type이 10으로 초기화"는 SRS PASS 기준과 초점이 다르다. SRS 기준은 "값이 TEST_RESET이 아니고 type은 10"이다. 첫 문장을 "c_box_sn 값이 TEST_RESET이 아니어야 함(type 10 유지)"으로 바꾸는 것을 제안한다. 기존 예시 `c_box_sn||10`은 유지한다.
  - [구체화] SRS 준비 항목의 "`database is locked`가 나오면 몇 초 뒤 재실행"을 스텝 #1 Data에 넣는 것을 제안한다.
- TC에만 있는 내용 (유지 권장): 스텝 #2의 삭제 직후 조회와 스텝 #8의 변경 직후 조회 같은 중간 확인 단계.

## AGSRS-479 [SRS][SID1004] Device info 테이블 생성 (구형+요구사항 상세·TC 작성 정보 포함, 완료)
- 연결 TC: G2T-2393
- REQ 커버리지: 테이블 구조 ✅ G2T-2393 #1 / 없을 때 초기 값으로 생성 ✅ G2T-2393 #2~#5 / 원복 ✅ G2T-2393 #6 / secure 항목을 `/edge/sp/db/edge_storage.db`에 생성 ❌

### G2T-2393 [AC GEN2][Unified Edge Platform][DB Manager] Device info 테이블 생성 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] SRS 2-3 기준에 맞춰 스텝 #5에 구조 재확인을 추가하는 것을 제안한다: `docker exec ac_system_gen2 sqlite3 /edge/db/edge_storage.db ".schema device_info"`. Expected는 "스텝 #1과 같은 정의"이다.
  - [누락] secure 항목: "`/edge/sp/db/edge_storage.db`의 device_info 테이블 존재 확인" 스텝을 제안한다. Expected 초안은 "securityLevel이 secure인 항목이 같은 구조로 존재해야 함"이다. 컨테이너에서 해당 경로에 접근할 수 있는지, 확인 대상 key가 무엇인지는 [확인 필요].
  - [구체화] SRS 준비 항목의 경고 "시험 중 device_info 전체(Engineer 비밀번호 등)가 초기값으로 바뀌므로 원복 필수"를 스텝 #2 Data에 넣는 것을 제안한다.
- TC에만 있는 내용 (유지 권장): 스텝 #3의 "rename 직후 `no such table` 확인".

## AGSRS-242 [SRS][SID1004] Configuration 테이블 생성 (구형, 완료)
- 연결 TC: G2T-255
- REQ 커버리지: 테이블 존재 ✅ G2T-255 #2 / 구조 id·value·timestamp·is_synced ❌ / 없을 때 생성 ❌

### G2T-255 [AC GEN2][Unified Edge Platform][DB Manager] Configuration 테이블 생성 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [누락] 구조: 스텝 #2 뒤에 "SSH > `docker exec -it ac_system_gen2 sqlite3 /edge/db/edge_storage.db ".schema configuration"`" 스텝 추가를 제안한다. Expected 초안은 "id(integer), value(text), timestamp(datetime), is_synced(integer) 열로 정의되어 있어야 함"이다.
  - [누락] 없을 때 생성: G2T-2393 #2~#6과 같은 패턴을 제안한다. 패턴은 rename → `systemctl restart docker-loader` 후 2분 대기 → `.schema configuration` 확인 → 원복이며, Expected 초안은 "configuration 테이블이 재생성 되어야 함"이다. 시험 중 기존 configuration 이력이 보이지 않는 점과 원복이 필수라는 점을 명시한다.
  - [구체화] 스텝 #1 Body가 비어 있다. G2T-82 #1과 같은 auth Body(auth_key/auth_secret/subject)를 쓰는지 명시하는 것을 제안한다.
- TC에만 있는 내용 (유지 권장): Postman API(`select_all_records`)로 조회하는 절차.

## AGSRS-240 [SRS][SID1004] System setting 변경 정보 전달 (구형, 완료)
- 연결 TC: G2T-2599, G2T-86
- REQ 커버리지: System setting 변경 시 다른 application에 전달 ✅ G2T-86 #1(Log Level 반영), G2T-2599 #1~#2(Site Setting을 MCU에서 Read) / "모든" application △(대표 앱으로만 확인)

### G2T-2599 [AC GEN2][Unified Edge Platform][DB Manager] Site setting 값 확인 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] 스텝 #1 Data에 변경 전 값과 변경 후 값을 명시하는 것을 제안한다.
  - [구체화] 스텝 #2 Expected "정상적으로 Read"를 "0x821F Read 값이 스텝 #1에서 변경한 Site Setting 값과 일치해야 함"으로 구체화하는 것을 제안한다. 값 인코딩(예: 코드값)은 [확인 필요].
  - [확인 수단] 보조로 DB 반영 확인을 제안한다: `docker exec -it ac_system_gen2 sqlite3 /edge/db/edge_storage.db "SELECT key, value, type FROM system_setting WHERE key='<site setting key>';"`. key 이름은 [확인 필요].
- TC에만 있는 내용 (유지 권장): SPI Addr 0x821F Read로 하위 장치 반영 여부를 확인하는 방식.

### G2T-86 [AC GEN2][Unified Edge Platform][DB Manager] System setting 변경 정보 전달 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] Expected의 `changed_records`를 실제 로그 전체 문구(출력 앱 태그 포함)로 적는 것을 제안한다. 문구는 [확인 필요].
  - [구체화] 변경 대상과 관찰 로그를 명시하는 것을 제안한다. 예: "Edge Runtime: Info → Debug 변경 시 `handler_noti_watchdog From: <app_name>` 로그가 출력되기 시작해야 함". 근거는 G2T-22 #1의 같은 절차와 로그다.
- TC에만 있는 내용 (유지 권장): "HA(Host Agent)는 docker 밖에 있어 DB 변경 영향을 받지 않음" 메모. SRS의 "모든 application" 범위에 이 예외를 반영할 것을 제안한다.

## AGSRS-233 [SRS][SID1004] DB 파일 관리 (구형, 완료)
- 연결 TC: G2T-62
- REQ 커버리지: `/edge/db/`에 DB 파일 생성 ✅ G2T-62 #1

### G2T-62 [AC GEN2][Unified Edge Platform][DB Manager] DB 파일 관리 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [확인 수단] 스텝 #1 Action에 확인 명령이 없다. `docker exec ac_system_gen2 ls -la /edge/db/` 추가를 제안한다. Expected는 기존대로 `edge_storage.db`, `iothub_messages.db` 존재이다.
- TC에만 있는 내용 (유지 권장): 생성 파일명 목록(edge_storage.db, iothub_messages.db). SRS 반영을 제안한다.
- 참고: G2T-50에서 Queue 테이블 위치를 edge_storage.db로 적은 것과 이 TC의 iothub_messages.db가 어긋나는지 함께 확인할 것을 권한다.

## AGSRS-234 [SRS][SID1004] System setting 테이블 생성 (구형, 완료)
- 연결 TC: G2T-63
- REQ 커버리지: 테이블 존재와 key/value/type 레코드 구조 ✅ G2T-63 #2(API 응답 필드로 간접 확인) / 없을 때 초기 값으로 생성 ❌

### G2T-63 [AC GEN2][Unified Edge Platform][DB Manager] System setting 테이블 생성 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [누락] 없을 때 생성: G2T-2393 #2~#6 패턴(`system_setting` rename → `systemctl restart docker-loader` 후 2분 대기 → 조회 → 원복) 추가를 제안한다. Expected 초안은 "system_setting 테이블이 정해진 초기 값으로 재생성 되어야 함"이다. 확인할 key와 초기 값은 [확인 필요]. 시험 중 timezone 등 설정이 초기화되므로 원복이 필수라는 점을 명시한다.
  - [구체화] 보조로 `.schema system_setting` 확인을 제안한다. Expected 초안은 "key, value, type 열로 정의"이다.
  - [구체화] 스텝 #1 Body가 비어 있다. G2T-82 #1과 같은 auth Body를 쓰는지 명시하는 것을 제안한다.
- TC에만 있는 내용 (유지 권장): Postman API 조회와 응답 예시.

## AGSRS-235 [SRS][SID1004] Persistent state 테이블 생성 (구형, 완료)
- 연결 TC: G2T-64
- REQ 커버리지: 테이블 존재와 key/value/type 구조 ✅ G2T-64 #2(간접) / 없을 때 초기 값으로 생성 ❌

### G2T-64 [AC GEN2][Unified Edge Platform][DB Manager] Persistent state 테이블 생성 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [누락] 없을 때 생성: G2T-2393 #2~#6 패턴(`persistent_state` rename → `systemctl restart docker-loader` 후 2분 대기 → 조회 → 원복) 추가를 제안한다. Expected 초안은 "persistent_state 테이블이 정해진 초기 값으로 재생성 되어야 함"이다. 예시 key는 `persistence_list_sync_flag`이고, 초기 값은 [확인 필요].
  - [구체화] 보조로 `.schema persistent_state` 확인을 제안한다.
  - [구체화] 스텝 #1 Body가 비어 있다. G2T-82 #1과 같은 auth Body를 쓰는지 명시하는 것을 제안한다.
- TC에만 있는 내용 (유지 권장): Postman API 조회와 응답 예시.

## AGSRS-236 [SRS][SID1004] System setting 초기화 (구형, 완료)
- 연결 TC: G2T-82
- REQ 커버리지: 필요 key가 없을 때 재시작 시 초기 값 insert ❌(현재 TC는 테이블 조회만 함)

### G2T-82 [AC GEN2][Unified Edge Platform][DB Manager] System setting 초기화 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [누락] 스텝 #2 뒤에 G2T-2392 #1~#3 패턴 추가를 제안한다:
    - "SSH > 특정 key 삭제 `docker exec -u 0 ac_system_gen2 sqlite3 /edge/db/edge_storage.db "DELETE FROM system_setting WHERE key='log_level_bc';"`" / Expected "조회 결과 없음"
    - "`systemctl restart docker-loader` 후 2분 대기 > `docker exec ac_system_gen2 sqlite3 /edge/db/edge_storage.db "SELECT key, value, type FROM system_setting WHERE key='log_level_bc';"`" / Expected "삭제된 key가 초기 값으로 재생성 되어야 함 (`log_level_bc|<초기값>|1`)". 예시 key는 G2T-63 응답에 있는 key를 골랐고, 초기 값은 [확인 필요].
  - [구체화] 스텝 #2 Expected "정상적으로 출력"은 SRS 동작을 확인하지 못한다. 위 스텝을 추가한 뒤 #2는 "삭제 전 값 기록" 용도로 쓰는 것을 제안한다.
- 참고: 스텝 #2의 URL 표시는 192.168.10.20인데 링크는 192.168.10.8을 가리킨다. 스텝 #1 Body에 auth_secret이 평문으로 들어 있다.

## AGSRS-237 [SRS][SID1004] Persistent state 초기화 (구형, 완료)
- 연결 TC: G2T-83
- REQ 커버리지: 필요 key가 없을 때 재시작 시 초기 값 insert ❌(현재 TC는 테이블 조회만 함)

### G2T-83 [AC GEN2][Unified Edge Platform][DB Manager] Persistent state 초기화 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [누락] 스텝 #2 뒤에 G2T-2392 #1~#3 패턴 추가를 제안한다:
    - "`DELETE FROM persistent_state WHERE key='persistence_list_sync_flag';`(쓰기는 `-u 0`)" / Expected "조회 결과 없음"
    - "`systemctl restart docker-loader` 후 2분 대기 > `SELECT key, value, type FROM persistent_state WHERE key='persistence_list_sync_flag';`" / Expected "초기 값으로 재생성 되어야 함 (`persistence_list_sync_flag|<초기값>|1`)". 예시 key는 G2T-64 응답에 있는 key를 골랐고, 초기 값은 [확인 필요].
  - [구체화] 스텝 #2 Expected "정상적으로 출력"은 SRS 동작을 확인하지 못한다. 위 스텝을 추가한 뒤 #2는 "삭제 전 값 기록" 용도로 쓰는 것을 제안한다.
- 참고: G2T-82와 같다(URL 표시와 링크 불일치, auth_secret 평문).

## AGSRS-238 [SRS][SID1004] System setting 시작 시점 정보 전달 (구형, 완료)
- 연결 TC: G2T-84
- REQ 커버리지: 시작 시점에 System setting을 다른 앱이 전달 받음 ✅ G2T-84 #2(Log Level 유지와 실제 로그 출력으로 간접 확인)

### G2T-84 [AC GEN2][Unified Edge Platform][DB Manager] System setting 시작 시점 정보 전달 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] 스텝 #1에 변경 대상 앱과 레벨을 명시하는 것을 제안한다(예: Edge Runtime → Debug). 스텝 #2 Expected 초안은 "재부팅 후 `handler_noti_watchdog From: <app_name>` Debug 로그가 계속 출력되어야 함"이다. 근거는 G2T-22 #1이다.
  - [구체화] 스텝 #2 "EMS 재부팅" 방법(`docker stop ac_system_gen2` 또는 보드 재부팅)을 명시하는 것을 제안한다.
  - [확인 수단] 보조로 `[I][DM] DB initialization completed: all system_settings, persistent_states, and device_info are loaded` 로그 확인을 제안한다(G2T-85와 동일).
  - [누락] 시험 후 Log Level 원복 스텝을 제안한다.
- TC에만 있는 내용 (유지 권장): Log Level 유지로 앱 반영을 확인하는 방식.

## AGSRS-239 [SRS][SID1004] Persistent state 시작 시점 정보 전달 (구형, 완료)
- 연결 TC: G2T-85
- REQ 커버리지: 시작 시점 로드 ✅ G2T-85 #1 / 다른 모든 application의 수신 △(DM 로드 로그만 확인)

### G2T-85 [AC GEN2][Unified Edge Platform][DB Manager] Persistent state 시작 시점 정보 전달 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [확인 수단] TC Data의 "현재 로그만 확인 가능 추후 보완 예정"에 해당한다. G2T-84처럼 앱에 반영된 결과로 확인하는 스텝을 제안한다. 초안은 "persistent_state 값 변경 > 컨테이너 재시작 > 해당 값을 쓰는 앱의 동작/화면에 값 유지"이다. 대상 key와 확인 화면은 [확인 필요].
- TC에만 있는 내용 (유지 권장): DM 초기화 완료 로그 확인.

## AGSRS-241 [SRS][SID1004] Persistent state 변경 정보 전달 (구형, 완료)
- 연결 TC: G2T-87
- REQ 커버리지: 값 변경 시 다른 모든 application에 전달 ❌(대체 TEST로 저장·조회만 확인)

### G2T-87 [AC GEN2][Unified Edge Platform][DB Manager]  Persistent state  변경 정보 전달 — 판정: 확인 필요
- 보완점 (기존 스텝 유지 전제):
  - [불일치·확인 필요] TC가 "(대체용 TEST)"로 Basic Setting의 저장과 새로고침 유지만 확인하므로, SRS 핵심인 "변경 정보를 다른 앱에 전달"을 검증하지 않는다. Basic Setting이 persistent_state 테이블에 저장되는지도 TC에 적혀 있지 않다. 근거: TC 경로가 "web → energy dispatcher → db manager → db 저장"으로만 적혀 있다.
  - [확인 수단] 대상 key가 확인되면 DB 반영 확인을 제안한다: `docker exec -it ac_system_gen2 sqlite3 /edge/db/edge_storage.db "SELECT key, value, type FROM persistent_state WHERE key='<key>';"`. Expected 초안은 "변경한 값으로 저장되어야 함"이다.
  - [확인 수단] G2T-86의 `changed_records`와 같은 변경 전달 로그가 persistent_state에도 있으면 보조 확인으로 추가한다. 문구는 [확인 필요].
  - [구체화] 스텝 #2 Expected "임의 값"을 구체 항목과 변경 값으로 적는 것을 제안한다.
- TC에만 있는 내용 (유지 권장): Apply 시와 Page load 시의 데이터 흐름 설명.

## AGSRS-246 [SRS][SID1004] history 정보 전달 (구형, 완료)
- 연결 TC: G2T-90
- REQ 커버리지: 버전별 관리와 Cloud 연결 시 모든 history 전달 ✅ G2T-90 #1 / 변경 시 전달 ❌ / 서버 응답 확인 ❌

### G2T-90 [AC GEN2][Unified Edge Platform][DB Manager] history 정보 전달 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] 스텝 #1의 강제 insert 명령을 명시하는 것을 제안한다. sqlite3 `INSERT INTO configuration (...)` 형태이고, 열은 AGSRS-242 기준 id·value·timestamp·is_synced이다. 정확한 명령은 [확인 필요].
  - [구체화] Expected에 서버 응답 확인 추가를 제안한다. 초안은 "AZ 로그에 SyncConfigurationRequest 송신 후 성공 응답 수신"이다. 응답 메시지명은 G2T-23의 SyncRegisterMapSuccessResponse로 미루어 비슷할 것으로 보이나 [확인 필요].
  - [확인 수단] 전송 후 `is_synced` 값 변화를 sqlite3 `SELECT id, is_synced FROM configuration;`로 확인하는 것을 보조로 제안한다. 기대 값은 [확인 필요].
  - [누락] 변경 시 전달: Cloud 연결을 유지한 상태에서 configuration을 변경할 때 SyncConfigurationRequest가 송신되는지 확인하는 스텝을 제안한다. 트리거 방법은 [확인 필요].
- TC에만 있는 내용 (유지 권장): 첨부 configuration example을 쓰는 방식.

## AGSRS-321 [SRS][SID1001] Application 실행 (구형, 완료)
- 연결 TC: G2T-18
- REQ 커버리지: Core Container Application 실행 ✅ G2T-18 #3, #4

### G2T-18 [AC GEN2][Unified Edge Platform][Edge Runtime] Application 실행 — 판정: 양호
- 근거: `[I][ER] Spawn App`/`app_fork` 로그와 `ps | grep edge` 프로세스 목록으로 실행을 구체적으로 확인한다. 필수 앱 목록(Data)은 경험 기반 내용이라 유지 권장.

## AGSRS-322 [SRS][SID1001] Configuration 기반 Project Application 실행 (구형, 완료)
- 연결 TC: G2T-19
- REQ 커버리지: "UniEP, P2X, GEN4 등 다양한 Project의 Application 관리" — 앱 실행·감시·종료 ✅ G2T-19 #1~#5 / Configuration(프로젝트별 설정)에 따른 실행 ❌

### G2T-19 [AC GEN2][Unified Edge Platform][Edge Runtime] Configuration 기반 Project Application 실행 — 판정: 확인 필요
- 보완점 (기존 스텝 유지 전제):
  - [불일치·확인 필요] SRS는 "다양한 Project 앱 관리"라는 추상적 문장뿐이다. TC는 G2T-18(#1~#2), G2T-24/22(#3), G2T-27(#4~#5)과 겹치고, TC에도 "중복, 검토 필요"라고 적혀 있다. 제목의 "Configuration 기반" 동작, 즉 프로젝트별 앱 목록 설정에 따라 실행 대상이 정해지는지를 확인하는 스텝은 없다. SRS 보강 필요 가능.
  - [누락] 초안: "`docker exec -it ac_system_gen2 ls /edge/app/files/edge_runtime/` > 프로젝트별 applist conf 확인" / Expected "conf에 정의된 Project Application이 실행되어야 함(`ps | grep edge` 결과와 일치)". 프로젝트별 conf 파일명은 [확인 필요]. G2T-21에서 `uniep_applist.conf` 위치를 근거로 했다.
- TC에만 있는 내용 (유지 권장): watchdog 재부팅 로그 `[I][ER] Reboot Now!!! Requested by edge_runtime, {"reason":"watchdog"}`와 cleanup 로그.
- 참고: 스텝 #4와 #5는 같은 `mosquitto_pub` 명령을 두 번 실행한다.

## AGSRS-323 [SRS][SID1001] 순서별 Application 실행 및 의존성 보장 (구형, 완료)
- 연결 TC: G2T-21
- REQ 커버리지: 지정 순서대로 실행 ✅ G2T-21 #2, #3 / 순서 변경 반영 ✅ G2T-21 #4, #5

### G2T-21 [AC GEN2][Unified Edge Platform][Edge Runtime] 순서별 Application 실행 및 의존성 보장 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] 스텝 #5 Data에 실제로 바꾼 order(예: 3번과 4번 앱 교체)를 적고, Expected 로그 예시가 그 order와 일치하는지 대응시키는 것을 제안한다. 현재 예시 로그는 어떤 수정의 결과인지 알 수 없다.
  - [누락] 스텝 #5 뒤에 원복 스텝을 제안한다: "`/edge/devapp/files/uniep_applist.conf` 삭제 > 컨테이너 재시작" / Expected "기본 order로 실행 되어야 함". 이 단계가 없으면 변경된 order가 다음 시험에 남는다.
- TC에만 있는 내용 (유지 권장): order 수정 규칙(1·2 고정, 빈 번호 불가, 중복 시 무작위)과 devapp 복사 메커니즘. SRS 반영을 제안한다.

## AGSRS-324 [SRS][SID1001] Heartbeat 메시지 수신 (구형, 완료)
- 연결 TC: G2T-22
- REQ 커버리지: 3초 주기 HeartBeat 수신 △ G2T-22 #1, #3(Expected 없음 또는 모호) / 3회(9초) 미수신 시 타임아웃 △ G2T-22 #2(Expected 모호) / 문제 시 Container Reboot △ G2T-22 #5, #6(Expected 없음)

### G2T-22 [AC GEN2][Unified Edge Platform][Edge Runtime] Heartbeat 메시지 수신 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] 스텝 #1 Expected가 비어 있다. "각 앱별 `handler_noti_watchdog From: <app_name>` 로그가 출력 되어야 함" 추가를 제안한다.
  - [구체화] 스텝 #3 Expected "3초마다 체크"에 확인 방법을 넣는 것을 제안한다. 초안은 "스텝 #1 로그의 같은 앱 timestamp 간격이 약 3초"이다.
  - [구체화] 스텝 #2 Expected "타임아웃 로그"를 구체화하는 것을 제안한다. 초안은 "kill 후 약 9초(3회) 내 `[I][ER] Reboot Now!!! Requested by edge_runtime, {"reason":"watchdog"}` 출력"이다. 근거는 G2T-19 #3이다. 별도의 타임아웃 로그 문구는 [확인 필요].
  - [구체화] 스텝 #5 Expected가 비어 있다. "Core Container가 재부팅 되어야 함 * `Reboot Now!!!` 로그 * `docker ps`에서 컨테이너 재시작(Up 시간 초기화) 확인" 추가를 제안한다.
  - [누락] 스텝 #5, #6 뒤에 원복 스텝을 제안한다: "`/edge/devapp/bin`에 넣은 빈 파일 삭제 > 컨테이너 재시작" / Expected "모든 앱 정상 실행(`App is ready`)".
- TC에만 있는 내용 (유지 권장): `total_app_size`/`uniep_application_size` Debug 로그 확인, ps/kill과 devapp 빈 파일을 이용한 이상 유발 방법.

## AGSRS-325 [SRS][SID1001] Ready 알림 대기 타임아웃 처리 (구형, 완료)
- 연결 TC: G2T-24
- REQ 커버리지: db mgr ready 10초 대기 후 Reboot ✅ G2T-24 #2, #3 / 앱 총 ready 60초 대기 후 Reboot ❌(#3이 db_manager와 같은 방법이라 총 60초 케이스를 구분하지 못함)

### G2T-24 [AC GEN2][Unified Edge Platform][Edge Runtime] Ready 알림 대기 타임아웃 처리 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] 스텝 #1 Expected에 로그 문구를 추가하는 것을 제안한다. 초안은 "각 앱의 `[I][xx] App is ready` 로그 출력"이고, 근거는 G2T-21 #5이다.
  - [구체화] 스텝 #2 Expected가 비어 있다. "컨테이너 재실행 후 약 10초 내 Reboot 되어야 함 (journalctl timestamp로 확인)" 추가를 제안한다. 로그 문구(reason)는 [확인 필요].
  - [누락] 앱 총 60초: 스텝 #3 뒤에 "db_manager가 아닌 앱(예: energy_dispatcher)을 같은 방법으로 빈 파일로 대체 > 컨테이너 재실행" 스텝을 제안한다. Expected 초안은 "약 60초 후 Reboot 되어야 함"이다.
  - [누락] 원복 스텝을 제안한다: "`/edge/devapp/bin`의 빈 파일 삭제 > 컨테이너 재시작".
- TC에만 있는 내용 (유지 권장): devapp 빈 파일로 ready 미수신을 유발하는 방법.

## AGSRS-326 [SRS][SID1001] 모든 앱 Ready 알림 전송 (구형, 완료)
- 연결 TC: G2T-26
- REQ 커버리지: All apps ready 시 모든 앱에 IPC Message 전송 △ G2T-26 #2(로그 형식 미정) / 성공 시 LED 녹색 ✅ G2T-26 #3 / 실패 시 LED 빨간색 ✅ G2T-26 #4

### G2T-26 [AC GEN2][Unified Edge Platform][Edge Runtime] 모든 앱 Ready 알림 전송 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [확인 수단] 스텝 #2 Data "로그 형식 확인 필요"에 대해, Edge Runtime IPC가 mosquitto를 쓰므로(G2T-27의 `emsp/edge_runtime/...` 토픽) 보조 확인으로 `mosquitto_sub -h localhost -t 'emsp/edge_runtime/#' -v`에서 All Apps Ready 메시지를 확인하는 방법을 제안한다. 정확한 토픽과 로그 문구는 [확인 필요].
  - [구체화] 스텝 #1 Action을 "SSH > `journalctl -f` 실행 상태에서 EMS+ 보드 부팅"으로 확인 수단과 함께 적는 것을 제안한다.
  - [누락] 스텝 #4 뒤에 원복 스텝을 제안한다: "`/edge/devapp/bin`의 빈 파일 삭제 > 컨테이너 재실행" / Expected "LED 녹색 복귀".
- TC에만 있는 내용 (유지 권장): devapp 빈 파일로 실패를 유발하는 방법.

## AGSRS-327 [SRS][SID1001] 재부팅 요청 수행 (구형, 완료)
- 연결 TC: G2T-27
- REQ 커버리지: 종료 요청 수신 시 앱 정상 종료 ✅ G2T-27 #1 / 재부팅 정보 기록 ✅ G2T-27 #2(내용 기준 없음) / 컨테이너 재부팅 실행 ❌

### G2T-27 [AC GEN2][Unified Edge Platform][Edge Runtime] 재부팅 요청 수행 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] 스텝 #2 Action에 `cat /edge/log/reboot_info.txt`를 명시하고, Expected를 "요청 reason(`test_restart`)과 요청 시각이 기록 되어야 함"으로 구체화하는 것을 제안한다. 파일 형식과 호스트/컨테이너 경로 구분은 [확인 필요].
  - [누락] 컨테이너 재부팅: 스텝 #2 뒤에 "`docker ps` / journalctl 확인" 스텝 추가를 제안한다. Expected 초안은 "컨테이너가 재시작되고 각 앱 `App is ready` 로그가 다시 출력 되어야 함"이다. 재부팅 로그는 G2T-19 #3 형식으로 미루어 `[I][ER] Reboot Now!!! Requested by ..., {"reason":"test_restart"}`로 예상되나 [확인 필요].
- TC에만 있는 내용 (유지 권장): `mosquitto_pub` request_reboot 토픽을 이용한 요청 방법과 cleanup 로그(`EnergyDispatcher cleanup`).
