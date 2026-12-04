# 03-uep-update-adapter-web 점검 결과
- TC 32건 / SRS 32개 / 양호 6 · 보완 권장 23 · 확인 필요 3
- 그룹 요약:
  - SRS 32개 모두 구형 형태다(REQ ID 없음, 상태 `완료`). SID1006(Update Adapter) SRS는 대부분 "Test Case Example"을 담고 있고, TC가 이를 거의 그대로 옮겨 커버리지는 높다. 대신 **확인 수단(어떤 로그·파일·명령으로 보는지)**이 비어 있는 스텝이 많다.
  - SID1009(Web Interface) TC는 curl 기반 실측 출력이 있어 구체적이다. 다만 SRS 요구 문장 중 **일부 축만 확인**하는 경우가 반복된다. 예: CORS는 Method만 보고 Origin은 보지 않음, Injection은 SQL/Body만 봄, JWT는 readonly 권한만 봄, 종료 거절은 503만 확인함.
  - Expected가 비었거나 "정상 동작/정상 가능"처럼 모호한 TC: G2T-74, G2T-105, G2T-107 #1, G2T-110 #4, G2T-112, G2T-58 #1, G2T-59.
  - SRS 간 상충과 TC 중복: AGSRS-281(컨테이너 재생성 없음)은 AGSRS-284/288(신규 컨테이너 전환·교체)과 상충한다. G2T-76과 G2T-111은 같은 시뮬레이션 스크립트 스텝을 쓴다. G2T-80 #2와 G2T-108 #2는 같은 RSA 서명 실패 케이스다.
  - 참고: G2T-56, G2T-58은 Action에 `auth_secret` 평문이 있다. TC Data와 SRS의 "외부 저장·공유 금지" 문구와 맞지 않는다.

## AGSRS-285 [SRS][SID1006] 네트워크 장애 복구 지원 (구형, 완료)
- 연결 TC: G2T-105
- REQ 커버리지: 업데이트 중 네트워크 장애 시 재시도 ✅ G2T-105 #2 (재시도 확인 수단 없음) / 중단 없이 진행 ✅ G2T-105 #2

### G2T-105 네트워크 장애 복구 지원 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] 스텝 #1에는 Expected가 없다. 같은 상황을 다루는 AGSRS-289 예시("OTA 업데이트 중 네트워크 단절 시 재시도 처리")의 기대 결과를 넣는다. Expected 초안: "다운로드 실패가 감지되고 ADU Agent가 재시도 상태로 전환됨"
  - [구체화] 스텝 #1 Action에 단절 시점과 방법을 적는다. 초안: "Cloud(ADU) > FW 업데이트 다운로드 중 LAN 케이블 분리(네트워크 강제 단절)". 정확한 단절 방법은 [확인 필요]
  - [구체화] 스텝 #2 Expected에 완료 판정 기준을 더한다. AGSRS-289 "결과 상태 보고" 예시 기준 초안: "ADU 포털에서 업데이트 결과 Succeeded 표시, installedUpdateId가 신규 버전으로 기록, 디바이스 Idle 복귀"
  - [확인 수단] 재시도가 실제로 일어났는지 볼 수단이 없다. ADU Agent 로그에서 재시도 흔적을 확인하는 스텝 추가를 제안한다. 로그 경로와 문구는 [확인 필요]
- TC에만 있는 내용 (유지 권장): "중단 없이 정상적으로 FW 업데이트 완료"를 최종 기준으로 둔 것. AGSRS-285 문장과 일치하므로 유지한다. AGSRS-289 예시는 "재시도 또는 실패 상태로 전환"까지 허용하므로 두 SRS의 기대 수준이 약간 다르다.

## AGSRS-292 [SRS][SID1006] 리소스 제한 (구형, 완료)
- 연결 TC: G2T-106
- REQ 커버리지: 리소스 정상 시 install 진행 ✅ #5 / 디스크 부족 중단 ✅ #3, #6 / 메모리 부족 중단 ✅ #4, #7 / 동시 부족 ✅ #8 / result.json 기록 ✅ #9 / 설정 파일 기반 임계값 ✅ #2, #10

### G2T-106 리소스 제한 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] 스텝 #3, #4 Action에는 result.json 예시만 있고, 어떤 조건으로 업데이트를 수행하는지가 없다. 초안: "/etc/adu-resource-limit.conf의 MIN_DISK_KB(또는 MIN_MEM_KB)를 현재 가용량보다 높게 설정한 뒤 업데이트 수행 > result.json 확인"
  - [확인 수단] 스텝 #5~#9에 result.json을 확인하는 명령이 없다. 초안: "`cat <work-folder>/result.json`으로 step, resultCode, extendedResultCode, resultDetails 확인". work-folder는 Import Manifest `--result-file` 인자를 따르며 [확인 필요]
  - [구체화] 스텝 #5 Expected "리소스 검사 통과 로그가 기록됨"에는 로그 문구가 없다. SRS에도 없으므로 문구는 [확인 필요]
  - [불일치·확인 필요] 스텝 #6 Expected는 "download / install / apply 단계가 실행되지 않음"이다. 그런데 스텝 #3·#9는 `step: install`로 기록되고, 스텝 #7(메모리)은 "install 및 이후 단계 미실행"이다. 근거: SRS 예시 자체가 디스크와 메모리 케이스를 다르게 서술한다. 검사가 install 단계에 있다면 download는 이미 수행됐을 수 있다. 실제 검사 시점(download 전인지 install 전인지)을 개발에 확인할 필요가 있다. SRS 보강 필요 가능.
- TC에만 있는 내용 (유지 권장): 스텝 #1 `df`/`MemAvailable` 사전 확인, 스텝 #2 conf 설정 예시, 스텝 #3·#4의 실제 코드(resultCode 905001/905002, extendedResultCode 90500101/90500201, resultDetails 문구). SRS에는 코드 값이 없으므로 SRS 반영을 제안한다.
- 참고: 스텝 #1·#2 출력은 개발 PC(`ywrasidebian11`) 기준이다. 실물 장비에서는 실측값을 기준으로 임계값을 정해야 한다.

## AGSRS-291 [SRS][SID1006] 중단, 이어받기, 재시작 지원 (구형, 완료)
- 연결 TC: G2T-107
- REQ 커버리지: 시스템 재시작으로 중단 후 동일 워크플로우 이어받기 ✅ #2~#5 / 네트워크 장애로 중단 후 이어받기 ❌ (G2T-105는 AGSRS-285에 연결되어 재시도만 확인)

### G2T-107 중단, 이어받기, 재시작 지원 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [누락] 네트워크 장애 케이스: 스텝 #5 뒤에 다음을 추가한다.
    - Action 초안: "* {{.swu}} 이미지 기반 ADU 업데이트 배포 후, 다운로드 중 네트워크 단절 > 복구"
    - Expected 초안: "동일 WorkflowId로 이어받기 또는 재시작되어 설치가 완료된다"
  - [확인 수단] 스텝 #3 "동일 WorkflowId 재인식"을 무엇으로 확인하는지 없다. 재부팅 전후 ADU Agent 로그의 workflowId 값을 비교하는 방법을 제안한다. 로그 경로와 문구는 [확인 필요]
  - [확인 수단] 스텝 #4 "재 다운로드 없이"의 근거를 둔다. 초안: "다운로드 단계 로그에 재다운로드가 없거나, result.json resultCode 502(kDownloadSkippedFileExists, AGSRS-279 코드표)가 기록됨". 실제로 어느 코드가 기록되는지는 [확인 필요]
- TC에만 있는 내용 (유지 권장): "다운로드 중 강제 재부팅" 시나리오와 "재사용 가능한 파일 보존" 확인. SRS 본문에는 시나리오가 없으므로 SRS 반영을 제안한다.

## AGSRS-286 [SRS][SID1006] .swu 파일 서명 및 암호화 적용 (구형, 완료)
- 연결 TC: G2T-108
- REQ 커버리지: RSA 서명·AES 암호화 정상 .swu로 업데이트 성공 ❌ / RSA 서명 검증 실패 차단 ✅ #2 / AES 키 불일치 실패 ✅ #3 / 암호화 미적용 .swu 정책 위반 ❌ / 서명 정상·payload 변조 실패 ⚠️ (G2T-80 #3에서 유사 확인)

### G2T-108 .swu 파일 서명 및 암호화 적용 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [누락] 정상 케이스: 스텝 #1 뒤에 다음을 추가한다.
    - Action 초안: "RSA 서명 및 AES 암호화가 정상 적용된 .swu 파일로 업데이트 시도 > EMS+ 로그 확인"
    - Expected 초안: "서명 검증 및 복호화 오류 없이 업데이트가 완료되고 버전이 변경되어야 함"
  - [누락] SRS에 명시된 예외 케이스: 스텝 #3 뒤에 다음을 추가한다.
    - Action 초안: "AES 암호화가 적용되지 않은 .swu 파일로 업데이트 시도 > EMS+ 로그 확인"
    - Expected 초안: "보안 정책 위반(암호화 미적용) 로그가 출력되며 업데이트가 진행되지 않아야 함". 실제 로그 문구는 [확인 필요]
- TC에만 있는 내용 (유지 권장): Web HMI Update 페이지로 로컬 업데이트하는 경로, 실제 SWUpdate 오류 로그 문구(`swupdate_rsa_verify.c ... EVP_DigestVerifyFinal failed`, `swupdate_decrypt_openssl.c ... bad decrypt`). SRS 예시에는 로그 문구가 없으므로 SRS 반영을 제안한다.

## AGSRS-290 [SRS][SID1006] Azure IoT Hub 연동 지원 (구형, 완료)
- 연결 TC: G2T-109
- REQ 커버리지: adu 모듈 자동 생성 ✅ #1 / Module Identity로 IoT Hub 연결 ✅ #2 / Health Check ✅ #3 / Import Manifest 기반 트리거 수신 ✅ #4 / 단계별 원격 업데이트 ✅ #5

### G2T-109 Azure IoT Hub 연동 지원 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [불일치·확인 필요] 스텝 #2 Expected는 두 로그가 모두 나와야 하는 것처럼 읽힌다("아래와 같은 로그가 확인된다"). SRS는 "아래 로그 중 하나 이상 확인됨"이다. `Successfully re-authenticated`는 재인증 시에만 나올 수 있으므로 SRS 쪽 조건이 타당해 보인다. 문구를 "아래 로그 중 하나 이상 확인된다"로 구체화하는 안을 개발과 확인한다.
  - [확인 수단] 스텝 #3 Health Check 통과와 Running 상태를 어떻게 보는지 없다(SRS에도 없음). 확인 명령이나 로그는 [확인 필요]
- TC에만 있는 내용 (유지 권장): 없음 (SRS 예시와 동일)

## AGSRS-289 [SRS][SID1006] OTA 업데이트 지원 (구형, 완료)
- 연결 TC: G2T-110
- REQ 커버리지: ADU OTA 정상 수행 ✅ #1 / Import Manifest 등록 ✅ #2 / 전송 경로 ✅ #3 / 네트워크 단절 재시도 ⚠️ #4 (Action·Expected 미비) / 결과 상태 보고 ✅ #5 / 실패 시 Restore ✅ #6 / 이력 관리 ✅ #7 / 그룹 배포 ✅ #8

### G2T-110 OTA 업데이트 지원 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] 스텝 #4 Action에는 제목만 있다. 기대 결과는 Data 칸에 있고 Expected 칸은 비어 있다.
    - Action에 SRS 문장을 넣는다: "OTA 업데이트 다운로드 중 네트워크 연결 강제 단절"
    - Expected에는 현재 Data 내용(다운로드 실패 감지 / 재시도 또는 실패 상태 전환 / 복구 후 재개 또는 재시도)을 넣는다.
  - [구체화] 스텝 #6 Action에 Install/Apply 실패를 어떻게 일으키는지가 없다. 방법은 [확인 필요]. 예를 들어 G2T-80 #4처럼 스크립트를 변조한 .swu를 쓸 수 있는지 확인한다.
  - [구체화] 스텝 #5 Expected "installedUpdateId가 디바이스에 정상 기록됨": 배포한 Import Manifest의 Provider/Name/Version과 일치하는지 확인하는 문구 추가를 제안한다(스텝 #2와 연결).
- TC에만 있는 내용 (유지 권장): 없음 (SRS 예시 8건과 동일)

## AGSRS-287 [SRS][SID1006] Script Manifest 단계별 상태 검증 (구형, 완료)
- 연결 TC: G2T-111
- REQ 커버리지: microsoft/script:1 핸들러·Script Manifest 기반 전체 흐름 ❌ (TC는 로컬 시뮬레이션 스크립트를 단계별로 실행) / is-installed 901 ✅ #1 / download 500 ✅ #2 / install 600 ✅ #3 (docker pull 확인 ❌) / apply 700 ✅ #4

### G2T-111 Script Manifest 단계별 상태 검증 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [누락] Script Manifest 기반 전체 흐름: 스텝 #4 뒤에 다음을 추가한다.
    - Action 초안: "ADU 포털에서 microsoft/script:1 핸들러를 사용하는 Import Manifest로 업데이트 배포"
    - Expected 초안: "is-installed → download → install → apply가 순차 자동 실행되고, result.json이 901 → 500 → 600 → 700 순으로 갱신되어야 함"
  - [구체화] 스텝 #3 Expected에 SRS의 "install 단계에서 docker pull 동작이 정상 수행됨"을 추가한다. 실제 배포에서 확인하며, 시뮬레이션 스크립트로 확인 가능한지는 [확인 필요]
- TC에만 있는 내용 (유지 권장): simulation-script2.sh로 단계별 `.done` 파일과 result.json을 확인하는 방법. G2T-76과 스텝이 거의 같으므로 G2T-111은 ADU 배포 흐름 쪽으로 차별화하는 안을 제안한다.

## AGSRS-288 [SRS][SID1006] 업데이트 스크립트 재사용성 확보 (구형, 완료)
- 연결 TC: G2T-112
- REQ 커버리지: ADU 방식 업데이트 ✅ #2 / 로컬(SWU) 방식 업데이트 ✅ #1 / 동일 스크립트를 수정 없이 사용 ❌ (동일 파일 사용 조건 없음)

### G2T-112 업데이트 스크립트 재사용성 확보 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] 스텝 #1, #2 Data에 "동일한 .swu 파일(동일 업데이트 스크립트 포함)을 수정 없이 사용"을 명시한다. 이것이 SRS 핵심 조건이다.
  - [구체화] 스텝 #1 Expected "정상적으로 가능 해야 함"을 SRS 기준으로 바꾼다. 초안: "업데이트 스크립트가 수정 없이 실행되고 docker pull 및 컨테이너 교체가 수행되며, result.json이 지정 경로에 생성되어야 함"
  - [구체화] 스텝 #2 Expected 초안: "ADU Manifest에서 스크립트가 호출되고 aduc_result.json이 생성되며, ADU UpdateState가 Succeeded 또는 Idle로 전환되어야 함"
- TC에만 있는 내용 (유지 권장): 로컬 업데이트 경로(SRS는 `swupdate -i update.swu` 명령 예시). TC 방식을 유지하고, SRS 명령은 보조 경로로 둔다.

## AGSRS-277 [SRS][SID1006] Docker Load 및 Pull 지원 (구형, 완료)
- 연결 TC: G2T-74
- REQ 커버리지: Pull 방식 ✅ #1 / Load 방식 ✅ #2 / Handler 스크립트 분리 운영 ✅ #1·#2(`--mode pull/load`)

### G2T-74 Docker Load 및 Pull 지원 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] 스텝 #1, #2 Expected가 "해당 플로우가 정상 동작 된다"뿐이다. 기대 결과는 Action 안에 있다. Action 안의 "기대 결과" 목록을 Expected로 옮긴다.
  - [구체화] "result.json에 install 성공 상태 코드가 기록됨"에 AGSRS-279 코드표 값을 넣는다. install 성공은 `resultCode: 600`, apply 성공은 `resultCode: 700`이다.
  - [확인 수단] 스텝 #2 "로컬 이미지로 컨테이너 이미지가 등록됨"의 확인 명령으로 "`docker images`로 대상 이미지와 태그 확인"을 제안한다. 스텝 #1 pull 결과도 같은 방법으로 볼 수 있다.
- TC에만 있는 내용 (유지 권장): 없음 (SRS 예시와 동일, 예시 파일 첨부)

## AGSRS-278 [SRS][SID1006] 외부 컨테이너 진행 상태 모니터링 (구형, 완료)
- 연결 TC: G2T-75

### G2T-75 외부 컨테이너 진행 상태 모니터링 — 판정: 양호
- 근거: SRS 예시 2건(WebSocket 연결 유지, 0% → 100% 진행률 수신)과 1:1로 일치한다. WebSocket 접속 주소는 SRS에도 없어 비교 대상이 아니다.

## AGSRS-279 [SRS][SID1006] 진행 단계별 result.json 생성 및 결과 저장 (구형, 완료)
- 연결 TC: G2T-76
- REQ 커버리지: 단계별 result.json 생성 ✅ #1~#4 / 상태 코드 901·500·600·700 ✅ #1~#4 / 정상 업데이트 시 순차 기록·전체 흐름 완료 ❌ (단계를 각각 따로 시뮬레이션)

### G2T-76 진행 단계별 result.json 생성 및 결과 저장 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [누락] 순차 흐름: 스텝 #4 뒤에 다음을 추가한다.
    - Action 초안: "Test Script를 ACTIONS 4단계(is-installed, download, install, apply)=true로 편집 > Script 실행"
    - Expected 초안: "4개 `.done` 파일이 생성되고 result.json이 901 → 500 → 600 → 700 순으로 갱신되어 최종 `step: apply`, `resultCode: 700`이 기록되어야 함". 스크립트가 다중 true를 지원하는지는 [확인 필요]
- TC에만 있는 내용 (유지 권장): simulation-script2.sh의 단계별 `.done` 파일 확인과 `--work-folder /edge/log` 경로 지정. SRS 예시 경로는 `/tmp/adu_test/result.json`이지만 인자로 지정하는 값이므로 차이 없음.

## AGSRS-280 [SRS][SID1006] 디바이스 HW 호환성 검사 (구형, 완료)
- 연결 TC: G2T-77

### G2T-77 디바이스 HW 호환성 검사 — 판정: 양호
- 근거: SRS 예시 2건(모델 일치 시 허용, 불일치 시 차단·result.json 오류 코드·install/apply 미실행)과 Expected가 동일하다. 오류 코드 값은 SRS에도 정의되어 있지 않다.

## AGSRS-281 [SRS][SID1006] 기존 컨테이너 및 볼륨 데이터 보존 (구형, 완료)
- 연결 TC: G2T-78
- REQ 커버리지: 기존 컨테이너 유지 ✅ #1 / Docker Volume 데이터 보존 ✅ #1, #2

### G2T-78 기존 컨테이너 및 볼륨 데이터 보존 — 판정: 확인 필요
- 보완점 (기존 스텝 유지 전제):
  - [불일치·확인 필요] 스텝 #1 Expected는 "실행 중이던 컨테이너가 중단되지 않음 / 컨테이너 재생성 없이 업데이트"이다. 이는 AGSRS-281 문장과 일치한다. 그러나 다른 SRS와 연결 TC는 컨테이너 교체를 전제로 한다.
    - AGSRS-284(G2T-81 #2): "신규 컨테이너 준비 완료 후 컨테이너 전환"
    - AGSRS-288: "docker pull → container 교체 → cleanup"
    - 근거: 세 SRS가 모두 SID1006·완료 상태라 어느 쪽이 최신인지 본문만으로 판단할 수 없다. 실제 업데이트 시 컨테이너 ID가 바뀌는지 개발에 확인하고, 필요하면 AGSRS-281을 보강한다(SRS 보강 필요 가능).
  - [확인 수단] 스텝 #2 데이터 무결성을 어떻게 비교하는지 없다(SRS에도 없음). 초안: "업데이트 전후 Volume 내 테스트 파일을 `md5sum`으로 비교". 장비 셸에서 쓸 수 있는지는 [확인 필요]
- TC에만 있는 내용 (유지 권장): 없음 (SRS 예시와 동일)

## AGSRS-282 [SRS][SID1006] 업데이트 진행률 실시간 확인 (구형, 완료)
- 연결 TC: G2T-79
- REQ 커버리지: progress socket으로 실시간 진행률 ✅ #1 / RUN·SUCCESS·DONE 상태 메시지 ✅ #1 / WebSocket 방식 ⚠️ (G2T-75에서 확인)

### G2T-79 업데이트 진행률 실시간 확인 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [확인 수단] 스텝 #1 Action "장비 로그 확인"이 어떤 로그인지 불명확하다. SRS 전제 조건인 "progress socket(`/tmp/swupdateprog`) 활성화 상태"를 Action에 넣는다. Update Monitor 로그를 보는 위치와 명령은 [확인 필요]
- TC에만 있는 내용 (유지 권장): 없음 (SRS 예시와 동일)

## AGSRS-283 [SRS][SID1006] 무결성 검증 지원 (구형, 완료)
- 연결 TC: G2T-80

### G2T-80 무결성 검증 지원 — 판정: 양호
- 근거: SRS 예시 4건(정상, 서명 변조, SHA256 불일치, 스크립트 변조)과 1:1로 일치하고 Expected도 같다. 필요하면 #2 "서명 검증 실패 로그"에 G2T-108 #2의 실측 로그 문구를 넣어 구체화할 수 있다.

## AGSRS-284 [SRS][SID1006] 컨테이너 기반 배포 (구형, 완료)
- 연결 TC: G2T-81

### G2T-81 컨테이너 기반 배포 — 판정: 양호
- 근거: SRS 예시 3건과 1:1로 일치하고, #2는 `docker ps` 반복 모니터링 수단(TC 고유, 유지 권장)도 있다. AGSRS-281과의 컨테이너 유지/전환 상충은 G2T-78 항목을 참고한다.

## AGSRS-663 [SRS][SID1009] 종료 요청 시 API·WebSocket 요청 거절 (구형, 완료)
- 연결 TC: G2T-2422
- REQ 커버리지: HTTP 503 ✅ #1 / `Retry-After: 60` 헤더 ❌ / 응답 본문 거절 사유 문구 ⚠️ #1 (문구 미기재) / WebSocket 거절 응답·연결 종료 ❌ / 재부팅 후 정상 동작 ❌

### G2T-2422 SHUTDOWN APPLICATION 중에 API 호출 거절 확인 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] 스텝 #1 Expected에 SRS 수용 기준을 넣는다.
    - 기준: "HTTP 503, `Retry-After: 60` 헤더, 응답 본문에 `Service is shutting down and no longer accepts requests.`"
    - 확인 명령 초안: `curl -k -i https://<IP>:9112/health | grep -E "HTTP/\|Retry-After\|shutting down"`
  - [누락] WebSocket 거절: 스텝 #1 뒤에 다음을 추가한다.
    - Action 초안: "* MPU Reboot 수행 직후 WebSocket 메시지(토큰 발급 포함) 전송"
    - Expected 초안: "`errorCode: ERROR`와 거절 사유로 응답하고 열린 연결이 닫혀야 함"
    - WebSocket 클라이언트와 접속 주소는 [확인 필요]
  - [누락] 재부팅 후 정상 동작: 마지막에 다음을 추가한다.
    - Action 초안: "* 재부팅 완료 후 동일 API(`GET /health`) 재호출"
    - Expected 초안: "503이 아닌 평소 응답이 반환되어야 함". 토큰 없이 호출하면 G2T-39처럼 401일 수 있다.
- TC에만 있는 내용 (유지 권장): 없음

## AGSRS-399 [SRS][SID1002] Log Level Control (구형, 완료)
- 연결 TC: G2T-28
- REQ 커버리지: 어플리케이션별 단계 지정·조작 ✅ #1 / 단계별 표시(DEBUG·INFO·WARNING·ERROR 필터링) ❌ / INFO 기본값 ❌

### G2T-28 Log Level Control — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [누락] 단계별 표시: 스텝 #1 뒤에 다음을 추가한다.
    - Action 초안: "특정 어플리케이션 Log Level을 ERROR로 변경 후 로그 확인 > DEBUG로 변경 후 로그 확인"
    - Expected 초안: "ERROR 설정 시 DEBUG/INFO 로그가 출력되지 않고, DEBUG 설정 시 로그 레벨 표기 `[D]`가 있는 로그가 출력되어야 함". 레벨 표기 형식은 G2T-57 로그 예시 `[D][WI]`를 참고했고, 나머지 레벨 표기는 [확인 필요]
  - [누락] 기본값: "초기 상태의 Log Level이 INFO(Default)로 표시되어야 함" 확인 스텝 추가를 제안한다.
  - [구체화] Expected "저장 된다"의 확인 방법(재접속 또는 재부팅 후 설정 유지 여부)은 [확인 필요]
- TC에만 있는 내용 (유지 권장): Web HMI Service 탭 > Log Level 경로

## AGSRS-249 [SRS][SID1009] HSTS (구형, 완료)
- 연결 TC: G2T-35

### G2T-35 HSTS — 판정: 양호
- 근거: SRS의 helmet HSTS 설정(maxAge 1년, includeSubDomains, preload)을 실제 응답 헤더 문자열로 확인한다. SRS는 "HTTP 서버 지원 삭제"를 대안으로 제시하므로 HTTP 접속 확인은 필수가 아니다.

## AGSRS-250 [SRS][SID1009] XSS (구형, 완료)
- 연결 TC: G2T-36
- REQ 커버리지: 필터링 또는 Sanitizing ⚠️ (TC 예시 응답에 `<script>` 원문이 그대로 포함) / Response Content-Type application/json ✅ #1

### G2T-36 XSS — 판정: 확인 필요
- 보완점 (기존 스텝 유지 전제):
  - [불일치·확인 필요] SRS 첫 문장은 "XSS 방지 필터링 또는 Sanitizing 처리"이다. 그런데 TC Expected 예시 응답은 `body`·`context`에 `"<script>alert(1)</script>"`를 원문 그대로 반환한다. 근거: SRS 둘째 문장(JSON 응답이라 DOM에 포함되지 않음)을 대응책으로 볼 수도 있다. 원문 반사를 허용하는 것이 현재 정책인지 개발에 확인한다. 허용한다면 SRS 첫 문장을 보강한다(SRS 보강 필요 가능).
  - [구체화] Expected 목록에 TC 예시 응답에 이미 있는 `X-Content-Type-Options: nosniff` 헤더 확인을 추가한다. JSON 응답을 HTML로 해석하지 않게 하는 근거다.
- TC에만 있는 내용 (유지 권장): `/auth/token` 대상 실측 요청·응답 예시

## AGSRS-251 [SRS][SID1009] Rate Limit (구형, 완료)
- 연결 TC: G2T-37
- REQ 커버리지: 최대 요청 수 초과 시 제한 ✅ #1 / "단위 시간" 기준(시간 경과 후 해제) ❌

### G2T-37 Rate Limit — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] Expected에 한도 값을 넣는다. 초안: "601번째 요청부터 429 반환 (한도 600회/60초)". 근거: TC 출력 `Rate limited at request #601`, G2T-47 응답 헤더 `RateLimit-Policy: 600;w=60`
  - [누락] 단위 시간: 스텝 #1 뒤에 다음을 추가한다.
    - Action 초안: "429 발생 후 60초(`RateLimit-Reset` 값) 대기 > 동일 API 1회 재요청"
    - Expected 초안: "429가 아닌 응답이 반환되어야 함"
- TC에만 있는 내용 (유지 권장): 650회 요청 테스트 스크립트와 실측 출력

## AGSRS-252 [SRS][SID1009] Content-Type 검증 (구형, 완료)
- 연결 TC: G2T-38
- REQ 커버리지: 허용 외 MIME 거부 ✅ #1~#3 / 허용 MIME(application/json) 수용 ❌

### G2T-38 Content-Type 검증 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [누락] 허용 타입 수용(Happy case): 스텝 #3 뒤에 다음을 추가한다.
    - Action 초안: `curl -X POST https://<IP>:9112/health -H "Content-Type: application/json" -d '{}' -k -i 2>&1 | grep "HTTP"`
    - Expected 초안: "415가 아닌 응답이 반환되어야 함 (토큰 없이 호출 시 401 등)"
- TC에만 있는 내용 (유지 권장): text/plain, application/xml, text/html 3종 거부 확인

## AGSRS-253 [SRS][SID1009] TLS 1.3 (구형, 완료)
- 연결 TC: G2T-39
- REQ 커버리지: TLS 1.3 지원 ✅ #2 / TLS 1.0·1.1·1.2 비활성 ✅ #2 / SSLv3 비활성 ❌

### G2T-39 TLS 1.3 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [누락] SRS가 명시한 SSLv3 비활성 확인이 없다. 테스트 스크립트에 SSLv3 항목을 추가하거나 별도 확인 스텝을 둔다. 사용하는 curl/openssl이 SSLv3를 지원하는지에 따라 방법이 달라지므로 [확인 필요]
  - [구체화] 스텝 #2 Data 출력의 "TLS 1.0: Connected (HTTP 000)"는 연결된 것처럼 읽힌다. Expected에 "HTTP 000 = 핸드셰이크 실패(연결 거부)"라는 해석을 한 줄 넣는다.
- TC에만 있는 내용 (유지 권장): 버전별 연결 테스트 스크립트

## AGSRS-254 [SRS][SID1009] SSL 암호화 스위트 (구형, 완료)
- 연결 TC: G2T-41
- REQ 커버리지: 안전한 암호화 스위트 ✅ #1 (TLS_AES_256_GCM_SHA384) / ECDHE 기반 키 교환(Forward Secrecy) ⚠️ (TLS 1.3이면 (EC)DHE가 전제지만 TC에서 직접 확인하지 않음)

### G2T-41 SSL 암호화 스위트 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [확인 수단] SRS가 명시한 ECDHE 키 교환을 보조로 확인한다. 초안: "`openssl s_client -connect <IP>:9112 -tls1_3`의 `Server Temp Key`(예: X25519/ECDH) 확인, 또는 최신 curl `-v`의 `SSL connection using` 줄에 표시되는 키 교환 그룹 확인". 실행 환경에서 쓸 수 있는 도구는 [확인 필요]
- TC에만 있는 내용 (유지 권장): curl `-v` 기반 TLS 버전·Cipher 확인

## AGSRS-255 [SRS][SID1009] CORS (구형, 완료)
- 연결 TC: G2T-42
- REQ 커버리지: 필요한 메서드만 허용 ✅ #1 / 필요한 도메인(Origin)만 허용·불필요 Origin 차단 ❌

### G2T-42 CORS — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [누락] Origin 차단: 스텝 #1 뒤에 다음을 추가한다.
    - Action 초안: `curl -k -i -X OPTIONS https://<IP>:9112/health -H "Origin: https://not-allowed.example" -H "Access-Control-Request-Method: GET"`
    - Expected 초안: "허용되지 않은 Origin에 대해 `Access-Control-Allow-Origin` 헤더가 반환되지 않아야 함"
    - 허용 Origin 목록은 [확인 필요]
- TC에만 있는 내용 (유지 권장): 메서드별 허용·차단 테스트 스크립트와 실측 로그

## AGSRS-256 [SRS][SID1009] Injection 공격 방지 (구형, 완료)
- 연결 TC: G2T-43
- REQ 커버리지: SQL Injection(Body) ✅ #1 / Command Injection ❌ / Query 데이터 유효성 검증 ❌

### G2T-43 Injection 공격 방지 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [누락] Command Injection: 스텝 #1 뒤에 다음을 추가한다.
    - Action 초안: `curl -s -i "https://<IP>:9112/auth/token" -X POST -H "Content-Type: application/json" -d '{"auth_key": "x; ls /", "auth_secret": "x", "subject": "x$(id)"}' -k`
    - Expected 초안: "4XX 응답이며 응답 본문에 명령 실행 결과가 포함되지 않아야 함"
  - [누락] Query 검증:
    - Action 초안: "Query Parameter에 Injection 문자열(예: `?id=1' OR '1'='1`) 포함 요청"
    - Expected 초안: "4XX 응답". 대상 API는 [확인 필요]
  - [구체화] 스텝 #1의 401은 단순 인증 실패와 구분되지 않는다. "응답 본문에 DB 오류 메시지나 쿼리 문자열이 노출되지 않아야 함"을 추가한다.
- TC에만 있는 내용 (유지 권장): `/auth/token` 대상 SQL Injection 실측 요청

## AGSRS-257 [SRS][SID1009] 경로 순회 공격 방지 (구형, 완료)
- 연결 TC: G2T-47

### G2T-47 경로 순회 공격 방지 — 판정: 양호
- 근거: URL·Query·Export·Null Byte 4개 유형의 상대 경로 접근이 모두 4XX로 차단되는 것을 실측 출력으로 확인해 SRS 요구를 충족한다. TC 고유 내용이며 유지 권장.

## AGSRS-258 [SRS][SID1009] JWT 토큰 검증 (구형, 완료)
- 연결 TC: G2T-56
- REQ 커버리지: JWT로 API 권한 검증 ✅ #2, #3 (readonly) / 권한 수준별 토큰 발급(Admin, 양산 라인, 마켓용) ⚠️ readonly만 확인 / 토큰 없음·무효 토큰 거부 ❌

### G2T-56 JWT 토큰 검증 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [누락] 권한 수준별 토큰: 스텝 #3 뒤에 Admin(`admin`), 양산 라인(`qcells-factory`, G2T-58 사용), 마켓용 토큰 발급 스텝을 추가한다. 권한별 허용·차단 API 확인 스텝도 추가한다. 각 auth_key와 권한별 허용 API 목록은 [확인 필요]
  - [누락] 토큰 미포함과 무효 토큰 요청:
    - Action 초안: "Authorization 헤더 없이(또는 임의 문자열 토큰으로) `/health/system` 호출"
    - Expected 초안: "HTTP 401 Unauthorized"
  - [구체화] 스텝 #2는 허용 API인데 Expected가 "401 외의 Error(405)"이다. 정상 메서드로 호출해 200을 받는 형태로 바꿀 수 있는지 [확인 필요]. 발급 토큰 payload의 `read:health`·`read:system:status` 권한을 근거로 GET 호출을 검토한다.
- TC에만 있는 내용 (유지 권장): readonly 토큰의 허용 API(405)와 비허용 API(401) 구분 확인
- 참고: Action에 `auth_secret` 평문이 있다. Data의 "외부 저장 금지" 문구와 맞지 않는다.

## AGSRS-259 [SRS][SID1009] 로깅 보안 (구형, 완료)
- 연결 TC: G2T-57
- REQ 커버리지: 개인정보(password, credit card) 마스킹 ✅ #1 / 인증 토큰 노출 방지 ❌

### G2T-57 로깅 보안 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [누락] 인증 토큰: 스텝 #1 뒤에 다음을 추가한다.
    - Action 초안: "* Bearer 토큰으로 API 호출 후 WI 로그 확인"
    - Expected 초안: "로그에 JWT 토큰, `auth_secret` 값이 평문으로 출력되지 않아야 함"
  - [구체화] 스텝 #1 Action에 로그를 발생시키는 방법을 넣는다. 초안: "G2T-58과 같은 방식으로 `/publish/db_manager/upsert_records`에 `password: <값>`, 카드번호 형태 값을 upsert". 로그 예시가 `emsp/db_manager/web_interface/req/upsert_records` publish 로그라는 점이 근거다. 로그 확인 위치는 [확인 필요]
- TC에만 있는 내용 (유지 권장): 마스킹 결과 로그 예시 (SRS Test method와 동일)

## AGSRS-260 [SRS][SID1009] MQTT-HTTP Bridge 지원 (구형, 완료)
- 연결 TC: G2T-58
- REQ 커버리지: HTTP 요청을 MQTT로 전달 후 HTTP 응답 ✅ #2 / correlation ID 기반 Message Mapping ⚠️ (응답 매핑 확인 항목이 명시되지 않음)

### G2T-58 MQTT-HTTP Bridge 지원 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] 스텝 #1 Expected가 비어 있다. 초안: "`httpStatus: 200`, `data.token` 발급" (G2T-56 #1 응답 형식 참고)
  - [구체화] 스텝 #2 Expected에 매핑 확인 항목을 적는다. 초안: "`data.requestTarget: db_manager`, `data.requestService: select_all_records`, `data.responseMessage.db: edge_storage.db`로 요청과 응답이 매핑되어야 함"
  - [불일치·확인 필요] 응답이 `httpStatus: 200`인데 `data.errorCode: 400`이다. SRS 예시도 같다. 정상 응답에서 errorCode 400이 의도된 값인지 확인이 필요하다.
- TC에만 있는 내용 (유지 권장): `qcells-factory` 키로 토큰 발급(SRS 예시는 `admin`). TC 쪽이 권한 체계 도입 후 기준일 수 있어 유지한다.
- 참고: Action에 `auth_secret` 평문이 있다. 스텝의 "외부 공유 금지" 문구와 맞지 않는다.

## AGSRS-261 [SRS][SID1009] MQTT Disconnect 시 Error Response 처리 (구형, 완료)
- 연결 TC: G2T-59
- REQ 커버리지: 브로커 정지 시 500/101 ❌ / 브로커 SIGSTOP 시 503/105 ❌ / 무응답 target 시 503/106 ❌ / 에러 로그 ❌ / 브로커 재기동 후 자동 재연결 ❌

### G2T-59 MQTT Disconnect 시 Error Response 처리 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [누락] 스텝 #1은 "TEST 스크립트 첨부 (추후 수정예정)"뿐이고 Expected가 없다. 메모 "(JWT 토큰 검증 결과 잘 나오면 됨)"도 SRS 내용과 관계가 없다. SRS Test method 기준으로 아래 스텝을 추가한다. 브로커 컨테이너/프로세스 이름과 정지·재기동 명령은 [확인 필요]
    1. Action "Access Token 발급 (G2T-58 #1과 동일)" / Expected "`httpStatus: 200`, 토큰 발급"
    2. Action "MQTT 브로커 정지 > `/publish/db_manager/select_all_records` 호출" / Expected "HTTP 500/101 응답, 에러 로그 출력"
    3. Action "브로커 재기동 후 `kill -STOP <브로커 PID>`로 일시정지 > 동일 API 호출" / Expected "HTTP 503/105 응답, 에러 로그 출력" (확인 후 `kill -CONT <PID>`)
    4. Action "응답하지 않는 target으로 `/publish/<target>/<service>` 호출" / Expected "HTTP 503/106 응답, 에러 로그 출력". 대상 target은 [확인 필요]
    5. Action "브로커 재기동 후 동일 API 재호출" / Expected "자동 재연결되어 정상 응답(`httpStatus: 200`)"
  - "500/101" 표기가 HTTP 상태와 errorCode 중 무엇을 뜻하는지는 [확인 필요]
- TC에만 있는 내용 (유지 권장): 없음

## AGSRS-262 [SRS][SID1009] API 문서 제공 적용 (구형, 완료)
- 연결 TC: G2T-60
- REQ 커버리지: Swagger 등 문서 서버 제공 ✅ #1 (URL 불일치) / API가 명세대로 구현 ⚠️ (Expected가 요구 문장 그대로)

### G2T-60 API 문서 제공 적용 — 판정: 확인 필요
- 보완점 (기존 스텝 유지 전제):
  - [불일치·확인 필요] 문서 URL이 다르다. TC는 `https://<IP>:9112/api/docs/`, SRS Test method는 `https://<IP>:9112/api-docs/`이다. 근거: 둘 다 IP만 다르고 갱신 시점을 판단할 근거가 없다. 현재 펌웨어에서 열리는 경로를 확인하고, TC나 SRS 중 한쪽을 맞춘다.
  - [구체화] Expected가 SRS 요구 문장을 반복할 뿐이다. 초안:
    - "Swagger 문서 페이지가 표시되어야 함"
    - "`/auth/token`, `/health`, `/publish/{target}/{service}` 등 endpoint가 목록에 표시되어야 함"
    - "문서에서 요청 실행 시 문서에 정의된 응답 형식(httpStatus/meta/data)으로 응답해야 함"
    - endpoint 이름은 이 그룹의 다른 TC(G2T-36, G2T-56, G2T-58)에서 사용한 경로를 근거로 했다.
- TC에만 있는 내용 (유지 권장): 없음
