# 07-sw-update-b 점검 결과
- TC 38건 / SRS 30개 / 양호 2 · 보완 권장 26 · 확인 필요 10
- 그룹 요약:
  - SRS 30개 모두 REQ ID가 없는 구형이며 상태는 모두 `완료`다. 다만 대부분은 세부 요구조건과 SRS 내 제품 수준 TC를 포함한 상세형이다. 커버리지는 세부 요구조건 문장과 SRS TC 단위로 판단했다.
  - SRS의 TC 절(Pass/Fail 포함)을 그대로 옮긴 TC가 많다(G2T-346, 2136, 2330, 2332, 2333, 2335, 2402 등). SRS TC는 잘 반영됐지만, SRS TC 밖의 세부 요구조건(재시작 복구, 중복 batch reject, 실패/롤백 경로 등)은 빠진 경우가 많다.
  - Expected가 비었거나 "정상 동작/정상 완료"처럼 모호한 스텝이 반복된다. 특히 재시도 스텝 Expected와 USB·CBOX·BPU TC가 그렇다. "창 A/B", "SSH 로그 확인"처럼 확인 명령(구독 토픽, 파일 경로)이 빠진 TC도 있다.
  - 실패/복구 정책이 SRS와 어긋날 수 있다. PCS/BPU는 next-boot recovery, BMS는 자동 재전송, MPU USB 실패 후 파티션 상태를 확인해야 한다. MQTT 토픽은 AGSRS-467의 `noti/update/#`와 실제 로그의 `emsp/all/update_monitor/noti/#`가 서로 다르다.
  - USB 계열 SRS(AGSRS-173/174/178)에는 범용 문구가 섞여 있다(모터 출력, `firmware.bin`, `/media/sd-xxx`, v1.0→v1.1). 이 때문에 실제 swupdate-usb 동작과 대조하기 어려워 "SRS 보강 필요 가능" 항목이 많다.

---

## AGSRS-562 [SRS][SID0705] CBOX Firmware Update & Manual Rollback (구형, 완료)
- 연결 TC: G2T-2265
- REQ 커버리지: 통신 세션 설정·이미지 전송·적용 트리거 ✅ G2T-2265 #1 / 버전 수집으로 성공 판단(새 버전 보고 + Health OK) ❌(Expected 모호) / CBOX-02 실패 → Manual Rollback → 기존 Active 복귀 + 이전 버전 보고 ❌(Action 나열만, Expected 없음) / CBOX-03 Rollback 미수행 시 실패 상태 유지 + 운영자 알림/로그 ❌(Expected 없음)

### G2T-2265 [AC GEN2][...][PCS/BMS/BPU/CBOX Update, Backup & Recovery] CBOX Firmware Update & Manual Rollback — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] 스텝 #1 Expected "CBOX FW 업데이트가 정상적으로 완료 되어야 함" → SRS 성공 기준 반영: "CBOX에서 새 버전이 정상 보고되며, Health 상태가 OK이다". 버전 확인 위치(Web HMI 화면 등)는 SRS `로그/모니터`가 비어 있어 [확인 필요].
  - [누락] CBOX-02: 스텝 #1 뒤에 Action "CBOX 적용 단계 실패 유도 > Health 이상 확인 > Manual Rollback Trigger 전송" / Expected "기존 Active 영역으로 복귀, 이전 버전이 정상 보고됨" 추가. 실패 유도 방법과 Manual Rollback Trigger 전송 수단(Web HMI 메뉴/명령)은 [확인 필요].
  - [누락] CBOX-03: Action "업데이트 실패 후 Manual Rollback 미수행 상태로 대기" / Expected "시스템이 실패 상태를 유지하고 운영자 알림/로그가 기록됨" 추가. 알림 위치(Web HMI Error History 등)와 로그 문구는 [확인 필요].
  - [확인 수단] SRS `로그/모니터` 항목이 비어 있어 TC에 넣을 확인 수단 근거가 없다. SRS 보강 필요 가능.
- TC에만 있는 내용 (유지 권장): 업데이트 경로로 "Web HMI, ADU" 두 가지를 명시한 점.

## AGSRS-167 [SRS][SID0705] BMS Firmware Update & A/B Auto-Recovery (구형, 완료)
- 연결 TC: G2T-2601, G2T-457
- REQ 커버리지: BMS-01 세션 설정 → 전송 → 적용 → 새 버전 보고 + Health OK ✅ G2T-457 #1·#2 / BMS-02 전송 중 통신 단절 → 세션 재설정·재전송 시도, 부분 쓰기 없음 △ G2T-2601 #1(에러 발생만 확인, 재전송·부분 쓰기 없음 미확인) / BMS-03 적용 단계 실패 → 기존 Active 자동 복귀 + 이전 버전 보고 ❌

### G2T-2601 [AC GEN2][...][PCS/BMS/BPU/CBOX Update, Backup & Recovery] BMS Firmware Update Error — 판정: 확인 필요
- 보완점 (기존 스텝 유지 전제):
  - [불일치·확인 필요] TC: 통신 단절 시 E01901A 에러가 발생하고 사람이 재시도(#2)한다. SRS BMS-02: 통신 단절 시 시스템이 "세션 재설정 및 재전송 시도"를 하고 "부분 쓰기 없음"을 확인한다. 근거: TC에는 실제 로그 문구(`diagMonitor ... E01901A`)가 있어 현행 동작에 가깝다. SRS는 자동 재전송을 요구하지만 횟수·로그 기준이 없다. 자동 재전송 후 최종 에러인지, 재전송 없이 바로 에러인지 확인이 필요하다. SRS 보강 필요 가능.
  - [구체화] 스텝 #2 Action에 CAN 복구 동작 추가: "# ifconfig can0 up 후 BMS 업데이트 재시도". 현재 #1에서 `can0 down`만 하고 복구 절차가 없다.
  - [구체화] 스텝 #2 Expected(비어 있음) → "BMS에서 새 버전이 정상 보고되며, Health 상태가 OK이다" (SRS 성공 기준). 보조로 G2T-457 #2의 `[BATCH_UPDATE] bms UPDATE_END: SUCCESS` 로그 확인.
  - [구체화] 스텝 #3 Expected(비어 있음) → "E01901A 발생 이력이 Error History에 표시되고, 재시도 성공 후 현재 에러는 해제됨". G2T-2602 #3과 같은 형식이며, 해제 표시 방식은 [확인 필요].
  - [누락] BMS-02 "부분 쓰기 없음": 스텝 #1 뒤에 Expected "통신 단절 후 BMS 버전이 업데이트 전 버전으로 유지됨" 추가. 확인 위치는 [확인 필요].
- TC에만 있는 내용 (유지 권장): 에러 코드 E01901A와 `diagMonitor`·`setEmsErrorListVector` 로그 문구, Web HMI Error History 확인. 에러 코드는 SRS에 없으므로 SRS 반영 제안.

### G2T-457 [AC GEN2][...][PCS/BMS/BPU/CBOX Update, Backup & Recovery] BMS 업데이트 지원 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [누락] BMS-03: 스텝 #2 뒤에 Action "BMS 적용 단계에서 실패 유도" / Expected "BMS가 기존 Active 영역으로 자동 복귀하고 이전 버전이 정상 보고됨" 추가. 실물 장비에서 적용 단계 실패를 유도하는 방법은 [확인 필요].
  - [확인 수단] 스텝 #1 Expected "새 버전 정상 보고, Health 정상"의 확인 위치가 없다. Web HMI 버전 정보 화면 등 확인 위치를 명시하는 것을 제안하며, 구체 화면은 [확인 필요].
- TC에만 있는 내용 (유지 권장): `[BATCH_UPDATE] bms UPDATE_END: SUCCESS` 로그 확인(#2). SRS `로그/모니터`가 비어 있어 SRS 반영 제안.

## AGSRS-169 [SRS][SID0705] PCS Firmware Update, Backup & Recovery (구형, 완료)
- 연결 TC: G2T-2602, G2T-369
- REQ 커버리지: PCS-01 CAN-FD 세션 → 전송 → 내부 검증 → App 적용 → 새 버전 보고 ✅ G2T-369 #1 / 실패 시 recovery flag 기록(`/edge/etc/update_states`) ❌ / next-boot recovery(`pcs_updater recover`, `_current_backup.zip`) ❌(G2T-369는 "자동 복원"으로 기술) / PCS-03 세션 실패 → 업데이트 미시작 + 에러 리포트 + 장치 상태 변경 없음 △ G2T-2602 #1(에러 발생만 확인) / `device_update_progress` MQTT 진행률·결과 ❌

### G2T-2602 [AC GEN2][...][PCS/BMS/BPU/CBOX Update, Backup & Recovery] PCS Firmware Update Error — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] 스텝 #2 Action에 "# ifconfig can0 up 후" 재시도를 명시한다(#1에서 `can0 down` 후 복구 절차 없음). Expected(비어 있음) → "업데이트 완료 후 PCS에서 새 버전이 정상 보고된다" (SRS 성공 기준).
  - [누락] PCS-02 next-boot recovery: 스텝 #1 뒤에 Action "실패 후 `ls /edge/etc/update_states` 로 recovery flag 확인 > 재부팅" / Expected "재부팅 후 UM이 flag를 감지해 `pcs_updater recover` 실행 → `_current_backup.zip` 로드 → 이전 버전 정상 보고" 추가. 확인 로그는 `journalctl -b | grep -E "pcs_updater|recover"` 정도를 제안하며, 정확한 로그 문구는 [확인 필요].
  - [누락] PCS-03: #1 Expected에 "장치 상태(버전) 변경 없음" 추가.
  - [확인 수단] SRS가 `device_update_progress` MQTT topic을 명시한다. 보조 확인으로 `mosquitto_sub -t 'emsp/all/update_monitor/noti/#' -v` 구독 후 device_update_progress 결과(실패) 확인을 제안한다. 구독 명령은 G2T-2133 기준이다.
- TC에만 있는 내용 (유지 권장): 에러 코드 E01801A와 diagMonitor 로그, "손상된 PCS FW로 업데이트 시도"라는 대체 실패 유도, Error History 확인. SRS 반영 제안.

### G2T-369 [AC GEN2][...][PCS/BMS/BPU/CBOX Update, Backup & Recovery] PCS 업데이트 지원 — 판정: 확인 필요
- 보완점 (기존 스텝 유지 전제):
  - [불일치·확인 필요] TC #1 Action/Data: "실패 시 백업 이미지를 자동 복원한다", "반드시 사전에 저장된 백업 이미지로 롤백". SRS: "next-boot recovery 정책에 따라 UM 재시작 시 `_current_backup.zip`으로 복구 (즉시 자동 복원 아님)", "Auto rollback은 사용하지 않는다". 근거: SRS가 "즉시 자동 복원 아님"을 명시적으로 고쳐 적었으므로 SRS가 최신으로 보인다. TC 문구는 이전 SRS 본문을 옮긴 것으로 추정된다. 실패 경로 검증은 G2T-2602에 추가하는 것을 제안한다(위 참조).
  - [확인 수단] #1 Expected "새 버전이 정상 보고된다"의 확인 위치가 없다. Web HMI 버전 표시 또는 `device_update_progress` MQTT 결과(보조)를 제안한다.
- TC에만 있는 내용 (유지 권장): 없음(SRS 문구 기반).

## AGSRS-402 [SRS][SID0703] MCU/MI Update Logging & MQTT Progress Reporting (구형, 완료)
- 연결 TC: G2T-346
- REQ 커버리지: 1 시작/진행/완료/실패 로그 ✅ #2·#3 / 2 오류 원인 로그 ✅ #2(실패 유도 방법 없음) / 3 Progress MQTT ✅ #4 / 4 순차·무누락 ✅ #5 / 5 완료 시 Success/Fail 최종 상태 MQTT △(completed만, error 경로 미확인) / 6 재부팅 이후 최종 결과 확인 ❌

### G2T-346 [AC GEN2][...][MCU, MI & CBOX Firmware Update] Logging & Monitoring — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [누락] 요구 6: 스텝 #5 뒤에 Action "MCU Update 완료 후 재부팅 > 최종 결과 확인" / Expected "재부팅 후에도 최종 Update 결과(Success/Fail)를 확인할 수 있음" 추가. 확인 위치로 `/edge/etc/update-history/last_update.json`(AGSRS-558)을 제안하며, MCU 결과가 여기에 남는지는 [확인 필요].
  - [누락] 요구 5(Fail): Action "비정상 MCU 펌웨어로 업데이트" / Expected "`FAILED: Step X` + `Reason:`/`Exception:` 로그, MQTT `status`: "error" 최종 메시지 수신" 추가. 실패 유도 방법은 [확인 필요].
  - [구체화] #2 "`performMcuUpdate()` 호출"은 테스터가 직접 할 수 없는 동작이다. 실제 트리거 수단(예: Web HMI > Service > Update > Firmware Update에 MCU swu 등록, G2T-2131 참조)을 병기하는 것을 제안한다.
  - [확인 수단] #2 로그 확인 명령과 #4 MQTT 구독 토픽/명령이 없다. MQTT는 `mosquitto_sub -t 'emsp/all/update_monitor/noti/#' -v`(G2T-2133)를 제안하며, MCU progress 토픽명과 로그 확인 명령은 [확인 필요].
  - [누락] SRS LM-02는 "MCU/MI" 대상(`update_type` "MI")이다. MI 업데이트 시 progress 확인이 없으며 MI 수행 여부는 [확인 필요].
- TC에만 있는 내용 (유지 권장): 없음(SRS TC 전문 반영).

## AGSRS-168 [SRS][SID0705] BPU Firmware Update, Backup & Recovery (구형, 완료)
- 연결 TC: G2T-370
- REQ 커버리지: BPU-01 can0 링크 → 전송 + CRC16 → Apply → 새 버전 + Health OK △ #1(백업 저장만 확인, 새 버전·Health 미확인) / BPU-02 CRC16 불일치 → Apply 거부 + 재전송 요청 ❌ / BPU-03 강제 중단 → 재부팅 → recovery flag → `bpu_updater recover` → 이전 버전 + Health OK △ #2(재부팅·flag·recover 미명시)

### G2T-370 [AC GEN2][...][PCS/BMS/BPU/CBOX Update, Backup & Recovery] BPU 업데이트 지원 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] 스텝 #1 Expected에 SRS 성공 기준을 추가한다: "BPU에서 새 버전 확인 및 Health OK".
  - [구체화] 스텝 #2 "의도적으로 업데이트 실패"에 SRS BPU-03의 유도 방법을 병기한다: "전원 OFF 또는 bpu_updater kill로 강제 중단". Expected "Backup FW로 Recovery"에는 next-boot 정책을 반영한다: "재부팅 후 UM이 `/edge/etc/update_states`의 recovery flag 감지 → `bpu_updater recover` 실행 → 이전 버전 복구 + Health OK". 실패 직후 `ls /edge/etc/update_states`로 flag 확인 스텝 추가를 제안한다.
  - [누락] BPU-02: Action "패키지 전송 후 CRC16 불일치 유도" / Expected "Apply 단계 진입 거부 + 재전송 요청" 추가. 실물에서 CRC 불일치를 유도하는 방법은 [확인 필요].
- TC에만 있는 내용 (유지 권장): Backup FW 저장 경로 `/edge/etc/firmware_backups/bpu` 확인(AGSRS-164와 연계), `/edge/etc/update-history/last_update.json` Update Type/Result 확인.

## AGSRS-574 [SRS][SID0712] Maintenance Window & Install Gate (구형, 완료)
- 연결 TC: G2T-2402
- REQ 커버리지: DB policy window 필드 읽기 ❌ / window 미정의 시 항상 open ❌ / READY_TO_INSTALL + open → 자동 설치 ✅ #2 / closed → PAUSED_OUT_OF_WINDOW 유지 ✅ #1 / open 시 1분 polling 내 시작 ✅ #2 / window 변경이 다음 polling에 반영 ❌ / window 축소 시 진행 중 설치 계속 ❌ / Download window(선택) ❌

### G2T-2402 [AC GEN2][...][READY_TO_INSTALL & Maintenance-Gated Install] Maintenance Window & Install Gate — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [확인 수단] Maintenance Window 설정 방법(DB policy / Web HMI)과 시스템 상태(`PAUSED_OUT_OF_WINDOW`, `INSTALLING`) 및 "install gate: window closed" 로그를 확인하는 명령이 없다. DB라면 `docker exec -it ac_system_gen2 sqlite3 /edge/db/<DB> "<SQL>"` 형식을 제안하며, DB/테이블명과 로그 확인 명령은 [확인 필요].
  - [누락] Window 미정의 기본값: Action "Maintenance Window 미설정 상태에서 READY_TO_INSTALL 진입" / Expected "즉시 설치 시작(항상 open)" 추가.
  - [누락] Window 변경 반영: #1 상태에서 Action "Window를 현재 시각을 포함하도록 변경" / Expected "다음 polling 주기(1분) 내 INSTALLING 전환" 추가.
  - [누락] Window 축소 시: Action "INSTALLING 중 window를 현재 시각 밖으로 축소" / Expected "진행 중 설치는 중단되지 않고 완료까지 진행" 추가.
- TC에만 있는 내용 (유지 권장): 없음(SRS MW-01/02 반영).

## AGSRS-357 [SRS][SID0708] Manifest Parsing & result.json Generation (구형, 완료)
- 연결 TC: G2T-2135
- REQ 커버리지: TC-01 manifest 파싱 로그 ✅ #1 / result_file 경로 로그 ✅ #1 / result.json 필드(step, resultCode 700, extendedResultCode 0, resultDetails, timestamp) ✅ #2 / `<work_folder>/install.done` ✅ #2 / ADU workflow install step Succeeded ❌ / TC-02 실패 result.json(resultCode 0, extendedResultCode, resultDetails) ✅ #4 / 실패 시에도 manifest 파싱 정상 ❌ / ADU workflow install step Failed ❌ / script exit code ≠ 0 ❌

### G2T-2135 [AC GEN2][...][Remote Update Download, Resume & Install Policy] Manifest Parsing & result.json Generation — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] 스텝 #2 Action "SSH > result.json, install.done 파일 확인"의 경로를 명시한다: "#1 debug log에 출력된 result_file 경로, `/var/lib/adu/downloads/<workflow_id>/install.done`". 실제 `.done` 경로는 AGSRS-358 참고 기준이다. 값 추출 예: `grep -oE '"resultCode":[ ]*[0-9]+' <result_file>`.
  - [누락] TC-01: #2 Expected에 "ADU Agent workflow가 install step을 Succeeded로 처리(ADU portal)" 추가.
  - [구체화] 스텝 #3 Expected(비어 있음) → "Update Monitor/ADU 로그에 manifest 파싱은 정상 수행(Parsed updateId from ADU manifest), download progress 진행" (SRS TC-02).
  - [누락] TC-02: #4 Expected에 "ADU Agent workflow가 install step을 Failed로 처리, script exit code ≠ 0" 추가.
- TC에만 있는 내용 (유지 권장): 실패 유도 예시 "비정상 swu 파일, BPU/CAN 미연결".

## AGSRS-358 [SRS][SID0708] ADU Agent Event Monitoring & Notification Mapping (구형, 완료)
- 연결 TC: G2T-2136, G2T-2330
- REQ 커버리지: 1 `.done` 감시(4단계) ✅ G2T-2136 #1 / ADU 로그 보강 ✅ G2T-2136 #1(로그 문구) / 2 `adu_update_notification` 단계당 1회 + 필수 키 14개 ✅ G2T-2136 #1~#3 / workflow_step·state가 ADU 문자열과 일치 △(키 존재만 확인) / 3 `NOTI_UPDATE_STEP_COMPLETED` 페이로드 ❌ / 4 `adu_download_progress` ✅ G2T-2330 #1~#3 / 5 터미널 상태 이력 영속화 ❌ / 6 workflow_id 일관성 ✅ G2T-2330 #2

### G2T-2136 [AC GEN2][...][Remote Update Download, Resume & Install Policy] ADU Agent Event Monitoring — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [확인 수단] "창 A, B"가 무엇인지 정의되지 않았다(SRS도 동일). 창 A는 `mosquitto_sub -t 'emsp/all/update_monitor/noti/#' -v`(AGSRS-354 명령)를 제안한다. 창 B는 Update Monitor 로그 확인 명령인데 구체 명령은 [확인 필요]. 이 정의를 스텝 #1 Action에 추가하는 것을 제안한다.
  - [누락] 요구 5: 스텝 #3 뒤에 Action "apply 완료(터미널 상태) 후 update history 확인" / Expected "`/edge/etc/update-history/history.jsonl`에 해당 배포 결과 1건 기록(중복 없음)" 추가. ADU 터미널 상태가 이 파일에 기록되는지는 [확인 필요].
  - [불일치·확인 필요] SRS-358 요구 3은 `NOTI_UPDATE_STEP_COMPLETED` 발행을 요구한다. 반면 AGSRS-354는 `update_step_completed`를 "IPC 상수만 존재, 현재 미발행"으로 적고 있다. 근거: 두 SRS가 서로 모순되므로 TC 추가 전에 현행 발행 여부 확인이 필요하다. SRS 보강 필요 가능.
- TC에만 있는 내용 (유지 권장): `.done` 확인용 `ls -l --time-style=full-iso` 명령, "is-installed의 workflow_id 공란 허용" 판정 기준.

### G2T-2330 [AC GEN2][...][Remote Update Download, Resume & Install Policy] ADU Agent Notification Mapping — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [확인 수단] "창 A"의 구독 명령이 없다. 스텝 #1에 `mosquitto_sub -t 'emsp/all/update_monitor/noti/#' -v`(AGSRS-354)를 병기하는 것을 제안한다. `adu_download_progress` 전체 토픽명은 [확인 필요].
  - [구체화] 스텝 #1 Expected(비어 있음) → "다운로드 구간에 `adu_download_progress` 1회 이상 수신, JSON에 파일 경로·바이트·진행률·활성/완료 여부 포함" (SRS 요구 4).
- TC에만 있는 내용 (유지 권장): "진행 알림이 짧게 연속 2통 올 수 있음" 등 판정 참고 사항.

## AGSRS-561 [SRS][SID0708] Docker Pull Container Remote Update Verification (구형, 완료)
- 연결 TC: G2T-2317
- REQ 커버리지: precheck → `update_start_notify` ❌ / ACR pull + `current` tag 전환 △ #2(예시에 current만 표시) / `update_end_notify` success + `docker-loader.service` restart ❌ / 성공 시 Web HMI update success ✅ #1 / 업데이트한 image만 존재 △ #2(예시와 기술 불일치) / 실패 시 Web HMI update failed + 이전 image에 current tag 유지 ❌

### G2T-2317 [AC GEN2][...][Remote Update Download, Resume & Install Policy] Docker Pull Container Remote Update Verification — 판정: 확인 필요
- 보완점 (기존 스텝 유지 전제):
  - [불일치·확인 필요] #2 Expected 문구 "업데이트를 시도한 image만 존재해야 함"(SRS와 동일)과 예시 출력이 다르다. 예시에는 이전 TAG `OR2609080`과 새 TAG `OR2609150`이 함께 존재한다. 근거: 예시는 실측으로 보이므로 이전 image가 남는 것이 현행 동작일 수 있다. Pass 기준을 "current tag의 IMAGE ID = 업데이트한 TAG의 IMAGE ID"로 할지 확인이 필요하다. SRS 보강 필요 가능.
  - [누락] 실패 케이스(SRS 명시): Action "Web HMI > Service > Update > Firmware Update > pull 실패를 유발하는 docker pull swu로 업데이트" / Expected "Web HMI update failed, `docker images`에서 업데이트 이전 image에 current tag 유지" 추가. 실패 유도 방법(존재하지 않는 TAG 등)은 [확인 필요].
  - [확인 수단] 보조 확인으로 `mosquitto_sub -t 'emsp/all/update_monitor/noti/#' -v`에서 update_end success, `systemctl status docker-loader.service`에서 restart 시각 확인을 제안한다.
- TC에만 있는 내용 (유지 권장): 실제 `docker images` 출력 예시(레지스트리·TAG 형식).

## AGSRS-560 [SRS][SID0708] ADU Remote Update Retry, Resume & Recovery Policy (구형, 완료)
- 연결 TC: G2T-2331
- REQ 커버리지: SRS 성공 TC(ADU portal 성공) ✅ #1 / SRS 실패 TC(ADU portal 실패) ✅ #2 / 1 downloader retry(max 8, retry 사유 노출) ❌ / 2 동일 세션 `.part` Range resume ❌ / 3 UM 재시작 시 downloading 세션 failed + cleanup ❌ / 4 ADU cleanup(agent 실행 중 미수행) ❌

### G2T-2331 [AC GEN2][...][Remote Update Download, Resume & Install Policy] ADU Remote Update Retry, Resume & Recovery Policy — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] 스텝 #2 실패 유도 방법이 "진행하지 않거나… 실패"로 모호하다. G2T-2135 #3처럼 "비정상 swu 파일 사용, BPU/CAN 미연결"을 예시로 병기하는 것을 제안한다.
  - [확인 수단] #1·#2 Expected 보조 확인으로 AGSRS-559의 CLI를 제안한다: `az iot du device list ... --query "[?deviceId=='<ID>'].{status:deploymentStatus,result:lastInstallResult.resultCode}"`.
  - [누락] 요구 3(UM 재시작 복구): Action "ADU 다운로드 중 Update Monitor 재시작" / Expected "재시작 후 interrupted download는 resume하지 않고 session이 failed로 표시·cleanup됨" 추가. UM 재시작 명령과 session 상태 확인 경로(`/tmp/edge/update_monitor/custom_downloader`)는 [확인 필요].
  - [누락] 요구 1·2(retry/resume): 다운로드 중 네트워크 단절 후 복구 → retry count·failure reason 노출 및 `.part` Range resume 확인 스텝을 검토한다. 확인 수단(`get_firmware_download_status` 응답 등)은 [확인 필요].
- TC에만 있는 내용 (유지 권장): 없음(SRS 제품 TC 반영).

## AGSRS-467 [SRS][SID0704] External Communication Compatibility (MQTT) (구형, 완료)
- 연결 TC: G2T-2332, G2T-2333
- REQ 커버리지: MPU-MQTT-01 실패 알림 발행·payload ✅ G2T-2332 #1~#4, G2T-2333 #1~#3 / 실패 후 progress 중단 ✅ / 100% 오표시 없음·LED/Web HMI 일치 ✅ G2T-2332 #3(G2T-2333은 Pass 조건에서 누락) / MPU-MQTT-02 진행 중 MQTT 유지·2~5초 주기·단조 증가·`edge/update/device/mpu/+/progress` ❌

### G2T-2332 [AC GEN2][...][EMS/MPU Software, Container & Boot Update] MPU 업데이트 실패 시 MQTT 통신 검증 — 판정: 확인 필요
- 보완점 (기존 스텝 유지 전제):
  - [불일치·확인 필요] TC/SRS 구독 토픽은 `noti/update/#`(`noti/update/end`, `noti/update/failed`)이고, payload에 `device_type`, `status:"failed"`, `error_code`, `error_message`가 있다. 반면 같은 그룹 G2T-2134 실측 로그의 토픽은 `emsp/all/update_monitor/noti/update_end`, payload는 `result:"failed"`, `metadata.batch_summary`이며 `error_code`/`error_message`가 없다. 근거: G2T-2134는 실제 timestamp가 있는 캡처라 현행일 가능성이 높고, SRS-467 예시는 설계 가정으로 보인다. 토픽·필드 기준 확인이 필요하다. SRS 보강 필요 가능.
  - [누락] MPU-MQTT-02(진행 중 통신 유지): Action "정상 MPU 업데이트 중 progress 토픽 구독" / Expected "progress가 2~10초 간격으로 0→100 단조 증가, 완료 시 100% 도달, 연결 유지" 추가. 실제 progress 토픽(`swupdate_progress` 등)은 [확인 필요].
- TC에만 있는 내용 (유지 권장): 없음(SRS TC 전문 반영).
- 참고: G2T-2333과 제목·내용이 거의 같다. 정리 여부는 작성자 판단이 필요하다.

### G2T-2333 [AC GEN2][...][EMS/MPU Software, Container & Boot Update] MPU 업데이트 실패 시 MQTT 통신 검증 — 판정: 확인 필요
- 보완점 (기존 스텝 유지 전제):
  - [불일치·확인 필요] G2T-2332와 같이 토픽 `noti/update/#`와 실측 `emsp/all/update_monitor/noti/#`, payload 필드가 다르다(근거 동일).
  - [누락] 스텝 #3 Pass 조건에 SRS의 "진행률이 100%로 오표시되지 않음", "LED 및 Web HMI 상태와 일치" 2개 항목 추가(#2 Expected에는 있음).
  - [누락] SRS Fail Criteria 스텝이 없다. G2T-2332 #4와 같은 Fail 조건 스텝 추가를 제안한다.
- TC에만 있는 내용 (유지 권장): 없음.
- 참고: G2T-2332와 내용이 중복된다. MPU-MQTT-02를 별도로 다룰지 작성자 확인이 필요하다.

## AGSRS-460 [SRS][SID0704] Update Package Security, Signing & Encryption Verification (구형, 완료)
- 연결 TC: G2T-2334
- REQ 커버리지: SEC-01 서명 불일치 → install 전 중단 ✅ #1~#3 / SEC-01 슬롯·버전 유지 ❌ / SEC-02 payload sha256 불일치 ❌ / SEC-03 AES 키 없음/불일치(CBC·GCM) ❌ / SEC-04 암호화 sw-description 손상 ❌

### G2T-2334 [AC GEN2][...][EMS/MPU Software, Container & Boot Update] Signing(RSA) 검증 – 서명 불일치(변조) 시 설치 실패 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] #1 Data "서명 불일치한 SWU" → SRS Test Data 반영: "정상 서명·암호화 SWU에서 `sw-description.sig`만 변조 후 재포장(sw-description 암호문·payload 불변)".
  - [구체화] #1 Action에 SRS 설치 인자 병기: `swupdate -i <swu> -k /edge/sp/secrets/swupdate/swu_rsa_pub.pem -K /edge/sp/secrets/swupdate/swu_aes_cbc.key -v`.
  - [누락] SEC-01 Expected에 "install/preinstall 진입 전 중단, 슬롯·버전(BUILD_VERSION) 유지" 추가. 슬롯은 `mount`로 루트 파티션 확인(G2T-890 방식). BUILD_VERSION 확인 위치는 [확인 필요].
  - [누락] SEC-02~04는 연결 TC가 없다. 이 TC 뒤에 스텝을 추가하거나 별도 TC로 만드는 것을 검토한다. SEC-03은 SRS에 "키 3개 백업 후 원복"이 명시돼 있으므로 원복 스텝을 함께 넣는다.
- TC에만 있는 내용 (유지 권장): 없음.

## AGSRS-559 [SRS][SID0708] Remote Artifact Integrity & TLS Security Verification (구형, 완료)
- 연결 TC: G2T-2335
- REQ 커버리지: SRS 성공 TC(유효 SWU ADU 배포 Succeeded, apply 700) ✅ #1·#2 / 1 manifest/lookup 검증(identity 일치, artifact 1개 이상, fileNotFound 제외, download_filter 기록) ❌ / 2 HTTPS/mTLS·redirect HTTPS 제한 ❌ / 3 size/hash 검증·hash mismatch retry 후 최종 실패 ❌ / Production SHA-256 only, hash-less artifact 거부 ❌

### G2T-2335 [AC GEN2][...][Remote Update Download, Resume & Install Policy] Remote Artifact Integrity & TLS Security Verification — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] 스텝 #1 Expected(비어 있음) → "preflight/push가 오류 없이 종료되고 ADU에 deployment가 생성됨".
  - [누락] 제목의 핵심인 무결성 검증(hash) 확인이 없다. #2 Expected 보조로 "Update Monitor 로그에 artifact size/hash 검증 통과 기록" 추가를 제안하며, 로그 문구는 [확인 필요].
  - [누락] SRS에 실패 TC는 없지만 요구조건에 "hash mismatch → retry 한도 초과 시 최종 실패", "expected hash가 빈 artifact 다운로드 거부"가 명시돼 있다. 실험 가능한 방법(Blob/manifest 조작)이 있는지 [확인 필요] 후 스텝 추가를 검토한다.
- TC에만 있는 내용 (유지 권장): 없음(SRS 제품 TC 반영, 러너 명령·CLI 포함).

## AGSRS-556 [SRS][SID0702] Download, Batch & Device Update State Model Definition (구형, 완료)
- 연결 TC: G2T-1819
- REQ 커버리지: SRS 성공 TC(download/install/apply 상태 표시, adu_trigger 추적) ✅ #1 / 1 download 상태값·`get_firmware_download_status` 필드 ❌ / 2 batch 상태 NONE/QUEUED/EXECUTING/COMPLETED, active device ≤ 1, `NOTI_BATCH_UPDATE_PROGRESS` 필드 ❌(G2T-2133에서 일부 확인) / 3 device progress·ADU payload ❌ / SRS 실패 TC(장애 복구 후 계속 진행 또는 실패 상태·원인 표시) ❌

### G2T-1819 [AC GEN2][...][Site Update Orchestration, State & Recovery Process] Download, Batch & Device Update State Model Definition — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [확인 수단] 보조 확인으로 `mosquitto_sub -t 'emsp/all/update_monitor/noti/#' -v`를 구독한다. batch_update_progress에서 `current_status`(QUEUED→EXECUTING→COMPLETED), `batch_parallel_max`=1, `batch_active_devices` 1개 이하를 확인하는 Expected 추가를 제안한다.
  - [구체화] #1 Expected "adu_trigger 파일에서 추적 가능"을 구체화한다: 확인 명령(`ls -l /edge/etc/update_monitor/adu_trigger*/`, `cat`)과 기대 내용(session_id, completed marker 등).
  - [불일치·확인 필요] 경로: TC/SRS-556은 `/edge/etc/update_monitor/adu_trigger`이고, AGSRS-555는 `/edge/etc/update_monitor/adu_triggers/<safe_identity>`(복수형)이다. 근거: 555에 디렉터리 구조와 소유권이 자세히 적혀 있어 더 최신으로 보이지만 실측이 필요하다.
  - [누락] SRS 실패 TC: Action "ADU Site Update 중 장애 유발(예: 네트워크 단절) 후 복구" / Expected "update가 계속 진행되거나, 최종 실패 시 실패 상태와 원인이 표시됨" 추가. 장애 유도 방법은 [확인 필요].
- TC에만 있는 내용 (유지 권장): 없음.

## AGSRS-557 [SRS][SID0702] Batch SWU Input Validation, Priority Sorting & Continue-on-Fail Policy (구형, 완료)
- 연결 TC: G2T-1821, G2T-2264
- REQ 커버리지: 1 `files` path/device_type 필수, 빈 entry 제외, 전부 무효 시 reject ❌ / priority 정렬(bms, bpu, pcs, mi, eb, mcu, mpu) ✅ G2T-1821 #2·#3 / 2 parallel_max=1 순차 ✅ G2T-1821 #3 / 3 continue-on-fail ✅ G2T-2264 #1(실패 유도·확인 방법 없음) / 최종 result(성공 1개 이상 success) ❌ / `One or more batch items failed` ❌ / 4 restart 정책: needs_reboot=true → reboot ✅ G2T-1821 #6, needs_reboot=false → container restart ❌, restart 전 last_update.json/history.jsonl 기록 ✅ G2T-1821 #5

### G2T-1821 [AC GEN2][...][Site Update Orchestration, State & Recovery Process] 일괄 SWU 업데이트 순서 및 Continue-on-fail — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] #2 Expected "올바른 Batch Queue 정렬 확인된다" → "SRS priority(bms → bpu → pcs → mi → eb → mcu → mpu)에 따라 BMS → PCS → MPU 순서". 확인 수단은 `mosquitto_sub -t 'emsp/all/update_monitor/noti/#' -v`의 batch_update_progress `current_device` 변경 순서(AGSRS-354)를 제안한다.
  - [구체화] #3 Expected "순차적으로 수행된다" → "batch_active_devices 1개 이하, 한 장치 완료 후 다음 장치 시작".
  - [구체화] #5 Expected "History가 저장된다" → "`/edge/etc/update-history/last_update.json` 갱신, `history.jsonl`에 1줄 append, reboot 이전에 기록 완료".
  - [누락] needs_reboot=false 경로: MPU를 제외한 batch(BMS+PCS 등)로 Action "batch 완료 후 상태 확인" / Expected "system reboot 없이 container restart 수행" 추가.
  - [불일치·확인 필요] 제목에 "Continue-on-fail"이 있지만 스텝에 실패 유도가 없다. 실패 케이스는 G2T-2264/G2T-2266에서 다루는 것으로 보이며, 이 TC에 실패 케이스를 둘지 작성자 확인이 필요하다.
- TC에만 있는 내용 (유지 권장): 없음.

### G2T-2264 [AC GEN2][...][Site Update Orchestration, State & Recovery Process] Batch SWU Input Validation, Priority Sorting & Continue-on-Fail Policy — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] #1에 실패 유도 방법이 없다. Action에 "그중 1개(예: BPU)는 비정상 swu로 구성(G2T-2266 #3 방식)"을 병기하는 것을 제안한다.
  - [구체화] Expected "다른 장비들의 업데이트를 시도 해야 함"에 SRS 기준을 추가한다: "실패 item은 failed 기록, 다음 pending item 계속 실행, 성공 item 1개 이상이면 batch result = success, history에 `One or more batch items failed` 계열 메시지". 확인 수단은 `grep -oE '"result":"[a-z]+"' /edge/etc/update-history/last_update.json`.
  - [누락] 요구 4: batch 완료 후 container restart(또는 MPU 포함 시 reboot) 확인 Expected 추가.
- TC에만 있는 내용 (유지 권장): 없음.

## AGSRS-558 [SRS][SID0702] Update History Record, Session Metadata & Restart Recovery Policy (구형, 완료)
- 연결 TC: G2T-1822
- REQ 커버리지: 1 history.jsonl append + last_update.json 갱신 ✅ #2 / history record 필드(session id, trigger/source/flow/update type, result, error message, reboot/container restart 필요 여부, batch summary, artifact results, metadata) △ #2(result, needs_reboot만) / Web HMI·제품 화면 Last Update 결과 표시 △ #2("확인 필요"로 남아 있음) / 2 download session metadata(request_manifest/session_manifest/session_state.json) ❌ / 3 UM 재시작 시 downloading 세션 failed·cleanup ❌

### G2T-1822 [AC GEN2][...][Site Update Orchestration, State & Recovery Process] Update History Record, Session Metadata & Restart Recovery Policy — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] #2 Expected의 last_update.json 확인 필드에 SRS 항목을 추가한다: `session_id`, `trigger_type`, `needs_container_restart`, `metadata.batch_summary`(total/succeeded/failed), artifact별 결과, error message. 확인 명령 예: `cat /edge/etc/update-history/last_update.json`, `tail -n 1 /edge/etc/update-history/history.jsonl`, `grep -oE '"needs_(reboot|container_restart)":(true|false)' /edge/etc/update-history/last_update.json`.
  - [구체화] #1 Action에 SRS 선행 조건 "장치가 online 상태로 복귀한 뒤"를 추가한다(MPU reboot 이후 확인).
  - [확인 수단] Web HMI Last Update 결과 표시 화면 위치가 TC에서도 "확인 필요"로 남아 있다. SRS는 표시를 요구하므로 화면 위치를 확정해야 한다.
  - [누락] 요구 2·3(ADU 다운로드 경로): Action "ADU 다운로드 시작 후 session metadata 확인" / Expected "session별 디렉터리에 request_manifest.json, session_manifest.json, session_state.json(schema version, session id, phase, updated_at) 생성" 추가. metadata root 경로는 [확인 필요]. UM 재시작 복구는 AGSRS-560 제안과 같다.
- TC에만 있는 내용 (유지 권장): `current_system_partition`, `updated_partition` 확인, "needs_reboot는 MPU swu인 경우에만 True" 기준. SRS 반영 제안.

## AGSRS-354 [SRS][SID0702] Update Lifecycle MQTT Notification & Progress Broadcasting (구형, 완료)
- 연결 TC: G2T-2133, G2T-2134
- REQ 커버리지: TC-01 swupdate_progress 필드 ✅ G2T-2133 #3 / is_batch·batch_total ✅ / batch_completed 증가·current_device 변경 ✅ / update_end 1회 + batch_summary ✅ / Web UI Update Status 반영 ❌ / TC-02 batch_update_progress EXECUTING→COMPLETED ✅ G2T-2134 #3 / `results[].result = "failed"` ❌ / update_end failed + batch_summary.failed ≥ 1 ✅ / Web UI batch_info failed 반영 ❌ / 진행 중 두 번째 batch → rejected, 추가 notification 없음 ❌

### G2T-2133 [AC GEN2][...][Site Update Orchestration, State & Recovery Process] Update Lifecycle MQTT Notification & Progress Broadcasting (Success Case) — 판정: 양호
- 근거: SRS TC-01의 MQTT 항목(swupdate_progress 필드, batch 모드, batch_completed 증가, update_end 1회 + batch_summary)을 구독 명령과 실측 payload로 모두 확인한다. Web UI 반영은 보조 항목이다.

### G2T-2134 [AC GEN2][...][Site Update Orchestration, State & Recovery Process] Update Lifecycle MQTT Notification & Progress Broadcasting (Fail Case) — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] #3 Expected에 "batch_update_progress `results[].result = "failed"`"를 추가한다.
  - [누락] 중복 batch reject(SRS TC-02 명시): #3 뒤에 Action "batch 진행 중(EXECUTING) 다른 창에서 두 번째 batch 업데이트 요청" / Expected "두 번째 요청은 rejected, 두 번째 batch에 대한 추가 progress/update_end notification 없음" 추가.
  - [확인 수단] 보조로 "Web HMI Update Status의 batch_info에 failed 결과 반영"을 추가한다.
- TC에만 있는 내용 (유지 권장): 실측 update_end payload 예시(`trigger_type`, `needs_container_restart` 포함).

## AGSRS-353 [SRS][SID0702] SWUpdate CLI Execution Chain, Completion Judgment & Failure Handling (구형, 완료)
- 연결 TC: G2T-2266
- REQ 커버리지: TC-01 한 번에 1개 실행 ✅ #2 / 실패 item failed + EMS fault publish ✅ #2(확인 방법 없음) / 첫 실패로 중단 없음 ✅ #2 / 성공 1개 이상 → success ✅ #2 / `One or more batch items failed` ✅ #2 / finalize 후 container restart(MPU면 reboot) ❌(#2) / TC-02 손상 BPU swu 전 항목 ✅ #3 / item 성공 기준(cmd_host exit 0 AND UPDATE_END success) ❌

### G2T-2266 [AC GEN2][...][Site Update Orchestration, State & Recovery Process] SWUpdate CLI Execution Chain, Completion Judgment & Failure Handling — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] #2 "1개를 의도적으로 실패"에 SRS 예시를 병기한다: "예: BPU를 비정상 swu로 구성(SWUpdate/postinstall 실패)".
  - [누락] #2 Expected에 "batch finalize 후 container restart 수행(MPU 포함 시 system reboot)" 추가.
  - [구체화] #3 Action에 SRS 테스트 파일 조건을 추가한다: "파일명 `swupdate-image-bpu-update-invalid.swu`(Web UI 파일명 규칙 `swupdate-image-<device>-update-<version>.swu` 충족), 0바이트 또는 임의 텍스트, BPU 슬롯에 업로드, 다른 batch 미진행 상태".
  - [확인 수단] "EMS fault publish"와 "history 메시지" 확인 위치가 없다. history는 `grep -oE "One or more batch items failed" /edge/etc/update-history/history.jsonl`을 제안한다. EMS fault 확인 위치(Web HMI Error History 등)는 [확인 필요].
- TC에만 있는 내용 (유지 권장): 없음(SRS TC 반영).

## AGSRS-164 [SRS][SID0702] Firmware Backup Image Storage & Recovery Retention (구형, 완료)
- 연결 TC: G2T-531
- REQ 커버리지: 업데이트 성공 시 복구용 이미지 저장 ✅ #1 / 단일 image.img 또는 boot.img/app.img 저장 ❌ / `manifest.json`(layout, version) ❌ / 해시·권한·`current` 링크 ❌ / 저장 실패 시 경고만, 운영 버전 유지 ❌ / SRS TC 2: 실패한 펌웨어는 저장되지 않음 ❌

### G2T-531 [AC GEN2][...][Site Update Orchestration, State & Recovery Process] 복구용 펌웨어 이미지 저장 — 판정: 확인 필요
- 보완점 (기존 스텝 유지 전제):
  - [불일치·확인 필요] 대상 장치가 SRS 안에서도 다르다. 목적은 "PCS/BMS/BPU", SRS TC는 "PCS/MCU/BPU"(예시 출력에 mcu, pcs 디렉터리)이고, TC는 "BMS는 2뱅크라 저장 안 되는 것이 맞음"이다. 근거: TC의 BMS 미저장은 AGSRS-167(BMS A/B 자체 복귀)과 맞는다. SRS 목적 문구가 낡아 보이며 MCU 포함 여부 확인이 필요하다. SRS 보강 필요 가능.
  - [불일치·확인 필요] SRS 동작의 `manifest.json`, 해시, `current` 링크 요구가 SRS 자신의 예시 출력(디렉터리만 표시)과 맞는지 불명확하다. 실제 디렉터리 내용 확인 후 기준을 정해야 한다.
  - [구체화] #1 Expected "복구용 펌웨어가 저장 되어야 함" → "`ls -al /edge/etc/firmware_backups/<pcs|bpu|mcu>`에 이번 업데이트 버전 파일이 생성되고 수정 시각이 갱신됨".
  - [누락] SRS TC 2: Action "PCS 또는 BPU 업데이트 실패 유도 후 `/edge/etc/firmware_backups/` 확인" / Expected "실패한 펌웨어는 저장되지 않고 기존 백업 유지" 추가.
- TC에만 있는 내용 (유지 권장): "BMS는 2뱅크이므로 저장되지 않음". SRS 반영 제안.

## AGSRS-554 [SRS][SID0701] ADU Trigger Payload & StartFirmwareDownload Contract (구형, 완료)
- 연결 TC: G2T-1817
- REQ 커버리지: SRS 성공 TC(CASE별 package 등록) ✅ #1 / SRS 실패 TC(잘못된 identity → Site Update 시작 불가) ✅ #2(확인 수단 없음) / 1 manifest identity 해석·installed-criteria fallback ❌ / identity 해석 실패 시 ADU result file 실패 기록 ❌ / 2·3 `start_firmware_download` payload·응답(accepted/rejected/reason) ❌

### G2T-1817 [AC GEN2][...][Site Update Trigger & Request Contract] ADU Site Update Trigger Payload 계약 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [확인 수단] #2 Expected "장치는 Site Update를 시작할 수 없어야 함"의 확인 방법이 없다. SRS 요구 1을 근거로 "ADU result file(result.json)에 실패 결과 기록(resultCode = 0), Update Monitor에 start_firmware_download 요청 없음, ADU portal deployment 실패" 확인을 제안한다. result.json 확인 방식은 G2T-2135 참고. extendedResultCode 값은 [확인 필요].
  - [불일치·확인 필요] SRS 실패 TC 문구가 "ADU package를 등록할 수 없다"(포털 단계)와 "장치는 Site Update를 시작할 수 없다"(장치 단계)로 섞여 있다. 포털 import 자체가 거부되는 경우와 장치에서 거부되는 경우 중 무엇을 기대하는지 확인이 필요하다.
  - [구체화] #1 Expected에 "등록한 package로 배포 시 장치가 Site Update를 시작(start_firmware_download accepted)"을 추가할지 검토한다. accepted 확인 로그 문구는 [확인 필요].
- TC에만 있는 내용 (유지 권장): CASE 예시(TPO, SOLAR 등).

## AGSRS-555 [SRS][SID0701] ADU Trigger 중복/재시도 처리 (구형, 완료)
- 연결 TC: G2T-1818
- REQ 커버리지: SRS 성공 TC 1(동일 deployment 재전송 시 중복 미발생) ✅ #1 / 동일 identity session_id 재사용 ❌ / completed marker 시 install 신규 trigger 없이 성공 ❌ / SRS 실패 TC(ADU 진행 중 Web HMI 요청 거부) ❌ / SRS 성공 TC 3(완료 update 재배포 시 재설치 방지) ❌ / cleanup(agent 정지 시에만) ❌

### G2T-1818 [AC GEN2][...][Site Update Trigger & Request Contract] ADU Trigger 중복/재시도 처리 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [확인 수단] #1 보조 확인: `ls /edge/etc/update_monitor/adu_triggers/` 아래 identity 디렉터리가 1개이고 `cat .../session_id`가 재전송 전후로 같은지 확인.
  - [누락] SRS 실패 TC: Action "ADU Site Update download/install 진행 중 Web HMI > Service > Update > Firmware Update로 local 업데이트 요청" / Expected "Web HMI가 진행 중임을 표시하고 신규 요청 거부, ADU update는 중단·교체되지 않음" 추가.
  - [누락] SRS 성공 TC 3: Action "ADU update 정상 완료 후 동일 package 재배포" / Expected "재설치하지 않음(completed marker 존재), ADU portal/Web HMI에 이미 적용됨 또는 update 불필요로 해석 가능한 결과 표시" 추가.
- TC에만 있는 내용 (유지 권장): 없음.

## AGSRS-350 [SRS][SID0701] Update Request Reception, Validation & Single-Instance Dispatch (구형, 완료)
- 연결 TC: G2T-1820, G2T-2131
- REQ 커버리지: TC-01 업로드 후 In Progress ✅ G2T-2131 #2 / 한 번에 하나씩 ✅ G2T-2131 #3 / Firmware Update - Complete 화면 △ G2T-2131 #3("정상 업데이트"만) / TC-02 진행 중 재요청 거절 ❌(연결 TC 없음, G2T-2132(AGSRS-352)가 같은 절차) / invalid payload → rejected + reason ❌

### G2T-1820 [AC GEN2][...][Site Update Trigger & Request Contract] Swu 파일 업데이트 확인 — 판정: 확인 필요
- 보완점 (기존 스텝 유지 전제):
  - [불일치·확인 필요] TC는 `[IP_Address]:9111` SWU Update Page의 단일 swu 업로드이고, SRS-350은 Web UI → Service → Firmware Update(Update Monitor 경유)다. AGSRS-353은 "레거시 Web UI 단일 SWU 직접 호출"을 범위 밖으로 적고 있다. 근거: 9111 페이지가 레거시 직접 호출 경로라면 이 SRS의 검증 대상이 아닐 수 있으므로 현행 경로 여부 확인이 필요하다.
  - [구체화] #3 Expected "MPU 약 10초 후 Reset" 뒤에 "재부팅 후 버전 정보가 업데이트 버전으로 표시됨"을 추가한다(확인 위치는 Web HMI Main Dashboard, G2T-889 방식).
- TC에만 있는 내용 (유지 권장): "100% 진행 후 MPU 약 10초 후 Reset"이라는 경험 기반 시간 기준.

### G2T-2131 [AC GEN2][...][Site Update Trigger & Request Contract] Update Request Reception, Validation & Single-Instance Dispatch — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] #3 Expected "모든 FW가 정상적으로 업데이트 되어야 함" → SRS 합격 기준 "Firmware Update - Complete(또는 이슈 포함 완료) 화면 표시"를 추가한다.
  - [누락] SRS TC-02(진행 중 재요청 거절)를 다루는 연결 TC가 없다. G2T-2132와 같은 절차(창 B에서 재요청 → 창 A 진행 유지)를 이 TC #3 뒤에 추가하거나 G2T-2132를 참조하도록 할지 확인이 필요하다.
- TC에만 있는 내용 (유지 권장): 없음.

## AGSRS-352 [SRS][SID0701] Concurrent Execution Lock & Single-Instance Guarantee (구형, 완료)
- 연결 TC: G2T-2132
- REQ 커버리지: SRS TC-01(진행 중 재시작 → 첫 업데이트 유지, 동시 설치 없음) ✅ #1~#3 / SRS TC-02(SWU 2개 한 번에 하나씩) ❌(G2T-2131(AGSRS-350)이 같은 내용) / 락 획득 실패 시 rejected + reason ❌ / T±100ms 경합, 100회 반복, stale lock 감지·복구 ❌(SRS 본문과 TC 절이 서로 다름)

### G2T-2132 [AC GEN2][...][Site Update Trigger & Request Contract] Concurrent Execution Lock & Single-Instance Guarantee — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [확인 수단] #3 보조 확인: 장비 로그에서 두 번째 요청 거절 사유 `Batch update already in progress` 또는 `Update already in progress` 확인(AGSRS-350/555 문구). 로그 확인 명령은 [확인 필요].
  - [누락] SRS TC-02: Action "서로 다른 장치용 swu 2개(예: PCS + BMS) 등록 후 업데이트" / Expected "진행 중 장치가 한 번에 하나만 보이고, 하나가 끝난 뒤 다음 시작" 추가. G2T-2131 #3과 같으므로 참조로 대체할 수 있다.
  - [불일치·확인 필요] SRS 본문은 "전역 실행 락 파일, stale lock 자동 재생성, 100회 반복 중복 0건"이고, SRS TC 절은 "파일 락이 아니라 진행 중이면 거절 동작"이다. 근거: TC 절이 현행 구현을 설명하므로 본문이 낡은 것으로 보인다. TC는 TC 절 기준으로 맞춰져 있다. SRS 보강 필요 가능.
- TC에만 있는 내용 (유지 권장): 없음.

## AGSRS-171 [SRS][SID0706] Update Status LED Indication (Common) (구형, 완료)
- 연결 TC: G2T-417
- REQ 커버리지: Factory/Field USB 업데이트 LED(진행·성공·실패) ✅ #1·#2 / SWUpdate(Web HMI/원격) 업데이트 LED ❌

### G2T-417 [AC GEN2][...][USB, Offline & Secure Rescue Update] 업데이트 시 Internal LED 표시 (공통, 장치) — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [누락] SRS "모든 업데이트(Factory/Field/SWUpdate)": #2 뒤에 Action "Web HMI > Service > Update > Firmware Update로 swu 업데이트(성공/실패)" / Expected "업데이트 중 White LED 점멸, 성공 Green, 실패 Red" 추가. Web HMI 경로의 LED 패턴이 USB와 같은지는 [확인 필요].
  - [구체화] #1 "Factory/Field 이미지 전부 확인"을 Factory와 Field로 결과를 나눠 기록하도록 Expected에 명시하는 것을 제안한다.
- TC에만 있는 내용 (유지 권장): LED 색상 기준(White 점멸/Green/Red). SRS에 패턴 정의가 없으므로 SRS 반영 제안. AGSRS-177 예시는 "노란색 점멸"이라 다르다(아래 G2T-889 참조).

## AGSRS-379 [SRS][SID0706] Field SWUpdate USB Secure Installation (구형, 완료)
- 연결 TC: G2T-442
- REQ 커버리지: USB 삽입만으로 .swu 자동 검출 △ #1(Expected 모호) / 서명·암호화 검증 후 SWUpdate 설치 ❌ / 무결성 검증 필요(필드 신뢰 모델) ❌

### G2T-442 [AC GEN2][...][USB, Offline & Secure Rescue Update] Field USB 업데이트 지원 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] #1 Expected "Field USB 업데이트가 정상적으로 가능 해야 함" → "USB 삽입만으로 .swu 자동 검출(`journalctl -f`에서 `Started usb media swupdate service`), 서명/암호화 검증 통과 후 SWUpdate 설치, 재부팅 후 MPU 버전 갱신". 로그 문구는 G2T-889 실측 기준이며 검증 통과 로그 문구는 [확인 필요].
  - [누락] SRS 신뢰 모델(서명/암호화 필수): Action "서명 불일치 .swu를 담은 USB 삽입" / Expected "서명 검증 실패로 설치되지 않음, 루트 파티션·버전 유지" 추가를 검토한다(AGSRS-460 SEC-01과 같은 데이터 사용 가능).
- TC에만 있는 내용 (유지 권장): 없음.

## AGSRS-378 [SRS][SID0706] Factory USB Full Re-Imaging (Plaintext) (구형, 완료)
- 연결 TC: G2T-443
- REQ 커버리지: USB만으로 완전 초기화/재이미징 ✅ #1·#2 / Data 보존 불필요(전체 밀어쓰기) ✅ #3

### G2T-443 [AC GEN2][...][USB, Offline & Secure Rescue Update] Factory USB 업데이트 지원 — 판정: 양호
- 근거: SRS 요구(USB 재이미징, 데이터 미보존)를 USB 제작 → Factory Update → DB 초기화(비밀번호 초기화)로 모두 확인한다. SRS에 별도 수용 기준은 없다.

## AGSRS-178 [SRS][SID0706] USB Recognition, Hardened Mount & Untrusted Media Isolation (구형, 완료)
- 연결 TC: G2T-728
- REQ 커버리지: 선행조건 udev, FAT32 ✅ #1 / 유효 USB만 업데이트 인식 ✅ #1 / 마운트 실패 시 이벤트·로그 후 대기 ✅ #2·#3 / `/media/sd-xxx` 마운트 ❌ / ext4/NTFS/무라벨 마운트 금지 △ #1(선행조건에 표기, 확인 스텝 없음)

### G2T-728 [AC GEN2][...][USB, Offline & Secure Rescue Update] USB 인식 및 마운트 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] #2 Action "USB를 보드에 삽입한다"가 #1과 같아 어떤 USB인지 불명확하다. "ext4 / NTFS / 무라벨 USB를 삽입한다"로 구체화를 제안한다.
  - [누락] 부정 TC: #2 Expected에 "규격 외 USB는 마운트되지 않고 업데이트가 진행되지 않음(`mount | grep sd` 결과 없음)" 추가.
  - [불일치·확인 필요] SRS 마운트 경로는 `/media/sd-xxx`이고, G2T-889 실측 로그는 `/tmp/sda2`(`tmp-sda2.mount`)다. 근거: G2T-889 로그는 실측이라 SRS 경로가 낡았을 가능성이 있다. SRS 보강 필요 가능.
- TC에만 있는 내용 (유지 권장): 마운트 실패 로그 예시(`swupdate-usb@sda1.service: Failed with result 'exit-code'`).

## AGSRS-174 [SRS][SID0706] USB Automatic Update Execution & Force-Install Policy (구형, 완료)
- 연결 TC: G2T-729
- REQ 커버리지: 업데이트 모드 자동 진입 △ #1(요구 문장 재기술) / 최종 hash check ❌ / Erase·Write·Read-back ❌ / LED 진행 표시 ❌ / 결과 기록 + 플래그 클리어 ❌ / EXE-01 진행 메시지·10초 내 재부팅·버전 갱신·설정 유지 ❌ / EXE-02 USB 꽂은 채 재부팅 시 재설치 없음 ❌

### G2T-729 [AC GEN2][...][USB, Offline & Secure Rescue Update] USB 자동 업데이트 실행 (장치) — 판정: 확인 필요
- 보완점 (기존 스텝 유지 전제):
  - [불일치·확인 필요] SRS가 범용 부트로더 모델(업데이트 플래그로 업데이트 모드 부팅, Erase 후 Write, `Verifying...` → `Writing...` → `Done`, v1.0→v1.1)로 쓰여 있다. 실제 제품은 swupdate-usb 서비스와 A/B 파티션 구조다(G2T-889/890 로그: `swupdate-usb@`, `mmcblk2p2`↔`p6`). 근거: 같은 폴더 TC의 실측 로그와 SRS 용어가 다르다. SRS 보강 필요 가능.
  - [구체화] #1 Expected(요구 문장 재기술) → 실측 가능한 기준: "USB 삽입 후 사용자 개입 없이 설치 → 자동 재부팅 → 버전 갱신(Web HMI Main Dashboard), 사용자 설정값 유지(EXE-01 Pass Criteria)".
  - [누락] EXE-02: Action "업데이트 성공 후 USB를 제거하지 않은 상태로 재부팅" / Expected "동일 파일로 재설치하지 않고 일반 부팅" 추가. 현행 제품의 재설치 방지 동작은 [확인 필요].
- TC에만 있는 내용 (유지 권장): 없음.

## AGSRS-173 [SRS][SID0706] Runtime USB Detection, Validation & Safe Reboot (구형, 완료)
- 연결 TC: G2T-730
- REQ 커버리지: 런타임 hot-plug 감지 △ #1(요구 문장 재기술) / 백그라운드 파일 검증 ❌ / 안전 종료(상태 sync, 제어 출력 safe state) ❌ / 무효 USB 무시 ❌ / RT-01 5초 내 검증, `Safe Shutdown Initiated`, 재부팅 ❌ / RT-02 무관 USB 삽입 시 재부팅 없음 ❌

### G2T-730 [AC GEN2][...][USB, Offline & Secure Rescue Update] 런타임 USB 감지 및 재부팅 (장치) — 판정: 확인 필요
- 보완점 (기존 스텝 유지 전제):
  - [불일치·확인 필요] SRS에 범용 문구(모터/제어 출력, `firmware.bin`, `update.json`, `Safe Shutdown Initiated`, 부트로더 업데이트 모드)가 많다. 실제 제품의 런타임 USB 처리(swupdate-usb 서비스가 `/tmp/sdaX/*.swu`를 찾아 설치)와 맞는지 불명확하다. 근거: G2T-889 실측 로그(`Started usb media swupdate service`, `Unable to open /tmp/sda2/*.swu`). SRS 보강 필요 가능.
  - [구체화] #1 Expected를 실측 가능한 형태로 바꿀 것을 제안한다: "`journalctl -f`에서 USB 감지(`Started usb media swupdate service`) 확인, 유효 .swu 설치 후 자동 재부팅". "안전 조건" 정의는 [확인 필요].
  - [누락] RT-02: Action "빈 USB 또는 문서 파일만 있는 USB를 런타임에 삽입" / Expected "USB 마운트 로그는 남지만 swu 없음으로 무시(`Unable to open /tmp/sdaX/*.swu`), 재부팅 없이 정상 동작 유지" 추가.
- TC에만 있는 내용 (유지 권장): 없음.

## AGSRS-177 [SRS][SID0706] Field USB Update (구형, 완료)
- 연결 TC: G2T-889, G2T-890
- REQ 커버리지: 1 USB 자동 인식(FAT32/exFAT) ✅ G2T-889 #1 / 2 LED 진행·성공·실패 △ G2T-889 #1(진행만), 성공·실패 ❌ / 3 USB 메모리에 로그 기록 ✅ G2T-889 #3(경로 미명시) / 4 Fail-safe(A/B) △ G2T-890(기대 파티션 확인 필요) / MPU 외 FW USB 업데이트 ❌ / USB-01 자동 재부팅·버전 갱신 ✅ G2T-889 #2(재부팅 미명시)

### G2T-889 [AC GEN2][...][USB, Offline & Secure Rescue Update] Field USB 업데이트 지원 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] #1 "USB 인식 Log" 예시에 `Unable to open /tmp/sda2/*.swu`, `status=1/FAILURE`처럼 swu가 없는 파티션의 실패 로그가 섞여 있다. 업데이트 시작을 판단할 성공 로그(swu 검출/설치 시작) 문구를 추가하는 것을 제안한다. 문구는 [확인 필요].
  - [누락] SRS LED 성공 표시와 USB-01 자동 재부팅: #2 Action 앞에 Expected "업데이트 완료 시 Green LED, 이후 자동 재부팅" 추가.
  - [구체화] #3 Expected에 로그 파일 위치를 명시한다. SRS 예시는 `/logs/update_log.txt`이고 실제 경로는 [확인 필요].
  - [누락] "MPU 외 FW도 USB로 업데이트 가능": USB에 하위 FW(예: PCS/BMS swu)를 함께 넣어 업데이트 → 해당 장치 버전 갱신 확인 스텝 추가를 검토한다. 하위 FW 지원 형식은 [확인 필요].
  - [불일치·확인 필요] LED 진행 표시가 TC는 "White Flashing", SRS는 "예: 진행 중 노란색 점멸"이다. 근거: SRS는 "예시"로 적혀 있고 G2T-417도 White라 TC가 현행일 가능성이 높다. TC 유지, SRS 보강 필요 가능.
- TC에만 있는 내용 (유지 권장): `journalctl -f` 확인, Web HMI Main Dashboard 버전 확인.

### G2T-890 [AC GEN2][...][USB, Offline & Secure Rescue Update] Field USB 업데이트 지원 (업데이트 실패 Case) — 판정: 확인 필요
- 보완점 (기존 스텝 유지 전제):
  - [불일치·확인 필요] TC #3 Expected는 "FW 업데이트 실패 후 파티션이 전환되어야 함(`/dev/mmcblk2p6`)"이다. SRS 요구 4는 "Flashing 중 전원 차단 시 Brick 방지를 위한 A/B 롤백"이다. 근거: 일반적인 A/B 롤백이라면 실패 시 기존 파티션(`mmcblk2p2`)이 유지되어야 한다. "전환"이 기존 Active로 복귀한다는 뜻인지(예: p6에서 시작한 경우), 기록 중이던 Passive로 넘어간다는 뜻인지 확인이 필요하다. 시작 파티션에 따라 기대값이 달라지므로 #1 결과와 비교하는 형태로 기술하는 것을 제안한다.
  - [구체화] #2 Expected(비어 있음) → "업데이트 중단, LED Red 표시(SRS 실패 적색)".
  - [누락] SRS 요구 3: #3 뒤에 Action "USB 메모리(분리 시 재삽입 후 PC에서) 로그 확인" / Expected "실패 결과와 에러 상세가 기록됨" 추가. 전원 OFF 케이스에서 로그가 남는지는 [확인 필요].
  - [구체화] #3 Expected에 "재부팅 후 정상 부팅(Brick 아님), 업데이트 이전 버전으로 정상 동작"을 추가한다.
- TC에만 있는 내용 (유지 권장): `mount`로 루트 파티션(`mmcblk2p2`/`p6`)을 확인하는 방법. SRS 반영 제안.
