# 06-sw-update-a 점검 결과
- TC 31건 / SRS 23개 / 양호 2 · 보완 권장 19 · 확인 필요 10
- 그룹 요약:
  - **SRS 형태**: 23개 모두 `REQ-SIDxxxx-nn` ID가 없는 구형이다. 대부분 `Requirement` 문장 아래에 `TC-SIDxxxx-…` 절차(Objective/Procedure/Expected/Pass/Fail)가 들어 있다. 그래서 커버리지는 요구 문장과 SRS 내장 TC 단위로 판단했다. **AGSRS-457은 본문이 비어 있어** 비교할 수 없었다.
  - **SRS 복사형 TC가 많다**: 892/893/906/907/916/917/371/376/377/384/2395~2397/2430~2432는 SRS 내장 TC를 거의 그대로 옮겼다. 그래서 커버리지는 좋지만 **확인 명령·경로·변수 정의가 빠져 있다**. 예를 들어 `$CACHE_ROOT`/`$PART`/`$STATE`/`$SESSION`/`$LOG`/`$LOOKUP`의 정의가 없고, 권한 644나 `schema_version`을 확인하는 방법도 없다. Expected가 "확인된다"/"조건을 충족한다"로 끝나는 경우도 반복된다.
  - **SRS 낡음·내부 불일치**: AGSRS-328·329는 `result.json`, `stepCode`/`reasonCode`, `health_ok`/`apply_ok`를 쓴다. 실제 TC(G2T-392)는 `last_update.json`을 쓰며 이 필드들이 없다. AGSRS-569·571은 "요구사항" 절과 내장 TC 절이 서로 다르다(resume 기준: `downloaded_bytes` vs `.part` 크기 / SAS refresh: 5회 후 `failed` vs ≤3회 후 `url_refresh_required`). AGSRS-662는 `needs_manual`, 재시도 상한 TBD로 되어 있고 TC는 `needs_manual_recovery`, 상한 3을 쓴다. → "SRS 보강 필요 가능"으로 표시했다.
  - **경험 기반 TC(유지 권장)**: 2603(E00801A 에러 코드), 341·385·392·2400(`docker stop`, `kill -9 mcu_updater`, `spidev` rename 같은 실패 유도법), 372(실측 로그와 CPU 부하 스크립트), 545(`mount` 기반 파티션 확인)는 SRS보다 구체적이다. SRS 반영을 제안할 만하다.
  - **참고(실험실 규칙)**: OTA 다운로드 TC(2395/2396/2397/2431/2432)는 장비 셸에서 `jq`를 쓴다. 장비에는 `jq`가 없으므로 `grep -oE`로 대체해야 한다.

## AGSRS-362 [SRS][SID0710] Update History (history.jsonl) & Audit Trail Management (구형, 완료)
- 연결 TC: G2T-892, G2T-893, G2T-906
- REQ 커버리지:
  - history.jsonl append 저장·기존 레코드 수정/삭제 금지·라인별 독립 파싱 ✅ G2T-892 #2~#6, G2T-906 #1 (단, 기존 레코드가 유지되는지 확인하는 방법이 없음)
  - 필수 필드 7종(`session_id`, `timestamp_ms`, `result`, `batch_summary`, `artifacts.results[]`, `source_partition`, `target_partition`) ✅ G2T-906 #2, G2T-892 #6(session_id/timestamp_ms)
  - `batch_summary` 대상 수·성공/실패, `artifacts.results[]` 4필드 ✅ G2T-906 #3, G2T-892 #5(total)
  - source/target partition 기록·서로 다름 ✅ G2T-893 #3, G2T-906 #4 / "업데이트 전 부팅 파티션 = `source_partition`"을 실제 부팅 파티션과 대조 ❌
  - 파일 관리(jsonl, `\n`, 권한 644, `schema_version`) ⚠️ G2T-906 #5 (확인 방법 없음)
  - TC-SID0710-HIS-01 ✅ G2T-892 / HIS-02 ✅ G2T-893
  - Audit Integrity(AGSRS-189 hash chain·서명)는 SRS에 "향후 적용"으로 되어 있어 현재 점검 범위 밖이다.

### G2T-892 Update History 누적 생성 검증 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] #1과 #2 사이에 Action "업데이트 전 `wc -l /edge/etc/update-history/history.jsonl` 로 라인 수(N)를 기록하고, `head -n N /edge/etc/update-history/history.jsonl | md5sum` 값을 기록한다"를 추가한다. 그러면 Pass Criteria "기존 History 유지"를 판정할 근거가 생긴다.
  - [구체화] #3 Expected(현재 비어 있음)에 "라인 수 = N+1, `head -n N … | md5sum` 값이 업데이트 전과 동일(기존 레코드 미변경)"을 추가한다.
  - [확인 수단] #4 "JSON 파싱"의 도구가 정해져 있지 않다. 장비에서는 `tail -n 1 /edge/etc/update-history/history.jsonl | grep -oE '"(session_id|timestamp_ms|result)":[^,]+'` 로 주요 필드를 추출하고, 문법 검증이 필요하면 파일을 PC로 복사해 확인한다.
- TC에만 있는 내용 (유지 권장): 없음 (SRS HIS-01과 동일)

### G2T-893 A/B 파티션 이력 기록 검증 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [누락] SRS "업데이트 전 부팅 파티션은 `source_partition`에 기록": #1 Action에 "업데이트 전 `mount | grep ' / '` 로 현재 부팅 파티션 확인(예: `/dev/mmcblk2p2`)"을 추가한다. #3 Expected에 "`source_partition` = 업데이트 전 부팅 파티션, 재부팅 후 부팅 파티션 = `target_partition`"을 추가한다. (mmcblk2p2/p6 ↔ A/B 매핑은 [확인 필요]. G2T-545 #1·#3 예시 참고)
  - [구체화] #4 Pass Criteria "A/B 교번 규칙 만족"을 "직전 레코드의 `target_partition` = 이번 레코드의 `source_partition`"처럼 판정 가능한 문장으로 바꾼다(`tail -n 2 … | grep -oE '"(source|target)_partition":"[AB]"'`).
- TC에만 있는 내용 (유지 권장): #2의 `vi /edge/etc/update-history/history.jsonl` 확인 경로

### G2T-906 Update History 생성 및 관리 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] #1 앞에 전제 "배치 OTA 업데이트 1회 이상 수행 완료"를 명시한다. 지금은 업데이트를 수행하는 스텝이 없다.
  - [구체화] #1 Expected "history가 확인된다" → "마지막 라인에 신규 JSON 레코드가 추가되고 이전 라인은 변경 없음"(G2T-892에 제안한 라인 수/md5 비교와 동일)으로 바꾼다.
  - [확인 수단] #5 Expected "해당 조건들이 확인된다"에 확인 명령을 넣는다:
    - 권한: `stat -c '%a' /edge/etc/update-history/history.jsonl` → `644`
    - schema_version: `tail -n 1 /edge/etc/update-history/history.jsonl | grep -oE '"schema_version":[0-9]+'` → 값 존재
    - 라인 구분: `tail -c 1 /edge/etc/update-history/history.jsonl | od -c` → `\n`
  - [확인 수단] #2·#3 Expected "같은 기록이 확인된다"에 필드 존재 확인 명령을 넣는다: `tail -n 1 … | grep -oE '"(session_id|timestamp_ms|result|batch_summary|source_partition|target_partition|device_type|file_path|error_msg)"' | sort -u`
- TC에만 있는 내용 (유지 권장): #4 예시 값 `"source_partition":"A","target_partition":"B"`

## AGSRS-361 [SRS][SID0710] last_update.json Result Snapshot Management (구형, 완료)
- 연결 TC: G2T-907, G2T-916, G2T-917
- REQ 커버리지:
  - 실행마다 고유 `session_id` ⚠️ G2T-907 #1 (요구만 나열하고 고유성 비교는 없음)
  - `result` = success/failed ✅ G2T-916 #1, G2T-917 #1
  - `timestamp_ms` epoch ms ⚠️ G2T-907 #1 (형식 확인 방법 없음)
  - `artifacts.results[]` 4필드 ✅ G2T-907 #1, G2T-917 #1(error_msg)
  - `batch_summary` succeeded+failed=total ⚠️ G2T-916 #1(failed=0), G2T-917 #1("실패 개수가 증가함"으로 모호)
  - `current_system_partition`/`updated_partition` 서로 다름 ✅ G2T-907 #1, G2T-916 #1
  - `needs_reboot` ✅ G2T-916 #1 / `needs_container_restart` ⚠️ G2T-907 #1 (나열만)
  - JSON·`schema_version`·권한 644 ⚠️ G2T-907 #1, G2T-916 #2(644, 확인 방법 없음)
  - TC-REC-01 ✅ G2T-916 / REC-02 ✅ G2T-917
  - 참고(SRS 보강 필요 가능): G2T-392 #4의 실제 `last_update.json` 예시(MCU recovery 단건)에는 `flow_type`, `is_batch`, `metadata`, `trigger_type`, `error_message`가 있다. 또 `artifacts`가 객체이고 `batch_summary: {}`, `updated_partition`은 없다. SRS는 배치 성공/실패 스키마만 정의하고 단건·RECOVERY 흐름 스키마는 정의하지 않는다.

### G2T-907 last_update.info 생성 및 관리 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [확인 수단] #1 Expected가 SRS 요구 목록 그대로라 판정 수단이 없다. 아래 확인을 보조로 추가한다:
    - `timestamp_ms` epoch ms: `grep -oE '"timestamp_ms":[0-9]{13}' /edge/etc/update-history/last_update.json`
    - `schema_version`: `grep -oE '"schema_version":[0-9]+' …`
    - 권한: `stat -c '%a' /edge/etc/update-history/last_update.json` → `644`
    - 집계: `grep -oE '"(total|succeeded|failed)":[0-9]+' …` → succeeded + failed = total
  - [누락] `session_id` 고유성: #1 뒤에 Action "업데이트를 한 번 더 수행한 뒤 `session_id`를 이전 값과 비교" / Expected "두 `session_id`가 서로 다름"을 추가한다(또는 `tail -n 2 /edge/etc/update-history/history.jsonl | grep -oE '"session_id":"[^"]+"'`로 비교).
- 참고: 제목의 `last_update.info`는 SRS·본문의 `last_update.json`과 다르다(오기로 보임).

### G2T-916 정상 배치 업데이트 결과 기록 검증 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] #1에 전제 "배치 구성(MPU `.swu` 포함 여부)"을 명시한다. Expected `needs_reboot=true`는 MPU가 포함될 때만 성립한다. MCU 단건 예시(G2T-392 #4)에서는 `needs_reboot=false`, `needs_container_restart=true`였다.
  - [누락] SRS 후처리 플래그: #1 Expected에 "`needs_container_restart` 값이 배치 구성에 맞게 기록됨"을 추가한다(기대값은 [확인 필요]).
  - [구체화] #1 Expected "`updated_partition` 값이 현재 파티션과 다름" → "`updated_partition` ≠ `current_system_partition`"
  - [확인 수단] #2 "파일 권한 644"에 `stat -c '%a' /edge/etc/update-history/last_update.json`을 추가한다.
  - [누락] SRS Fail Criteria(파일 미생성, JSON 파싱 실패, batch_summary 값 불일치)를 Fail Criteria 스텝으로 추가한다(G2T-917 형식과 동일).

### G2T-917 부분 실패 결과 기록 검증 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] #1 Expected "batch_summary 실패 개수가 증가함" → "`batch_summary.failed` = 손상 파일 수(≥1), `succeeded + failed = total`"
  - [구체화] #1 Expected에 "실패 디바이스의 `artifacts.results[].result="failed"`, 정상 디바이스는 `"success"`"를 추가한다. 판정은 `grep -oE '"(device_type|result|error_msg)":"[^"]*"' /edge/etc/update-history/last_update.json`로 한다.
- TC에만 있는 내용 (유지 권장): #1의 `vi` 확인 경로

## AGSRS-457 [SRS][SID0704] SWUpdate-Based MPU Update (구형, 완료 — **본문 없음**)
- 연결 TC: G2T-2603, G2T-345
- REQ 커버리지: SRS description이 비어 있어(getJiraIssue evidence로 재조회해도 비어 있음) 비교할 수 없다. 상위 AGSRS-400(SysRS)과 구현 EWP-316만 연결되어 있다. → SRS 보강 필요 가능

### G2T-2603 SWUpdate-Based MPU Update Error — 판정: 확인 필요
- 보완점 (기존 스텝 유지 전제):
  - [불일치·확인 필요] SRS 본문이 없어 E00801A 에러 코드, 실패 후 자동 재부팅, 재부팅 후 에러 해제가 요구사항인지 확인할 수 없다. TC 쪽 로그 문구(`diagMonitor::mDiagMonitorData error<E00801A>`)가 구체적이므로 TC를 기준으로 SRS 본문 작성을 권장한다.
  - [구체화] #1 Action "Text Editor로 EMS FW 압축파일 수정"에 대상 파일 형식(`.swu`)과 수정 범위를 명시한다(예: 파일 끝 일부 바이트 변경). 재현성을 높이기 위해서다.
- TC에만 있는 내용 (유지 권장): E00801A 발생·Error History 표시·재부팅 후 해제 확인(#2~#4) → SRS 반영 제안

### G2T-345 SWUpdate-Based MPU Update Error — 판정: 확인 필요
- 보완점 (기존 스텝 유지 전제):
  - [불일치·확인 필요] SRS 본문이 없다. 또 TC 제목은 "Error"이지만 내용은 정상 MPU 업데이트 성공 절차다. 정상 경로 TC가 맞는지 확인이 필요하다.
  - [구체화] #3 Expected "바뀐 버전 확인"에 "업데이트 전 Dashboard 버전을 #1에서 기록하고, 완료 후 파일명 버전(예: `X030130`)과 일치"를 추가한다.
- TC에만 있는 내용 (유지 권장): Web HMI Service > update > Firmware Update 업로드 절차
- 참고: #1 접속 URL 표기가 `192.168.0.3:8080`과 `:9111`로 섞여 있다.

## AGSRS-469 [SRS][SID0704] Precheck & Exceptional Case Handling (구형, 완료)
- 연결 TC: G2T-341
- REQ 커버리지: swupdate→update_monitor precheck 요청 ⚠️ / approved 시 진행(PRE-01) ✅ G2T-341 #1 / reject 시 실패 종료(PRE-02) ⚠️ G2T-341 #2 (유도 방법이 SRS와 다름) / reject 후 시스템 정상 유지 ❌

### G2T-341 Precheck & Exceptional Case Handling — 판정: 확인 필요
- 보완점 (기존 스텝 유지 전제):
  - [불일치·확인 필요] reject 유도 방법이 다르다. TC는 "업데이트 진행 중 `docker stop ac_system_gen2`"이고, SRS는 "update_monitor가 precheck에 reject를 반환하도록 설정"이다. precheck는 설치 단계 진입 전에 일어나므로, 진행 중에 컨테이너를 멈추면 precheck 이후 실패일 수 있다. 컨테이너 정지 시점(업로드 전/precheck 전)을 명확히 해야 한다. SRS에는 reject 설정 방법이 없어 TC 방식이 실용적일 수 있으며, 이 경우 SRS에 반영을 제안한다.
  - [확인 수단] SRS Evidence(update_monitor approved 로그, swupdate installation 시작 로그, 최종 성공 로그): #1 Expected에 "`journalctl -u docker-loader | grep -i precheck`로 approved 확인"을 보조로 추가한다(정확한 로그 문구는 [확인 필요]).
  - [누락] PRE-02 Pass "설치 단계 진입 없음 / 시스템 상태 정상 유지": #2 뒤에 Action "`docker start ac_system_gen2` 후 Web HMI 접속·버전 확인" / Expected "설치 미진행으로 버전 변경 없음, 시스템 정상 복귀"를 추가한다.
- TC에만 있는 내용 (유지 권장): `docker stop`으로 reject를 유도하는 방법
- 참고: #1 링크 표기에 서로 다른 IP 2개(`192.168.10.20:9111`, `192.168.20.3:8080`)가 섞여 있다.

## AGSRS-468 [SRS][SID0704] Factory USB Hot-Plug & Cold-Boot MPU Update (구형, 완료)
- 연결 TC: G2T-342
- REQ 커버리지: Hot-Plug 자동 업데이트(USB-01) ✅ #1 / Cold-Boot 자동 업데이트(USB-02) ✅ #2 / White 점멸·Green 점등·Red 점등(USB-03) ✅ #1·#2 / USB 제거 후 재부팅 결과 유지 ⚠️ (USB 제거 스텝 없음) / 자동 시작 여부 ⚠️

### G2T-342 USB-Based MPU Update — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [누락] SRS "USB 제거 후 재부팅해도 업데이트 결과 유지": #1·#2 각각 뒤에 Action "Factory USB 제거 → 재부팅 → Web HMI Dashboard 버전 확인" / Expected "USB 이미지 버전 유지(롤백 없음)"를 추가한다.
  - [구체화] 전제에 "업데이트 전 현재 버전 기록"을 추가하고, Expected "재부팅 후 업데이트 정상 반영"을 "재부팅 후 버전 = USB 이미지 버전"으로 바꾼다.
  - [구체화] SRS Fail "USB 삽입해도 업데이트 미시작": #1·#2 Expected에 "USB 삽입(또는 전원 ON) 후 별도 조작 없이 업데이트 자동 시작(White LED 점멸 시작)"을 추가한다.

## AGSRS-466 [SRS][SID0704] Update Status Indication (LED Control) (구형, 완료)
- 연결 TC: G2T-343
- REQ 커버리지: 진행 중 White blink(LED-01) ✅ #1 / 성공 Green ON(LED-02) ✅ #1 / 실패 Red ON(LED-03) ✅ #2

### G2T-343 Update Status Indication (LED Control) — 판정: 양호
- 근거: SRS LED-01~03의 세 상태와 실패 유도 조건(손상 이미지, 네트워크 차단, 용량 부족)과 트리거 경로(Server HMI/Web HMI/Azure)가 모두 TC에 반영되어 있고, Expected가 색·점멸 여부로 구체적이다.

## AGSRS-458 [SRS][SID0704] MPU Update Progress & State Visibility (구형, 완료)
- 연결 TC: G2T-344
- REQ 커버리지: progress 주기 갱신·0→100% 증가(PROG-01) ✅ #1·#2 / SWUpdate 웹서버 progress와 Web HMI progress의 일관성 ⚠️ (동시 관찰 없음) / 역행·음수·100% 초과 없음 ⚠️ / 실패 시 progress 처리(PROG-02) ❌

### G2T-344 Update Progress Visibility — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [누락] PROG-02: #2 뒤에 Action "손상된 이미지로 업데이트 시도 > Web HMI 업데이트 진행 상태 확인" / Expected "실패 후 Progress 증가 멈춤, 100% 표시 안 됨, Web HMI가 실패 상태로 전환, Red LED 점등(G2T-343 #2와 일치)"을 추가한다.
  - [구체화] #1·#2 Expected에 "Progress가 역행(감소)하지 않음, 음수/100% 초과 값 없음"을 추가한다(SRS Fail Criteria).
  - [구체화] SRS PROG-01 "Web HMI progress가 SWUpdate progress와 일관되게 증가": #1에 "SWUpdate 웹서버 화면을 동시에 열어 두 진행률을 비교"를 보조로 추가한다.
- TC에만 있는 내용 (유지 권장): #2 Server HMI 경로(절차 보완 예정 메모 포함)

## AGSRS-472 [SRS][SID0704] Post-Update Boot Stability & Boot Loop Prevention (구형, 완료)
- 연결 TC: G2T-387
- REQ 커버리지: Kernel panic/boot error 없음(BOOT-01) ✅ #2 / login·SSH 가능 ✅ #4 / critical service 정상 ⚠️ #3 (Expected 모호) / 1회 재부팅 후 안정·10분 유지·uptime 증가(BOOT-02) ✅ #4

### G2T-387 Update Boot Stability & Boot Loop Prevention — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] #3 Expected "모든 시스템이 정상 동작" → "`systemctl --failed` 결과 `0 loaded units listed`"
  - [확인 수단] SRS Pass 예시 기준: #3에 보조 확인 `systemctl status docker-loader` → `Active: active (running)`, `docker ps` → `ac_system_gen2` `Up`을 추가한다.
  - [구체화] #4 "SSH > last booting" → SRS 명령 `last reboot`으로 명시한다. Expected에 "업데이트 후 reboot 기록 1건 추가 외 추가 reboot 없음"을 추가한다.
- TC에만 있는 내용 (유지 권장): 없음 (SRS BOOT-01/02와 동일 흐름)

## AGSRS-465 [SRS][SID0704] A/B Partition Switch & Safe Reboot After Update (구형, 완료)
- 연결 TC: G2T-545
- REQ 커버리지: 업데이트 후 재부팅 → A/B 파티션 전환 확인 ✅ #1~#3 (SRS는 `lsblk`, TC는 `mount`) / "Safe Reboot routine"은 SRS에 정의가 없음 → SRS 보강 필요 가능
- 참고: TC #1 예시는 `(rw,relatime)`, #3 예시는 `(ro,relatime)`이다. 전환 후 rootfs가 ro로 마운트되는 것이 의도된 동작인지 확인을 권장한다.

### G2T-545 Safe Reboot Control After Update — 판정: 양호
- 근거: SRS 유일 요구(재부팅 후 A/B 전환 확인)를 `mount` 전/후 비교(`mmcblk2p2` → `mmcblk2p6`)로 확인한다. SRS의 `lsblk`는 보조 확인 수단일 뿐이므로 기존 방식을 유지한다.

## AGSRS-580 [SRS][SID0713] Manual Rollback API & Scope (구형, 완료)
- 연결 TC: G2T-2375
- REQ 커버리지: Rollback API(MQTT `emsp/all/update_monitor/cmd/rollback` / Web-HMI) ✅ #2·#4 / 요청 필드(`device_type`, `device_id`, `operator_id` 필수, `reason` 선택) ❌ / RollbackExecutor 4단계(backup 존재→무결성→load→버전 검증) ⚠️ #2 / backup 미존재 시 거부(RBK-02) ✅ #3·#4 / 지원 범위(MCU/PCS/BPU) ⚠️

### G2T-2375 Manual Rollback API & Scope — 판정: 확인 필요
- 보완점 (기존 스텝 유지 전제):
  - [불일치·확인 필요] TC #2 Data에는 "현재 기능 미구현 / 수동 Rollback 방법 확인 후 보완 예정"으로 되어 있지만 SRS 상태는 완료다. 구현 여부를 확인해야 한다.
  - [구체화] #2·#4 MQTT 명령에 SRS 요청 필드를 넣은 예시를 추가한다: `mosquitto_pub -t 'emsp/all/update_monitor/cmd/rollback' -m '{"device_type":"mcu","device_id":"0","operator_id":"<id>","reason":"tc"}'` (payload 형식은 [확인 필요])
  - [구체화] #2 Expected "Backup FW 버전과 비교" → "롤백 후 MCU 버전 = `/edge/etc/firmware_backups/mcu/0_metadata.json`의 `firmware_version`"(`grep -oE '"firmware_version":"[^"]+"' /edge/etc/firmware_backups/mcu/0_metadata.json`)
  - [구체화] #1 전제 경로를 SRS 형식 `/edge/etc/firmware_backups/{device_type}/{device_id}_current_backup.{ext}` + `{device_id}_metadata.json` 존재로 명시한다.
- TC에만 있는 내용 (유지 권장): 없음 (SRS RBK-01/02와 동일)

## AGSRS-662 [SRS][SID0713] Next-boot Recovery Dispatch (구형, 완료)
- 연결 TC: G2T-2398
- REQ 커버리지:
  - 부팅 시 flag(및 `.tmp`) 검사 ⚠️ (G2T-2400에서 확인, 2398에는 없음)
  - `needs_manual` flag 자동 recovery 제외 ❌ (다음 부팅에서 제외되는지 확인 없음)
  - MCU 무결성 통과 시 `/edge/host/mcu_updater recover 0` dispatch·성공 시 flag 삭제(DSP-01) ❌ (같은 SRS 연결 TC에는 없음. G2T-392 #3, G2T-2400 #6에서 유사 확인)
  - 재시도 상한 도달 → needs_manual(DSP-02) ✅ #1
  - 무결성 실패 → recover 미호출·needs_manual(DSP-03) ✅ #2
  - dispatch 전 `status=in_progress`·`recovery_attempt_count` +1 ❌
  - 운영자 알림(토픽 TBD) ❌
  - MI/BMS/CBOX/MiniHUB 처리 규칙: 예외 범위라 미언급

### G2T-2398 Next-boot Recovery Dispatch — 판정: 확인 필요
- 보완점 (기존 스텝 유지 전제):
  - [불일치·확인 필요] 상태값: TC는 `status : needs_manual_recovery`, SRS·AGSRS-577은 `needs_manual`이다. TC에 실제 로그 문구(`[RecoveryBackupGate] auto recovery stopped`)가 있어 구현 기준으로 보인다. → SRS 보강 필요 가능
  - [불일치·확인 필요] 재시도 상한: SRS는 "상한(TBD)", TC는 `recovery_attempt_count : 3`을 상한 초과 조건으로 쓴다. 상한 값(3)을 SRS에 반영하기를 제안한다.
  - [불일치·확인 필요] #2 전제 "정상 상태 = `status : in_progress`, count 0"이다. SRS DSP-01 전제는 `status=pending`이고, `in_progress`는 dispatch 직전에 UM이 갱신하는 값이다. flag 생성 시점의 초기 status가 어느 값인지 확인해야 한다.
  - [누락] DSP-01(Happy case): #1 앞에 Action "MCU 유효 백업 + flag(`recovery_attempt_count : 0`) 상태에서 재부팅" / Expected "`/edge/host/mcu_updater recover 0` 호출, 로그 `Recovery completed successfully`, `/edge/etc/update_states/mcu_0_update_in_progress.json` 삭제"를 추가한다.
  - [누락] DSP-02 "다음 부팅에서 제외": #1 뒤에 Action "같은 상태로 한 번 더 재부팅" / Expected "flag 유지, `mcu_updater recover` 미호출"을 추가한다.
  - [확인 수단] "recover 0 호출되지 않음"의 판정 방법으로 `journalctl -u docker-loader -b | grep -E 'RecoveryBackupGate|recover'`(또는 `/edge/log/update_monitor/update_monitor.log`)를 보조로 추가한다.
  - [누락·확인 필요] 운영자 알림(needs_manual 전환 시): SRS 토픽·payload가 TBD라 스텝 초안을 쓸 수 없다.
- TC에만 있는 내용 (유지 권장): `last_error` 문구(`automatic recovery stopped`, `no recoverable on-disk backup`)와 백업 `.bin`만 변조하고 `metadata.json`은 유지하는 유도법 → SRS 반영 제안
- 참고: #1 Expected 로그 끝부분 `attem_progress`가 잘린 것으로 보인다. 전체 로그 라인으로 보완을 권장한다.

## AGSRS-577 [SRS][SID0713] Recovery Flag Directory & Atomic State (구형, 완료)
- 연결 TC: G2T-2400
- REQ 커버리지: 디렉터리·파일명 규칙 ✅ #4 / 권한 755·644 ❌ / 필수 필드 8종 ❌ / `.tmp` 잔존 시 recovery 대상(FLG-01) ✅ #5·#6 / 업데이트 성공 시 flag 삭제(FLG-02) ⚠️ #7 (recovery 완료 후만 확인, 정상 업데이트 성공 후는 미확인) / 업데이트 시작 시 flag 생성 ⚠️

### G2T-2400 Recovery Flag Directory & Atomic State — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [누락] 필수 필드: #4 Expected에 "flag 파일에 `device_type`, `device_id`, `session_id`, `firmware_path`, `failure_reason`, `recovery_attempt_count`, `created_at_ms`, `status` 존재"를 추가한다. 확인은 `grep -oE '"(device_type|device_id|session_id|firmware_path|failure_reason|recovery_attempt_count|created_at_ms|status)"' /edge/etc/update_states/mcu_0_update_in_progress.json | sort -u`로 한다.
  - [누락] 권한: #4에 `stat -c '%a %n' /edge/etc/update_states /edge/etc/update_states/mcu_0_update_in_progress.json` / Expected "디렉터리 755, 파일 644"를 추가한다.
  - [누락] FLG-02: #7 뒤에 Action "Web HMI로 MCU 정상 업데이트 수행(중단 없음) > `ls /edge/etc/update_states/`" / Expected "업데이트 성공 후 `mcu_0_update_in_progress.json` 미존재"를 추가한다.
  - [구체화] #3 Expected에 "업데이트 진행 중 `/edge/etc/update_states/mcu_0_update_in_progress.json` 생성됨"(업데이트 시작 시 flag 생성)을 추가한다.
- TC에만 있는 내용 (유지 권장): `kill -9 mcu_updater`로 실패를 유도하는 방법, `.tmp` 수동 rename, `request_reboot` MQTT 재부팅 명령, Recovery 완료 로그 문구

## AGSRS-328 [SRS][SID0703] MPU Partition-Based Update, Health Check & Commit (구형, 완료)
- 연결 TC: G2T-368
- REQ 커버리지: AC1 패시브 쓰기 후 해시/사이즈 검증→재부팅 ⚠️ / AC2 `health_ok ≤ 60s` 커밋·미수신 시 active 유지 ⚠️ / AC3 `result.json` before/after 버전·stepCode·reasonCode ⚠️ / AC4 [SRS-EM-020] 재시도·중단 ⚠️ — 모두 SRS 문장을 그대로 옮겨 적었을 뿐 실행 스텝은 없다.
- SRS 낡음 근거: 같은 그룹의 최신 SRS(AGSRS-361/362)와 실제 TC(G2T-392 #4)는 `result.json`이 아니라 `/edge/etc/update-history/last_update.json`을 쓰고, `stepCode`/`reasonCode` 필드가 없다. `[SRS-EM-0xx]` 참조 문서도 이 그룹에서는 확인되지 않는다.

### G2T-368 Firmware File Management — 판정: 확인 필요
- 보완점 (기존 스텝 유지 전제):
  - [불일치·확인 필요] `result.json`/`stepCode`/`reasonCode`/`health_ok` 용어가 현재 구현과 맞는지 확인해야 한다. 맞지 않으면 SRS 보강(AGSRS-361·465·472 기준)이 필요하다.
  - [구체화] 확인 후 SRS AC를 실행 가능한 스텝으로 쪼개는 방향을 제안한다(기존 #1 문장은 유지): ① `mount`로 active 파티션 기록 → ② MPU `.swu` 업데이트 → ③ 재부팅 후 `mount`로 전환 확인(G2T-545 방식) → ④ 결과 파일 버전 기록 확인. health_ok 시간 측정 방법은 [확인 필요].
- 참고: TC 제목 "Firmware File Management"와 SRS 주제(MPU 파티션 업데이트·커밋)가 다르다.

## AGSRS-153 [SRS][SID0703] MCU/MI High-Speed Data Transfer Performance Requirements (구형, 완료)
- 연결 TC: G2T-371
- REQ 커버리지: 4,096 bytes 단일 패킷 MCU Update(HSD-01) ✅ #2~#5 / 최대 전송 속도·평균 처리량·CRC/Error rate 허용 기준·CPU/메모리 허용 범위·장시간 안정성 ❌ (SRS에 수치 기준이 없음 → SRS 보강 필요 가능) / MI 대상 ❌

### G2T-371 High-Speed Data Transfer Performance — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [확인 수단] #3 Expected "패킷 분할 없이 수신 처리 / CRC 오류 없음"의 판정 근거가 없다. mcu_updater 로그(`journalctl -u docker-loader | grep mcu_updater`)에서 Step 5 Data Transfer 패킷 크기와 CRC 결과를 확인하는 보조 수단을 추가한다(로그 문구는 [확인 필요]. G2T-372 #2 로그 형식 참고).
  - [누락·확인 필요] SRS 성능 요구(throughput, CPU/메모리)는 기준값이 없어 Expected 초안을 쓸 수 없다. 기준이 정해지면 전송 중 `top -b -n 1 | head -n 15`로 CPU/메모리를 기록하는 스텝을 추가할 수 있다.
- 참고: #1 요구 목록이 Action이 아니라 Data 칸에 들어가 있다.

## AGSRS-154 [SRS][SID0703] MCU Update Timing & Pre/Post Delay Requirements (구형, 완료)
- 연결 TC: G2T-372
- REQ 커버리지: SPI Stop 후 ≤10s 진입(TDC-01) ✅ #1·#7 / 완료 후 3s Delay → Version Check(TDC-02) ✅ #2·#8 / 재부팅 후 Version(TDC-03) ✅ #3·#9 / 부하 상태 경계(TDC-04) ✅ #4~#6

### G2T-372 Timing & Delay Control — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] #1·#7: ≤10s 측정의 끝점 로그가 없다. 시작점(`PHASE 2: Shutdown Device Manager (SPI controller)`)과 짝이 되는 "Update 실제 시작" 로그 라인(예: mcu_updater Step 1 MCU Reset)을 명시한다([확인 필요]).
  - [구체화] #8 Pass "3초 ± 허용 오차"에 오차 값이 없다. #2 실측(`13:09:45.188` → `13:09:48.191`, 약 3.0s)을 근거로 허용 오차를 정한다([확인 필요]. SRS에도 오차 값이 없음).
  - [누락] #6 뒤에 부하 정리 스텝 Action "`kill $(cat /tmp/sid0703_load/pids)`" / Expected "busy 값이 부하 전 수준으로 복귀"를 추가한다(장비 상태 원복).
- TC에만 있는 내용 (유지 권장): #1·#2 실측 로그(PHASE 2, `Waiting for MCU … (3 seconds)`, `Step 6 Complete: Firmware version verified`)와 #4·#5 `taskset`/`/proc/stat` 부하 생성·측정 스크립트 → SRS 반영 제안(TDC-04 부하 조건 70% 기준)

## AGSRS-156 [SRS][SID0703] MCU Firmware Transfer Data Integrity & CRC Verification (구형, 완료)
- 연결 TC: G2T-376
- REQ 커버리지: 패킷 재구성 파일 = 원본(DIV-01) ✅ #2·#3 / 패킷별 CRC·OK 후 다음 전송(DIV-02) ✅ #4·#5 / 최종 Hash 일치(DIV-03) ✅ #6·#7 / CRC 오류 시 재전송 또는 중단 ❌ / 무결성 실패 시 FW 미반영 ❌

### G2T-376 Data Integrity & Verification — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [누락] SRS 요구 "무결성 검증 실패 시 Firmware 반영되지 않음": #7 뒤에 Action "손상된 MCU FW 파일(내용 일부 수정)로 Web HMI MCU 업데이트 시도 > 로그 확인" / Expected "업데이트 실패(`[BATCH_UPDATE] mcu UPDATE_END: FAILED`), Web HMI MCU 버전 변경 없음"을 추가한다(G2T-385 #4 로그 형식, G2T-2603 손상 파일 유도법 참고).
  - [확인 수단] #4 "CRC 요청/응답 로그 확인"에 로그 위치와 검색어를 명시한다(`journalctl -u docker-loader | grep -iE 'mcu_updater.*crc'`. 문구는 [확인 필요]).
  - [확인 필요] #2 "재구성 파일 생성"과 #6 "Firmware Hash 확인"은 장비에서 할 수 있는 방법이 TC와 SRS 어디에도 없다. 수행 방법(도구·경로)을 정해야 한다.
- TC에만 있는 내용 (유지 권장): 없음 (SRS DIV-01~03과 동일)

## AGSRS-158 [SRS][SID0703] MI Firmware 3-Step Update & Corrupted Image Rejection (구형, 완료)
- 연결 TC: G2T-377
- REQ 커버리지: 유효 이미지 정상 업데이트(MI-01) ✅ #1 / 진행 상태 표시(Progress 0→100%) ✅ #1 / 손상 이미지 차단·기존 FW 유지(MI-02) ✅ #2

### G2T-377 MI Firmware Update — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] #1 Procedure "MI Update 시작"에 트리거 경로(예: Web HMI > Service > Update에 MI 파일 등록)와 로그 확인 위치(`journalctl -u docker-loader`)를 명시한다(경로는 [확인 필요]).
  - [구체화] #2 Expected "기존 Firmware 유지"의 판정을 위해, 전제에 "업데이트 전 MI 버전 기록(Web HMI)"을, Expected에 "재부팅 후 MI 버전 = 기록 값"을 추가한다.
- TC에만 있는 내용 (유지 권장): 없음 (SRS MI-01/02와 동일)

## AGSRS-155 [SRS][SID0703] MCU Firmware 6-Step SPI Update Process (구형, 완료)
- 연결 TC: G2T-384
- REQ 커버리지: Step 1~6 순차 진행 ⚠️ #3 (진행률 %로만 확인하고 opcode·단계 로그 확인은 없음) / Step 4 270ms Erase Stabilization ❌ / Step 5 4096-byte 패킷 ❌ / 완료 메시지·버전·정상 동작(TC-SID0703-01) ✅ #3~#5

### G2T-384 MCU Firmware 6-Step SPI Update Process — 판정: 확인 필요
- 보완점 (기존 스텝 유지 전제):
  - [불일치·확인 필요] 소요 시간 기준이 서로 맞지 않는다. #3 절차는 "약 3-10초 소요", #4 Pass는 "10 ~ 60초 범위"다(SRS 자체도 같은 불일치). G2T-372 #2 실측(13:09:29 → 13:09:48, 약 19초)을 근거로 기준을 하나로 정해야 한다.
  - [불일치·확인 필요] 파일 예시가 서로 맞지 않는다. 전제 `swupdate-image-mcu-update-Z020002.swu`, Data `mcu_verE0040007.bin`, 목표 버전 `0xE0040007`이 섞여 있다. 실제 버전 표기는 G2T-372 기준 `Z020121`/`0x5a020121`이다. 트리거도 TC/SRS는 "SWUpdate Server HMI"이지만 다른 TC는 Web HMI > Service > Update를 쓴다. SRS 예시가 낡았을 가능성이 있다.
  - [확인 수단] Step 1~6 진행 확인용 보조 수단: #3에 `journalctl -u docker-loader | grep -E 'mcu_updater.*Step [1-6]'` / Expected "Step 1~6 순서대로 SUCCESS/Complete 로그 출력"을 추가한다(G2T-372 #2의 `Step 1 SUCCESS`, `Step 6 Complete` 로그 근거).
- TC에만 있는 내용 (유지 권장): 없음 (SRS와 동일)

## AGSRS-157 [SRS][SID0703] SPI Communication Protocol (구형, 완료)
- 연결 TC: G2T-385
- REQ 커버리지: SPI 초기화 실패 시 업데이트 거부(TC-SID0703-001) ✅ #2~#4 / SPI Mode·Clock·패킷 구조·Timeout·연속 전송 유실 ❌ (SRS에 기준값과 TC가 없음 → SRS 보강 필요 가능) / CRC 검증 → AGSRS-156 소관

### G2T-385 SPI Communication Protocol — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [확인 수단] SRS 예상 결과 "디바이스 업데이트 진행 상태가 `"error"`로 보고"(TC #2 Data에도 있음): #4 Expected에 "Web HMI 업데이트 상태 또는 로그 `Device Update Progress [mcu_updater]`에서 상태 `error` 확인"을 보조로 추가한다(정확한 문구는 [확인 필요]).
  - [구체화] SRS 목적은 "업데이트가 시작되지 않음"이다. #4 Expected에 "MCU Reset(Step 1) 등 전송 단계 로그 미출력"을 추가한다.
- TC에만 있는 내용 (유지 권장): #3·#5 `spidev2.0` rename/복구와 #6 복구 후 성공 확인, `[BATCH_UPDATE] mcu UPDATE_END: FAILED/SUCCESS` 실측 로그

## AGSRS-329 [SRS][SID0703] MCU Firmware Apply Flow, Timeout & Retry Policy (구형, 완료)
- 연결 TC: G2T-392
- REQ 커버리지: AC1 CRC/해시 불일치 시 설치 금지 ❌ / AC2 `apply_ok ≤ 180s` 성공·미수신 타임아웃 ❌ / AC3 중단 시 안전 중단 ✅ #2 / AC4 `result.json` before/after·stepCode·reasonCode ⚠️ #4 (last_update.json으로 확인, 해당 필드 없음) / AC5·Recovery Policy next-boot recovery ✅ #3·#4 / "설치 실패 시 즉시 롤백 없이 flag만 기록" ❌

### G2T-392 MCU Firmware Apply Flow, Timeout & Retry Policy — 판정: 확인 필요
- 보완점 (기존 스텝 유지 전제):
  - [불일치·확인 필요] SRS AC4는 `result.json`에 before/after 버전·`stepCode`·`reasonCode`를 기록하라고 한다. TC #4 실측 `last_update.json`에는 `restored_version`만 있고 이 필드들이 없다. 실측 예시가 구현 기준이므로 SRS 보강 필요 가능.
  - [누락] Recovery Policy "즉시 롤백하지 않고 recovery flag만 기록": #2 뒤에 Action "재부팅 전 `ls /edge/etc/update_states/`" / Expected "`mcu_0_update_in_progress.json` 존재, 재부팅 전에는 recovery 로그 미출력"을 추가한다.
  - [누락·확인 필요] AC2 `apply_ok ≤ 180s`는 측정할 로그·유도 방법이 SRS에 없어 초안을 쓸 수 없다.
- TC에만 있는 내용 (유지 권장): #1 백업 경로 `/edge/etc/firmware_backups`, #2 `kill -9` 유도법, #3 recovery 로그, #4 `last_update.json` 전체 예시(`flow_type: RECOVERY`, `trigger_type: auto_recovery`) → SRS 반영 제안

## AGSRS-569 [SRS][SID0711] Persistent Download State & .part File Management (구형, 완료)
- 연결 TC: G2T-2395, G2T-2432
- REQ 커버리지:
  - `.part` 저장·완료 후 rename(DL-01) ✅ G2T-2395 #3·#5
  - 중단 시 `.part` 보존·persistent resume(DL-02) ✅ G2T-2432 #4~#9
  - State JSON 필수 12필드(`session_id`, `url`, `expected_size`, `downloaded_bytes`, `etag`, `last_modified`, `hash_algorithm`, `expected_hash`, `start_time_ms`, `last_update_time_ms`, `retry_count`, `status`) ❌
  - volatile 경로(`/tmp/edge`) 재부팅 시 failed·cleanup ❌
  - 저장 공간 2GB·오래된 completed 삭제 ❌ (SRS 내장 TC 없음)
  - SRS 내부 불일치(SRS 보강 필요 가능): 요구 절은 "State JSON 최소 1MB 단위 갱신", "복구 판단 = `.part` 크기와 `downloaded_bytes` 일치"이다. 반면 DL-02 절은 "state는 1MB마다 안 쌓인다", "resume 기준은 `downloaded_bytes`가 아니라 `.part` 파일 크기"라고 한다.

### G2T-2395 Persistent Download State & .part File Management — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [누락] SRS DL-01 Preconditions: #1 앞에 Action "캐시 정리 `rm -rf "$CACHE_ROOT/artifacts/<session_id>" "$CACHE_ROOT/metadata/<session_id>"`, download window open 확인, 아티팩트 64MB 이상 준비"를 추가한다.
  - [구체화] 변수 정의를 추가한다: `CACHE_ROOT=/edge/docker/update_monitor/custom_downloader`(SRS 목표 경로), `PART=$CACHE_ROOT/artifacts/<session_id>/<filename>.part`, `ART=$CACHE_ROOT/artifacts/<session_id>/<filename>`, `STATE=$CACHE_ROOT/metadata/<session_id>/<filename>.state.json`(#1 watch 경로 기준). `$SESSION` 경로는 [확인 필요].
  - [누락] State JSON 필수 필드: #5 Expected에 "`.state.json`에 SRS 필수 12필드 존재"를 추가한다(`grep -oE '"(session_id|url|expected_size|downloaded_bytes|etag|last_modified|hash_algorithm|expected_hash|start_time_ms|last_update_time_ms|retry_count|status)"' "$STATE" | sort -u`).
  - [누락] SRS DL-01 Fail Criteria(진행 중 `.part` 미관측 시 재시험, 완료 후 `.part` 잔존, 크기·hash 불일치)를 Fail Criteria 스텝으로 추가한다.
- 참고: #5에서 `jq`를 쓰는데 장비 셸에는 `jq`가 없다. `grep -oE '"(status|verified|expected_size|downloaded_bytes|final_sha256)":[^,}]+' "$STATE"`로 대체한다.

### G2T-2432 Persistent Download State & .part File Management_persistent 경로에서 중단 후 이어받기 — 판정: 확인 필요
- 보완점 (기존 스텝 유지 전제):
  - [불일치·확인 필요] resume 판단 기준이 다르다. TC #3·#5는 "`.part` 파일 크기 기준, `downloaded_bytes`와 달라도 정상"이고, SRS 요구 절은 "`.part` 크기가 `downloaded_bytes`와 일치해야 복구 대상"이다. TC는 SRS DL-02 절을 따르며 DL-02 절이 구현 설명(1MB마다 안 쌓임)을 담고 있어 더 최신으로 보인다. → SRS 요구 절 보강 필요 가능
  - [구체화] #6 Expected(현재 비어 있음)에 SRS DL-02 기대를 넣는다: "`Recovery resume candidate` + 동일 `session_id` + `part_bytes_total` > 0, 이후 `resume_offset=` 값 ≠ 0(`interrupt_at` 근처). `$PART` 크기가 0으로 떨어지지 않고 `interrupt_at` 근처에서 다시 증가"
  - [구체화] 전제에 SRS DL-02 조건을 추가한다: "persistent 경로 `/edge/docker/update_monitor/custom_downloader` 사용, 아티팩트 100MB 이상(권장 256MB), HTTPS Range 지원"
  - [누락] SRS Fail Criteria(`.part` 소실, `resume_offset=0`/`bytes=0-`, `.part` 0 후 재증가, hash 불일치, `.part` 잔존)를 Fail Criteria 스텝으로 추가한다.
- TC에만 있는 내용 (유지 권장): 없음 (SRS DL-02 절과 동일. #8은 DL-01 완료표를 재사용)
- 참고: #3·#5·#8·#9에서 `jq`를 쓰는데 장비 셸에는 `jq`가 없다. `grep -oE`로 대체한다.

## AGSRS-570 [SRS][SID0711] Artifact Identity Model & Validation (구형, 완료)
- 연결 TC: G2T-2396, G2T-2430
- REQ 커버리지:
  - identity(blobPath/etag/size/sha256) 변경 시 `.part` 폐기·0부터 재다운로드(ID-01) ✅ G2T-2396 #1~#5
  - SHA-256 불일치 시 폐기(ID-02) ✅ G2T-2430 #1·#2 (서버 미준비로 Blocked)
  - `expected_hash` 비어 있으면 다운로드 거부 / `hashType` 기본 SHA-256 / MD5 Dev 한정 ❌ (SRS 내장 TC 없음)
  - 완료 후 size 불일치 → failed·`.part` 삭제 ❌
  - resume 전 서버 ETag/Last-Modified 재검증·Content-Range 시작 offset 확인 ❌ (SRS ID-01 비고에서 "HTTP ETag만 변경"은 범위 밖으로 명시)

### G2T-2396 Artifact Identity Model & Validation — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] SRS ID-01 Preconditions(persistent cache, download window open, 아티팩트 64MB 이상, 동일 `session_id` 재투입 가능)를 #1 앞에 전제로 추가한다.
  - [구체화] #5 Expected에 SRS 판정 주의사항을 추가한다: "`state.json`에 `identity_mismatch` 문자열이 없는 것은 정상(성공 후 리셋). `failure_class`는 확인 대상 아님". 오판정을 막기 위해서다.
  - [누락] SRS ID-01 Fail Criteria(`resume_offset`이 `old_part_bytes` 근처, 이전 hash와 일치, 완료 후 `.part` 잔존)를 Fail Criteria 스텝으로 추가한다.
- 참고: #1·#4·#5에서 `jq`를 쓰는데 장비 셸에는 `jq`가 없다. `grep -oE '"(status|manifest_etag|last_resume_offset)":[^,}]+' "$STATE"`로 대체한다.

### G2T-2430 Artifact Identity Model & Validation_검증 실패 시 처리 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [누락] SRS "현재 장비에서 skip 중인지 확인": #1 앞에 Action "`grep -E 'verify_hash: hash mismatch; skipping verification|no manifest sha256' "$LOG" | tail`" / Expected "로그가 출력되면 서버 미준비 구간 → TC Blocked로 기록하고 실행하지 않음"을 추가한다.
  - [확인 수단] #2 Expected 판정 명령을 추가한다(SRS ID-02 step 4): `ls "$CACHE_ROOT/artifacts/<session_id>"`, `test ! -f "$ART"`, `test ! -f "$PART"`, `grep -oE '"(status|failure_class|last_error|verified)":[^,}]+' "$STATE"`, `mosquitto_pub -t 'emsp/update_monitor/manual/req/get_firmware_download_status' -m '{}'`
  - [구체화] #1 전제에 SRS "서버 준비 후" 조건(서버 catalog SHA-256 제공, 장비 hash skip 제거 또는 검증 강제 모드 기본)을 명시한다.
- TC에만 있는 내용 (유지 권장): 없음 (SRS ID-02와 동일)

## AGSRS-571 [SRS][SID0711] SAS Token Refresh & Same-Offset Resume Loop (구형, 완료)
- 연결 TC: G2T-2397, G2T-2431
- REQ 커버리지:
  - 401/403 → `URL_REFRESH_REQUIRED` 분류(실패 아님) ✅ G2T-2397 #2, G2T-2431 #2
  - manifest re-lookup·새 SAS ✅ G2T-2397 #3
  - same-offset resume·Range·206 ✅ G2T-2397 #4 (206/Content-Range는 "가능하면")
  - lookup 실패 시 무한 루프 없이 `.part` 보존 ✅ G2T-2431 #3
  - refresh 사유(401/403/timeout)·성공/실패 telemetry ⚠️ (`last_http_status`, `sas_refresh_count`만 확인)
  - SRS 내부 불일치(SRS 보강 필요 가능): 요구 절은 "exponential backoff 5초~5분, 최대 5회, 초과 시 `failed` + `.part` 보존"이다. 반면 SAS-02 절은 "`sas_refresh_count` ≤ 3 후 `url_refresh_required`, `status=failed`/`retry_count=5`를 기다리지 않음"이라고 한다.

### G2T-2397 SAS Token Refresh & Same-Offset Resume Loop — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] SRS SAS-01 Preconditions(download window open, 아티팩트 64MB 이상, lookup context 있는 세션, 403 유도 방법: 짧은 SAS TTL 또는 부분 다운로드 후 서버 403 전환/`se=<과거시각>`)를 #1 앞에 전제로 추가한다.
  - [구체화] `$LOG`/`$STATE`/`$SESSION`/`$LOOKUP`/`$PART` 경로 정의를 추가한다(`$LOG`는 G2T-2432 #6 기준 `/edge/log/update_monitor/update_monitor.log`로 보임. 나머지는 [확인 필요]).
  - [누락] SRS SAS-01 Fail Criteria(403 한 번에 `failed` + `.part` 삭제, `resume_offset=0`, lookup context가 있는데 `sas_refresh_count` 없음)를 Fail Criteria 스텝으로 추가한다.
- 참고: #2·#3에서 `jq`를 쓰는데 장비 셸에는 `jq`가 없다. `grep -oE`로 대체한다.

### G2T-2431 SAS Token Refresh & Same-Offset Resume Loop_실패 시 중단 — 판정: 확인 필요
- 보완점 (기존 스텝 유지 전제):
  - [불일치·확인 필요] TC #3 기대(`phase=url_refresh_required`, `sas_refresh_count` ≤ 3, `failed`를 기다리지 않음)는 SRS SAS-02 절과 같다. 하지만 SRS 요구 절(최대 5회, 초과 시 `failed` + `.part` 보존, backoff 5초~5분)과는 다르다. 구현 설명을 담은 SAS-02 절이 더 최신으로 보인다. → SRS 요구 절 보강 필요 가능
  - [구체화] #3 Expected 끝에 "Pass Criteria" 제목만 있고 본문이 Data 칸에 들어가 있다. Expected의 Pass Criteria 아래에 Data 칸 내용(최종 `phase=url_refresh_required`, `.part` 잔존, 시나리오 B `sas_refresh_count` ≤ 3, IPC와 disk 일치)을 채운다.
  - [누락] SRS SAS-02 Fail Criteria(`.part` 삭제, 403 body로 `.part` 크기·해시 변화, lookup 실패인데 전송 스레드가 쉼 없이 재시작, 시나리오 B에서 `sas_refresh_count` > 3)를 Fail Criteria 스텝으로 추가한다.
  - [구체화] #3 Action "lookup/manifest API가 실패하게 둠"에 SRS 예시(잘못된 lookup URL, APIM 5xx)와 "download window open 유지(닫히면 `paused_out_of_window`로 범위 밖)"를 추가한다.
- 참고: #2·#3에서 `jq`를 쓰는데 장비 셸에는 `jq`가 없다. `grep -oE`로 대체한다.
