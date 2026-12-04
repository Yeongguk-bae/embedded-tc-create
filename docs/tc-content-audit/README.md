# 기존 TC ↔ SRS 내용 점검 (2026-12-04)

`/Gen2 - Embedded`에 있는 **사람이 작성한 TC**를 연결 SRS(AGSRS) 본문과 비교해 **TC 내용 보완점**을 정리했다. 읽기 전용 점검이며 Jira·Xray는 수정하지 않았다.

- **기준**: 제목·필드·링크 같은 형식 규칙은 이미 맞춰져 있어 점검하지 않았다. SRS 대비 내용(REQ 커버리지, Expected 구체성, 확인 수단, 불일치)만 봤다.
- **기존 TC 유지**: 오래된 SRS와 경험 기반 TC가 많아 기존 스텝은 그대로 두고 **추가·구체화만** 제안했다. TC에만 있는 내용은 "유지 권장"으로, TC와 SRS가 다르면 TC를 바로 고치지 않고 "확인 필요"(어느 쪽이 최신인지)로 남겼다.
- **새로 제안한 스텝**은 실험실 규칙(실물 운전, 주입 금지, 전력 한도, 장비 셸 도구 제한)을 따른다.

## 대상

| 구분 | 건수 | 비고 |
|---|---|---|
| `/Gen2 - Embedded` 전체 TC | 431 | Xray, 하위 폴더 포함 (2026-12-04 조회) |
| AI 생성 TC (제외) | 32 | 설명에 `AI 생성 TC` 표시 |
| 사람이 작성한 TC | 399 | |
| └ SRS 연결 TC (**점검 대상**) | 342 | SRS 234개 |
| └ SRS 연결 없음 (비교 제외) | 57 | Intergration Test 41, Sanity Check 10, 최상위 폴더 4, Long Term 2 (아래 목록) |

## 판정 요약

| 판정 | 건수 | 의미 |
|---|---|---|
| 양호 | 64 | SRS 요구가 모두 확인되고 Expected도 구체적 |
| 보완 권장 | 224 | 누락 요구·모호한 Expected·확인 수단 누락 |
| 확인 필요 | 54 | SRS와 TC가 다르거나 SRS가 낡아 기준으로 쓰기 어려움 |

| 대분류 | TC | 양호 | 보완 권장 | 확인 필요 |
|---|---|---|---|---|
| Unified Edge Platform | 100 | 16 | 72 | 12 |
| WebHMI | 76 | 32 | 37 | 7 |
| Software Update Lifecycle, Recovery & Audit Management | 69 | 4 | 45 | 20 |
| Log | 42 | 7 | 29 | 6 |
| Cloud and Mobile Communication | 16 | 1 | 11 | 4 |
| Energy Control | 13 | 0 | 13 | 0 |
| System | 11 | 2 | 6 | 3 |
| External Interface | 6 | 1 | 4 | 1 |
| Performance and Stability | 4 | 1 | 2 | 1 |
| Interface | 3 | 0 | 3 | 0 |
| Security | 2 | 0 | 2 | 0 |

> 대분류는 TC가 있는 Xray 폴더 기준이다 (예: `Diagnosis` 제목 TC 2건은 `Log` 폴더에 있어 Log로 집계).

## 상세 보고서 (그룹별)

| 파일 | 범위 | TC | 양호 | 보완 권장 | 확인 필요 |
|---|---|---|---|---|---|
| [01-uep-azure-db-runtime](01-uep-azure-db-runtime.md) | UEP: Azure communication, DB Manager, Edge Runtime | 32 | 3 | 27 | 2 |
| [02-uep-connectivity-host-log](02-uep-connectivity-host-log.md) | UEP: Flexible connectivity, Host Service, Local communication, System Log | 36 | 7 | 22 | 7 |
| [03-uep-update-adapter-web](03-uep-update-adapter-web.md) | UEP: UniEP Update Adapter, Web Interface | 32 | 6 | 23 | 3 |
| [04-webhmi-system-management](04-webhmi-system-management.md) | WebHMI: System management | 38 | 23 | 14 | 1 |
| [05-webhmi-etc](05-webhmi-etc.md) | WebHMI: 나머지 중분류 | 38 | 9 | 23 | 6 |
| [06-sw-update-a](06-sw-update-a.md) | SW Update: Logging·EMS/MPU·Backup/Rollback·MCU/MI/CBOX·OTA Download | 31 | 2 | 19 | 10 |
| [07-sw-update-b](07-sw-update-b.md) | SW Update: 나머지 중분류 (PCS/BMS, Remote, Site Orchestration, Trigger, USB 등) | 38 | 2 | 26 | 10 |
| [08-log](08-log.md) | Log | 42 | 7 | 29 | 6 |
| [09-cmc-energy-control](09-cmc-energy-control.md) | Cloud and Mobile Communication, Energy Control | 29 | 1 | 24 | 4 |
| [10-system-interface-etc](10-system-interface-etc.md) | System, External Interface, Interface, Performance and Stability, Security | 26 | 4 | 17 | 5 |

각 파일은 SRS 단위로 연결 TC를 묶고, TC마다 판정·보완점(`[누락]`/`[구체화]`/`[확인 수단]`/`[불일치·확인 필요]`)·TC에만 있는 내용(유지 권장)을 적었다.

같은 내용을 다른 형식으로도 제공한다.

| 파일 | 내용 |
|---|---|
| [`tc-content-audit_20261204.xlsx`](tc-content-audit_20261204.xlsx) | 시트 `요약` / `TC별 점검`(TC 1건 = 1행, 판정·보완 유형별 건수·보완점·유지 권장·근거, 필터) / `SRS별 커버리지` / `SRS 보강 후보` / `비교 제외 TC` |
| [`tc-content-audit_20261204.docx`](tc-content-audit_20261204.docx) | 이 README + 그룹별 상세 10개를 목차와 함께 한 문서로 합침 |

## 공통 패턴

1. **SRS 대부분이 구형이다.** 234개 중 요구사항 ID가 있는 신규 SRS는 19개뿐이다 (Energy Control SID06xx 12, WebHMI 7. WebHMI는 `REQ-SIDxxxx-nn` 대신 `BIS-01` 같은 ID). 나머지는 요구 문장·SRS 안의 TC 절 단위로 비교했다. 1~3줄짜리 SRS는 TC가 사실상 기준 역할을 한다.
2. **Expected가 비었거나 모호하다** ("정상 동작해야 함", "정상적으로 출력 되어야 함", "확인된다"). 가장 많은 보완점이다. SRS 수용 기준·로그 문구·값을 넣는 구체화를 제안했다.
3. **SRS 복사형 TC는 확인 수단이 빠져 있다.** SRS의 TC 절이나 "테스트 절차"를 옮긴 TC(SW Update, Host Service, Update Adapter)는 커버리지는 높지만 어떤 로그·파일·토픽·명령으로 보는지, 변수(`$CACHE_ROOT` 등) 정의가 없다.
4. **SRS 요구 중 대표 항목 하나만 확인한다.** 예: Ethernet Static만(DHCP 없음), CAN 250k·FD만, CORS Method만, 업로드는 "Blob 업로드"까지만(경로 `/{log_type}/{YYYY}/{MM}/`·로컬 폴더 변화 없음).
5. **고정 캡처 값이 Expected에 있다.** 특정 빌드의 BUILD_DATE·IP·JSON이 기대값으로 적혀 있어 "실측 값과 일치" 같은 비교 기준으로 바꾸는 것을 제안했다.
6. **"추후 보완 예정"이 남은 TC**: Data에 "실제 테스트 후 보완 예정"이 남아 있다 (Log 1464·1451·1457, CMC 1458·1459·1460 등).
7. **TC가 SRS보다 최신·상세한 경우가 많다.** 구현 티켓(EWP) 기반 TC, 실패 유도법(`docker stop`, `kill -9`, `spidev` rename), 실측 로그를 가진 TC는 유지 권장이며 **SRS 반영 제안** 대상이다.
8. **실험실 규칙 참고 사항** (주목적 아님): 장비 셸 `jq` 사용(OTA G2T-2395·2396·2397·2431·2432, Wi-Fi G2T-1955), `docker exec` 없는 `sqlite3`(G2T-1456·2721), 평문 비밀번호·`auth_secret` 기재(G2T-2390, 56, 58, 82, 83), 둥근 따옴표(G2T-2816).

## SRS 보강이 필요해 보이는 SRS

TC를 고치기보다 **SRS를 먼저 최신화**해야 비교할 수 있는 경우다.

| SRS | 내용 |
|---|---|
| AGSRS-457 | 본문 비어 있음 (G2T-2603, G2T-345) |
| AGSRS-477, AGSRS-496 | 본문 비어 있음. 개발 답변 코멘트가 사실상 기준 |
| AGSRS-59 | 본문이 이미지뿐 |
| AGSRS-304 | 상세가 Confluence로 넘어가는데 링크 없음 (LED 색·주기 대조 불가) |
| AGSRS-517 | 본문 한 줄. PASS 기준이 코멘트에만 있고 토픽이 TC와 다름 |
| AGSRS-516 | `eol_10min.csv`·IPC 방식 기술. 코멘트에서 1초·1분 파일로 변경됨, TC는 웹 API |
| AGSRS-509 ↔ AGSRS-661 | "업로드 후 삭제" vs `uploaded` 폴더 보관·최우선 삭제 |
| AGSRS-281 ↔ AGSRS-284/288 | 컨테이너 재생성 없음 vs 신규 컨테이너 전환·교체 |
| AGSRS-328, 329 | `result.json`·`stepCode` 기술. 실제는 `last_update.json` |
| AGSRS-569, 571 | 요구사항 절과 내장 TC 절이 서로 다름 (resume 기준, SAS refresh 횟수) |
| AGSRS-662 | `needs_manual`·재시도 상한 TBD vs TC `needs_manual_recovery`·상한 3 |
| AGSRS-467 | 토픽 `noti/update/#` vs 실제 `emsp/all/update_monitor/noti/#` |
| AGSRS-173, 174, 178 | 범용 문구 혼재 (모터 출력, `firmware.bin`, `/media/sd-xxx`) |
| AGSRS-299 | hostapd(AP) 관리 SRS인데 연결 TC 4건은 Wi-Fi 클라이언트 시험 |
| AGSRS-373 | ModemManager·D-Bus 기술, TC는 quectel-cm·sys_manager |
| AGSRS-319 | 24h rotation 기술, TC는 old machine-id 폴더 삭제 |
| AGSRS-530 | 원격 업데이트 기술, TC는 Web HMI 업데이트 |
| AGSRS-367 | 모뎀 모델이 TC와 다름 |
| AGSRS-519, 520, 474 | "외주 개발"·"Draft" 상태 문구, 비교 기준으로 약함 |
| AGSRS-525 | CMD-02 Factory Reset에 연결 TC 없음 (TC 누락) |

## 확인 필요 TC (54건)

SRS와 TC가 다르거나 SRS가 낡아 판단이 필요한 TC다. 사유는 상세 파일에 있다.

| TC | 제목 | 상세 |
|---|---|---|
| G2T-87 | [AC GEN2][Unified Edge Platform][DB Manager]  Persistent state  변경 정보 전달 | [01-uep-azure-db-runtime](01-uep-azure-db-runtime.md) |
| G2T-19 | [AC GEN2][Unified Edge Platform][Edge Runtime] Configuration 기반 Project Application 실행 | [01-uep-azure-db-runtime](01-uep-azure-db-runtime.md) |
| G2T-1443 | [AC GEN2][Unified Edge Platform][Flexible Connectivity] On-Demand Read 처리 | [02-uep-connectivity-host-log](02-uep-connectivity-host-log.md) |
| G2T-4 | [AC GEN2][Unified Edge Platform][Host Service] LED 상태 시나리오 확인 | [02-uep-connectivity-host-log](02-uep-connectivity-host-log.md) |
| G2T-2414 | [AC GEN2][Unified Edge Platform][Host Service] Wi-Fi SSID 공백 | [02-uep-connectivity-host-log](02-uep-connectivity-host-log.md) |
| G2T-2660 | [AC GEN2][Unified Edge Platform][Host Service] Wifi Dongle Router 동작 확인 | [02-uep-connectivity-host-log](02-uep-connectivity-host-log.md) |
| G2T-2661 | [AC GEN2][Unified Edge Platform][Host Service] Wifi 연결해제 동작 확인 | [02-uep-connectivity-host-log](02-uep-connectivity-host-log.md) |
| G2T-2662 | [AC GEN2][Unified Edge Platform][Host Service] Wifi ip 할당 확인 | [02-uep-connectivity-host-log](02-uep-connectivity-host-log.md) |
| G2T-2416 | [AC GEN2][Unified Edge Platform][Host Service] eMMC Health 모니터링 | [02-uep-connectivity-host-log](02-uep-connectivity-host-log.md) |
| G2T-78 | [AC GEN2][Unified Edge Platform][UniEP Update Adapter & Installed-Criteria Handling] 기존 컨테이너 및 볼륨 데이터 보존 | [03-uep-update-adapter-web](03-uep-update-adapter-web.md) |
| G2T-36 | [AC GEN2][Unified Edge Platform][Web Interface] XSS | [03-uep-update-adapter-web](03-uep-update-adapter-web.md) |
| G2T-60 | [AC GEN2][Unified Edge Platform][Web Interface] API 문서 제공 적용 | [03-uep-update-adapter-web](03-uep-update-adapter-web.md) |
| G2T-2410 | [AC GEN2][WebHMI][System Management] PCS Reboot 이후 Opertaion Mode 유지 기능 추가 | [04-webhmi-system-management](04-webhmi-system-management.md) |
| G2T-2388 | [AC GEN2][WebHMI][Advanced Monitoring & Dashboard] Advanced monitoring & dashboard | [05-webhmi-etc](05-webhmi-etc.md) |
| G2T-1967 | [AC GEN2][WebHMI][Configuration-Basic Power Control] Engineer Control Mode Interlock 확인 | [05-webhmi-etc](05-webhmi-etc.md) |
| G2T-1445 | [AC GEN2][WebHMI][Grid Profile Management] Grid profile Default 확인 | [05-webhmi-etc](05-webhmi-etc.md) |
| G2T-2404 | [AC GEN2][WebHMI][SW Update feature] Web-HMI Update Execution & Status Integration | [05-webhmi-etc](05-webhmi-etc.md) |
| G2T-2405 | [AC GEN2][WebHMI][SW Update feature] Web-HMI Software Update Progress & Result Display | [05-webhmi-etc](05-webhmi-etc.md) |
| G2T-732 | [AC GEN2][Software Update Lifecycle, Recovery & Audit Management][Update Client Interface & Event Mapping] SWU 업로드·사전검증 | [05-webhmi-etc](05-webhmi-etc.md) |
| G2T-2603 | [AC GEN2][Software Update Lifecycle, Recovery & Audit Management][EMS/MPU Software, Container & Boot Update] SWUpdate-Based MPU Update Error | [06-sw-update-a](06-sw-update-a.md) |
| G2T-345 | [AC GEN2][Software Update Lifecycle, Recovery & Audit Management][EMS/MPU Software, Container & Boot Update] SWUpdate-Based MPU Update Error | [06-sw-update-a](06-sw-update-a.md) |
| G2T-341 | [AC GEN2][Software Update Lifecycle, Recovery & Audit Management][EMS/MPU Software, Container & Boot Update] Precheck & Exceptional Case Handling | [06-sw-update-a](06-sw-update-a.md) |
| G2T-2375 | [AC GEN2][Software Update Lifecycle, Recovery & Audit Management][Firmware Backup, Recovery & Rollback Policy] Manual Rollback API & Scope | [06-sw-update-a](06-sw-update-a.md) |
| G2T-2398 | [AC GEN2][Software Update Lifecycle, Recovery & Audit Management][Firmware Backup, Recovery & Rollback Policy] Next-boot Recovery Dispatch | [06-sw-update-a](06-sw-update-a.md) |
| G2T-368 | [AC GEN2][Software Update Lifecycle, Recovery & Audit Management][MCU, MI & CBOX Firmware Update] Firmware File Management | [06-sw-update-a](06-sw-update-a.md) |
| G2T-384 | [AC GEN2][Software Update Lifecycle, Recovery & Audit Management][MCU, MI & CBOX Firmware Update] MCU Firmware 6-Step SPI Update Process | [06-sw-update-a](06-sw-update-a.md) |
| G2T-392 | [AC GEN2][Software Update Lifecycle, Recovery & Audit Management][MCU, MI & CBOX Firmware Update] MCU Firmware Apply Flow, Timeout & Retry Policy | [06-sw-update-a](06-sw-update-a.md) |
| G2T-2432 | [AC GEN2][Software Update Lifecycle, Recovery & Audit Management][OTA Download Session & Artifact Cache] Persistent Download State & .part File Management_persistent 경로에서 중단 후 이어받기 | [06-sw-update-a](06-sw-update-a.md) |
| G2T-2431 | [AC GEN2][Software Update Lifecycle, Recovery & Audit Management][OTA Download Session & Artifact Cache] SAS Token Refresh & Same-Offset Resume Loop_실패 시 중단 | [06-sw-update-a](06-sw-update-a.md) |
| G2T-2601 | [AC GEN2][Software Update Lifecycle, Recovery & Audit Management][PCS/BMS/BPU/CBOX Update, Backup & Recovery] BMS Firmware Update Error | [07-sw-update-b](07-sw-update-b.md) |
| G2T-369 | [AC GEN2][Software Update Lifecycle, Recovery & Audit Management][PCS/BMS/BPU/CBOX Update, Backup & Recovery] PCS 업데이트 지원 | [07-sw-update-b](07-sw-update-b.md) |
| G2T-2317 | [AC GEN2][Software Update Lifecycle, Recovery & Audit Management][Remote Update Download, Resume & Install Policy] Docker Pull Container Remote Update Verification | [07-sw-update-b](07-sw-update-b.md) |
| G2T-2332 | [AC GEN2][Software Update Lifecycle, Recovery & Audit Management][EMS/MPU Software, Container & Boot Update] MPU 업데이트 실패 시 MQTT 통신 검증 | [07-sw-update-b](07-sw-update-b.md) |
| G2T-2333 | [AC GEN2][Software Update Lifecycle, Recovery & Audit Management][EMS/MPU Software, Container & Boot Update] MPU 업데이트 실패 시 MQTT 통신 검증 | [07-sw-update-b](07-sw-update-b.md) |
| G2T-531 | [AC GEN2][Software Update Lifecycle, Recovery & Audit Management][Site Update Orchestration, State & Recovery Process] 복구용 펌웨어 이미지 저장 | [07-sw-update-b](07-sw-update-b.md) |
| G2T-1820 | [AC GEN2][Software Update Lifecycle, Recovery & Audit Management][Site Update Trigger & Request Contract] Swu 파일 업데이트 확인 | [07-sw-update-b](07-sw-update-b.md) |
| G2T-729 | [AC GEN2][Software Update Lifecycle, Recovery & Audit Management][USB, Offline & Secure Rescue Update] USB 자동 업데이트 실행 (장치) | [07-sw-update-b](07-sw-update-b.md) |
| G2T-730 | [AC GEN2][Software Update Lifecycle, Recovery & Audit Management][USB, Offline & Secure Rescue Update] 런타임 USB 감지 및 재부팅 (장치) | [07-sw-update-b](07-sw-update-b.md) |
| G2T-890 | [AC GEN2][Software Update Lifecycle, Recovery & Audit Management][USB, Offline & Secure Rescue Update] Field USB 업데이트 지원 (업데이트 실패 Case) | [07-sw-update-b](07-sw-update-b.md) |
| G2T-2513 | [AC GEN2][Log][Automatic File Deletion] device_log 로그 용량 3.5 GiB 상한 확인 | [08-log](08-log.md) |
| G2T-2640 | [AC GEN2][Log][External device log data collection] BMS Monitoring 로그 관리 정책 확인 | [08-log](08-log.md) |
| G2T-2641 | [AC GEN2][Log][External device log data collection] BMS Lifecycle 로그 관리 정책 확인 | [08-log](08-log.md) |
| G2T-1456 | [AC GEN2][Diagnosis][Diagnostic Monitor] Generate the Error Code | [08-log](08-log.md) |
| G2T-1457 | [AC GEN2][Diagnosis][Diagnostic Monitor] Error Code Cloud 전송 | [08-log](08-log.md) |
| G2T-1450 | [AC GEN2][Log][Mass Production Feature] EOL 로그 생성 | [08-log](08-log.md) |
| G2T-1964 | [AC GEN2][CMC][Device Information Synchronization With Server] Device Info 서버 동기화 | [09-cmc-energy-control](09-cmc-energy-control.md) |
| G2T-1460 | [AC GEN2][CMC][Site Control From Cloud]  IRD Clear 명령 수신 및 실행 | [09-cmc-energy-control](09-cmc-energy-control.md) |
| G2T-2413 | [AC GEN2][CMC][Site Control From Cloud] Reverse SSH를 통한 WebHMI Page 접속 기능 추가 | [09-cmc-energy-control](09-cmc-energy-control.md) |
| G2T-367 | [AC GEN2][CMC][Site Control From Cloud] 서버 기반 에너지 운영 모드 변경 명령 처리 | [09-cmc-energy-control](09-cmc-energy-control.md) |
| G2T-1957 | [AC GEN2][External Interface][PCS Configuration/Control/Monitoring] 외부 LED 기능 지원 | [10-system-interface-etc](10-system-interface-etc.md) |
| G2T-891 | [AC GEN2][Performance and Stability][Software Update Performance & Time Budget] Software Update Speed | [10-system-interface-etc](10-system-interface-etc.md) |
| G2T-2408 | [AC GEN2][Unified Edge Platform][System Log] OLD ID의 journal 폴더 삭제 기능 추가 | [10-system-interface-etc](10-system-interface-etc.md) |
| G2T-2411 | [AC GEN2][System][Wireless Service] USB Power on시 모뎀 인식시간 20초 추가 | [10-system-interface-etc](10-system-interface-etc.md) |
| G2T-2412 | [AC GEN2][System][Wireless Service] LTE Activation 로직 개선 추가 | [10-system-interface-etc](10-system-interface-etc.md) |

## SRS 연결 없는 TC (비교 제외, 57건)

<details>
<summary>목록 펼치기</summary>

| TC | 제목 | 폴더 |
|---|---|---|
| G2T-2664 | [AC GEN2][NEW][NEW] Whole Home Backup 동작 확인 (MSC/MSP) | `/Gen2 - Embedded` |
| G2T-2665 | [AC GEN2][NEW][NEW] Partial Home Backup 동작 확인 (MSC/MSP) | `/Gen2 - Embedded` |
| G2T-2666 | [AC GEN2][NEW][NEW] Whole Home Backup 동작 확인 (Mini HUB) | `/Gen2 - Embedded` |
| G2T-2667 | [AC GEN2][NEW][NEW] Partial Home Backup 동작 확인 (Mini HUB) | `/Gen2 - Embedded` |
| G2T-2668 | [AC GEN2][INTERGRATION TEST] Site Creation (App) | `/Gen2 - Embedded/Intergration Test` |
| G2T-2669 | [AC GEN2][INTERGRATION TEST] Commissioning List - Site Access (App) | `/Gen2 - Embedded/Intergration Test` |
| G2T-2670 | [AC GEN2][INTERGRATION TEST] Commissioning List - Configuration (App) | `/Gen2 - Embedded/Intergration Test` |
| G2T-2671 | [AC GEN2][INTERGRATION TEST] Commissioning List - Verification (App) | `/Gen2 - Embedded/Intergration Test` |
| G2T-2672 | [AC GEN2][INTERGRATION TEST] Commissioning List - Intallation Details (App) | `/Gen2 - Embedded/Intergration Test` |
| G2T-2673 | [AC GEN2][INTERGRATION TEST] Commissioning List - Firmware Update (App) | `/Gen2 - Embedded/Intergration Test` |
| G2T-2674 | [AC GEN2][INTERGRATION TEST] Commissioning List - Internet Access (App) | `/Gen2 - Embedded/Intergration Test` |
| G2T-2675 | [AC GEN2][INTERGRATION TEST] Commissioning List - System Settings (App) | `/Gen2 - Embedded/Intergration Test` |
| G2T-2676 | [AC GEN2][INTERGRATION TEST] Commissioning List - Validation (App) | `/Gen2 - Embedded/Intergration Test` |
| G2T-2677 | [AC GEN2][INTERGRATION TEST] Commissioning List - Commissioning Done (App) | `/Gen2 - Embedded/Intergration Test` |
| G2T-2678 | [AC GEN2][INTERGRATION TEST] Site Monitoring (App) | `/Gen2 - Embedded/Intergration Test` |
| G2T-2679 | [AC GEN2][INTERGRATION TEST] Site Manage (App) | `/Gen2 - Embedded/Intergration Test` |
| G2T-2680 | [AC GEN2][INTERGRATION TEST] Site Monitoring (Fleet) | `/Gen2 - Embedded/Intergration Test` |
| G2T-2681 | [AC GEN2][INTERGRATION TEST] Site Manage (Fleet) | `/Gen2 - Embedded/Intergration Test` |
| G2T-2682 | [AC GEN2][INTERGRATION TEST] Energy Policy - Standby 동작 (Solar, TPO) | `/Gen2 - Embedded/Intergration Test` |
| G2T-2683 | [AC GEN2][INTERGRATION TEST] Energy Policy - Self Consumption 동작 (Solar) | `/Gen2 - Embedded/Intergration Test` |
| G2T-2684 | [AC GEN2][INTERGRATION TEST] Energy Policy - Self Consumption 동작 (TPO) | `/Gen2 - Embedded/Intergration Test` |
| G2T-2685 | [AC GEN2][INTERGRATION TEST] Energy Policy - Charge From Solar 동작 (TPO) | `/Gen2 - Embedded/Intergration Test` |
| G2T-2686 | [AC GEN2][INTERGRATION TEST] Energy Policy - Charge From Solar and Grid 동작 (TPO) | `/Gen2 - Embedded/Intergration Test` |
| G2T-2687 | [AC GEN2][INTERGRATION TEST] Engineer Control Mode - NOP (Solar, TPO) | `/Gen2 - Embedded/Intergration Test` |
| G2T-2688 | [AC GEN2][INTERGRATION TEST] Engineer Control Mode - Auto (Solar) | `/Gen2 - Embedded/Intergration Test` |
| G2T-2689 | [AC GEN2][INTERGRATION TEST] Engineer Control Mode - Auto (TPO) | `/Gen2 - Embedded/Intergration Test` |
| G2T-2690 | [AC GEN2][INTERGRATION TEST] Engineer Control Mode - Manual Charge (TPO) | `/Gen2 - Embedded/Intergration Test` |
| G2T-2691 | [AC GEN2][INTERGRATION TEST] Energy Policy - Time of Use Schedule 설정 (TPO) | `/Gen2 - Embedded/Intergration Test` |
| G2T-2692 | [AC GEN2][INTERGRATION TEST] Energy Policy - Time of Use_Charge From Solar 동작 (TPO) | `/Gen2 - Embedded/Intergration Test` |
| G2T-2693 | [AC GEN2][INTERGRATION TEST] Energy Policy - Time of Use_Charge From Solar and Grid 동작 (TPO) | `/Gen2 - Embedded/Intergration Test` |
| G2T-2694 | [AC GEN2][INTERGRATION TEST] Engineer Control Mode - Time of Use_Maximize Export (TPO) | `/Gen2 - Embedded/Intergration Test` |
| G2T-2695 | [AC GEN2][INTERGRATION TEST] Engineer Control Mode - Time of Use_Maximize Self Consumption (TPO) | `/Gen2 - Embedded/Intergration Test` |
| G2T-2696 | [AC GEN2][INTERGRATION TEST] Energy Policy - Time of Use_Limit Export 동작 (TPO) | `/Gen2 - Embedded/Intergration Test` |
| G2T-2697 | [AC GEN2][INTERGRATION TEST] Sites (Fleet) | `/Gen2 - Embedded/Intergration Test` |
| G2T-2698 | [AC GEN2][INTERGRATION TEST] Alerts (Fleet) | `/Gen2 - Embedded/Intergration Test` |
| G2T-2699 | [AC GEN2][INTERGRATION TEST] Operations (Fleet) | `/Gen2 - Embedded/Intergration Test` |
| G2T-2700 | [AC GEN2][INTERGRATION TEST] Report (Fleet) | `/Gen2 - Embedded/Intergration Test` |
| G2T-2708 | [AC GEN2][INTERGRATION TEST] Site Control MI IRD Release (Fleet) | `/Gen2 - Embedded/Intergration Test` |
| G2T-2709 | [AC GEN2][INTERGRATION TEST] MCU Fault Release (Fleet) | `/Gen2 - Embedded/Intergration Test` |
| G2T-2710 | [AC GEN2][INTERGRATION TEST]  BPU Fault Release (Fleet) | `/Gen2 - Embedded/Intergration Test` |
| G2T-2711 | [AC GEN2][INTERGRATION TEST] PCS Fault Release (Fleet) | `/Gen2 - Embedded/Intergration Test` |
| G2T-2712 | [AC GEN2][INTERGRATION TEST] MSA High Temp Fault Release (Fleet) | `/Gen2 - Embedded/Intergration Test` |
| G2T-2713 | [AC GEN2][INTERGRATION TEST] System Reboot (Fleet) | `/Gen2 - Embedded/Intergration Test` |
| G2T-2714 | [AC GEN2][INTERGRATION TEST] Reverse SSH Connection (Fleet) | `/Gen2 - Embedded/Intergration Test` |
| G2T-2715 | [AC GEN2][INTERGRATION TEST] Access Local Device (Fleet) | `/Gen2 - Embedded/Intergration Test` |
| G2T-2048 | [AC GEN2][Performance And Stability][Long Term] EMS+ Resource Test (Tier A) | `/Gen2 - Embedded/Performance and Stability/Long Term` |
| G2T-2049 | [AC GEN2][Performance And Stability][Long Term] EMS+ Resource Test (Tier B) | `/Gen2 - Embedded/Performance and Stability/Long Term` |
| G2T-238 | [AC GEN2][Web HMI][Sanity Check] Version 확인 | `/Gen2 - Embedded/WebHMI/Sanity Check` |
| G2T-240 | [AC GEN2][Web HMI][Sanity Check] swu 파일 업데이트 확인 | `/Gen2 - Embedded/WebHMI/Sanity Check` |
| G2T-242 | [AC GEN2][WebHMI][Sanity Check] MCU Info 값 확인 | `/Gen2 - Embedded/WebHMI/Sanity Check` |
| G2T-250 | [AC GEN2][WebHMI][Sanity Check] Standby_value 값 확인 | `/Gen2 - Embedded/WebHMI/Sanity Check` |
| G2T-251 | [AC GEN2][WebHMI][Sanity Check] Self Consumption_value 값 확인 | `/Gen2 - Embedded/WebHMI/Sanity Check` |
| G2T-252 | [AC GEN2][WebHMI][Sanity Check] Energy_Control_mode 값 확인 | `/Gen2 - Embedded/WebHMI/Sanity Check` |
| G2T-253 | [AC GEN2][WebHMI][Sanity Check] MPU Log 값 확인 | `/Gen2 - Embedded/WebHMI/Sanity Check` |
| G2T-254 | [AC GEN2][WebHMI][Sanity Check] LED 상태 값 확인 | `/Gen2 - Embedded/WebHMI/Sanity Check` |
| G2T-256 | [AC GEN2][WebHMI][Sanity Check] FND 상태 값 확인 | `/Gen2 - Embedded/WebHMI/Sanity Check` |
| G2T-736 | [AC GEN2][WebHMI][Sanity Check] System LED 상태 값 확인 | `/Gen2 - Embedded/WebHMI/Sanity Check` |

</details>

## 재현 방법

- TC 조회: Xray GraphQL `getTests(folder: "/Gen2 - Embedded", includeDescendants: true)` (스텝·`issuelinks`·설명 포함). 설명에 `AI 생성 TC`가 있는 TC는 제외.
- SRS 조회: Atlassian MCP (`my.desk.qcells.com`), SRS 본문과 필요 시 코멘트.
- 그룹별로 TC 스텝과 SRS를 대조해 판정했다 (Copilot, 2026-12-04).
