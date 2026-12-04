# 08-log 점검 결과
- TC 42건 / SRS 26개 / 양호 7 · 보완 권장 29 · 확인 필요 6
- 그룹 요약:
  - **SRS 형식**: 26개 모두 REQ ID가 없는 구형이다. 25개는 `설명/조건/테스트 절차/기대 결과` 형식이고, AGSRS-517만 `내용 + 관련 PRD` 형식이다. 그래서 REQ 커버리지는 SRS의 테스트 절차·기대 결과 문장 단위로 판단했다. 상태는 모두 "완료"이고 Test Case 필드는 Ready이다. 대부분 2026-10 "SRS 최신화" 코멘트가 달려 있어, 정책·경로 관련 내용은 TC와 잘 맞는다.
  - **업로드 확인 수단 부족**: 업로드 관련 TC(1464, 1448, 2383, 2399, 1451, 2366, Log Policy #4)는 대부분 Expected가 "Azure Blob Storage 업로드"에서 끝난다. SRS가 명시한 Blob 경로 `/{log_type}/{YYYY}/{MM}/`와 로컬 폴더 변화(toupload → 비워짐 등)는 적혀 있지 않다. Data가 "실제 테스트 후/추후 보완 예정"으로 남은 TC도 3건(1464, 1451, 1457) 있다.
  - **SRS끼리 다른 내용(업로드 후 처리)**: AGSRS-509는 "업로드 후 파일 삭제"라고 쓰고 있다. 하지만 더 최근 SRS인 AGSRS-661(2026-10-26)은 `/edge/log/uploaded/device_log`를 사용량 대상과 최우선 삭제 대상으로 둔다. 따라서 업로드된 파일은 `uploaded` 폴더에 남는 것으로 보이며, 509는 SRS 보강이 필요할 수 있다.
  - **SRS가 TC보다 낡은 경우**: AGSRS-516(EOL)은 `eol_10min.csv`와 IPC 방식을 기술한다. 반면 코멘트(2026-07-29)에서는 1초·1분 파일만 생성하도록 바뀌었고, TC는 웹 API 방식을 쓴다. AGSRS-517은 본문이 한 줄뿐이고, 실제 PASS 기준은 코멘트(2026-06-11)에 있다. 이 코멘트의 telemetry 토픽은 TC와 다르다.
  - **Log Policy 15건(G2T-2638~2652)**: 공통으로 Expected에 경로·확장자(.csv / .csv.xz / .meta)가 없다. TC에 적힌 PRD 값을 `logpolicy.json`과 대조하는 스텝과 업로드 확인 수단도 없다. TC끼리도 값이 다르다(BMS Fault 50년, PCS CAN 120개, BMS Monitoring/Lifecycle의 "700개 초과일 때만" 조건). 또 20개 log type 중 5개(Advanced_HUB_Fault/Monitoring, BPU_CAN_Monitoring, PCS_Fault_Monitoring_Converter/Inverter)는 Log Policy TC가 없다.

---

## AGSRS-511 [SRS][SID0203] 파일 개수 초과 시 삭제 (구형, 완료)
- 연결 TC: G2T-2387
- REQ 커버리지: `archive/{log_type}` 폴더 내 파일 누적 ⚠️ G2T-2387 #1 ("임의의 로그 폴더", 생성 개수 미기재) / fileCount 초과 시 가장 오래된 파일 삭제 ✅ G2T-2387 #1

### G2T-2387 [AC GEN2][Log][Automatic File Deletion] 파일 개수 초과 시 삭제 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] 스텝 #1 Action의 "Dummy Log 생성"에 경로와 개수를 넣는다: "`/edge/log/device_log/archive/<log_type>/` 에 해당 log type의 `fileCount` + 1개 이상 Dummy 생성 (파일명 start time을 서로 다르게)". 이렇게 해야 SRS 절차와 맞고 "가장 오래된 파일"을 판별할 수 있다. Dummy 생성 명령은 [확인 필요]이다.
  - [구체화] 스텝 #1 Expected에 수용 기준을 추가한다: "삭제 후 archive/<log_type> 파일 개수 = fileCount, 파일명 start time이 가장 오래된 파일이 사라짐".
  - [확인 수단] 생성 전후 개수 확인을 추가한다: `ls /edge/log/device_log/archive/<log_type>/ | wc -l`. 삭제가 언제 일어나는지(즉시/주기)는 SRS에 없으므로 대기 시간은 [확인 필요]이다.
- TC에만 있는 내용 (유지 권장): 정책 파일의 실제 경로 `/edge/etc/app-config/device_log/rules/logpolicy.json`와 예시값 `fileCount: 700`. SRS는 `log_policy.json`으로만 쓰고 있으므로, TC의 실제 경로·파일명을 SRS에 반영할 것을 제안한다.

## AGSRS-545 [SRS][SID0203] 보관 정책 초과 시 삭제 (구형, 완료)
- 연결 TC: G2T-2389
- REQ 커버리지: archive 폴더 내 start time이 오래된 파일 생성 ✅ G2T-2389 #1 / retentionTime 초과 파일 모두 삭제 ✅ G2T-2389 #1

### G2T-2389 [AC GEN2][Log][Automatic File Deletion] 보관 정책 초과 시 삭제 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] 스텝 #1 Action의 경로를 SRS 기준으로 바꿔 적는다: "`/edge/log/device_log/archive/<log_type>/` 에 start time이 (현재 − 해당 log type의 retentionTime)보다 오래된 Dummy 생성 (예: retentionTime 15768000초 ≈ 6개월 → 7개월 전 start time)".
  - [구체화] 스텝 #1 Expected의 "로그 파일 보관 개수는 … retentionTime 에 정의"를 "보관 기간"으로 고친다. 개수는 fileCount 소관이다(G2T-2387).
  - [구체화] Expected에 "보관 기간 이내 start time의 파일은 남아 있음"을 추가한다. SRS의 "초과된 파일 **모두** 삭제"를 기간 이내 파일과 대비해 확인하려는 것이다.
  - [확인 수단] 생성 전후로 `ls /edge/log/device_log/archive/<log_type>/`를 실행해 파일명 start time을 비교한다.
- TC에만 있는 내용 (유지 권장): 정책 파일 실제 경로와 예시값 `retentionTime: 15768000`.

## AGSRS-664 [SRS][SID0203] system log 2.5GB 상한 시 파일 생성 가드 (구형, 완료)
- 연결 TC: G2T-2406
- REQ 커버리지: 2.5 GiB 초과 시 새 system log 파일 생성 차단 ❌ / 5분마다 사용량 확인 ⚠️ (TC는 재부팅 + 3분 대기) / 오래된 파일 능동 삭제로 2.25 GiB 이하 ✅ G2T-2406 #5 / 2.25 GiB 이하 후 생성 재개 ❌ / 측정 대상(system_log staging·로그 경로) ✅ G2T-2406 #1·#3 (`/edge/log/system`, `/edge/log/toupload/system`)

### G2T-2406 [AC GEN2][Log][Automatic File Deletion] 2.5GB 상한 시의 system log file 생성 가드 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [누락] 생성 차단(가드 트립): 스텝 #3 뒤에 "5분 이상 대기 > `/edge/log/system/` 신규 system log 파일 생성 여부 확인 (`ls -lt /edge/log/system/ | head`)"를 넣고, Expected는 "2.5 GiB 초과 상태에서는 새 system log 파일이 생성되지 않음"으로 둔다. 가드 트립과 삭제가 동시에 진행될 수 있어 관찰 시점은 [확인 필요]이다.
  - [누락] 생성 재개: 스텝 #5 뒤에 "사용량 2304MB 이하 확인 후 `/edge/log/system/` 신규 파일 생성 확인"을 넣고, Expected는 "2.25 GiB 이하로 내려간 뒤 새 system log 파일 생성 재개"로 둔다.
  - [불일치·확인 필요] TC는 "재부팅 > 3분 대기", SRS는 "5분마다 사용량 확인"이다. 근거: SRS에는 부팅 시점 검사 언급이 없다. TC의 재부팅 방식이 실측에 기반한 것이라면 유지하고 SRS에 "부팅 시 1회 검사"를 보강하는 것이 좋다. 재부팅 없이 5분 이상 대기하는 경로도 동작하는지는 개발 확인이 필요하다.
  - [확인 수단] 가드 트립·재개 시 출력되는 로그 문구가 SRS에 없다. AGSRS-661처럼 로그 문구가 있으면 보조 확인으로 추가할 것을 권장하며, 문구는 [확인 필요]이다.
  - [구체화] 마지막에 정리 스텝 "남은 `tc_dummy_*.log` 삭제 (`rm -f /edge/log/system/tc_dummy_*.log`)"를 추가하기를 권장한다(실험실 정리).
- TC에만 있는 내용 (유지 권장): 사용량 측정 명령 `du -cm … | tail -1`, 100MB×26개 생성 명령, "전부 지워지지는 않음" 확인, 2304MB 수치 기준.

## AGSRS-661 [SRS][SID0203] device log 할당 용량 초과 시 삭제 (구형, 완료)
- 연결 TC: G2T-2513
- REQ 커버리지:
  - 5분마다 확인, 3.4 GiB 초과 시 3.2 GiB까지 삭제 ⚠️ G2T-2513 #2 (3.2 GiB 목표치와 5분 주기가 없고, TC는 "실시간 삭제"로 적음)
  - 삭제 순서 uploaded → archive 상시 → archive fault, 같은 순서 안에서는 오래된 start time부터, .xz/.meta 함께 삭제 ⚠️ G2T-2513 #2 ("가장 오래된 로그부터"만 있음, 폴더 간 순서·.meta 동반 삭제 미확인)
  - 삭제 결과 로그 `Over the 3482 MiB watermark …` ❌
  - 삭제 후에도 3.5 GiB 초과 시 상시 로그 중단(fault 로그는 계속), 3.5 GiB 이하에서 재개 ❌
  - 삭제 제외(toupload, 기록 중인 로그, EOL) ❌
  - 사용량 측정 불가 시 삭제하지 않음(SRS 명시 예외) ❌ (Happy case 밖이므로 참고만)

### G2T-2513 [AC GEN2][Log][Automatic File Deletion] device_log 로그 용량 3.5 GiB 상한 확인 — 판정: 확인 필요
- 보완점 (기존 스텝 유지 전제):
  - [불일치·확인 필요] 삭제 대상: TC #2는 "오래된 **Fault Log** 실시간 삭제 확인"이고, #1은 "모니터링 로그"를 배치한다. SRS에서는 fault / fault-monitoring 로그가 **가장 마지막** 삭제 순위다(uploaded → archive 상시 → archive fault). 근거: SRS는 2026-10-26에 구현 티켓 EWP-2685를 기준으로 새로 작성됐으므로(Cheol Sim 코멘트) SRS가 최신일 가능성이 높다. TC 문구 정정 여부는 작성자 확인이 필요하다.
  - [불일치·확인 필요] 시점: TC는 "3.4 GiB 감지 시점에 … 실시간 삭제", SRS는 "5분마다 사용량 확인"이다. Expected에 "최대 5분 이내 삭제"를 반영할 것을 권장한다.
  - [구체화] 스텝 #1 Action: "/edge/log 파티션"을 SRS 경로로 구체화한다. `/edge/log/uploaded/device_log/<log_type>/`, `/edge/log/device_log/archive/<상시 log_type>/`, `/edge/log/device_log/archive/<fault log_type>/` 에 Dummy(.xz + .meta 쌍, start time을 서로 다르게)를 나눠 배치한다. TC #1의 "3.4기가"와 "100MiB×36개(≈3.52 GiB)"는 수치가 서로 맞지 않으니, 목표를 "3482 MiB 초과"로 통일할 것을 권장한다.
  - [확인 수단] 스텝 #1·#2에 사용량 측정을 추가한다: `du -cm /edge/log/device_log /edge/log/toupload/device_log /edge/log/uploaded/device_log /edge/log/eol | tail -1`. 측정 대상은 SRS의 4개 경로이고, 명령 형식은 G2T-2406의 것을 따랐다.
  - [구체화] 스텝 #2 Expected "가장 오래된 로그부터 삭제된다" → "5분 이내에 uploaded → archive 상시 → archive fault 순으로, 같은 폴더 안에서는 start time이 오래된 파일부터 .xz/.meta를 함께 삭제하고, 사용량은 3.2 GiB(≈3276 MiB) 이하".
  - [확인 수단] 스텝 #2 뒤에 로그 확인 Action을 추가한다. Expected는 "`Over the 3482 MiB watermark at … MiB: evicted N uploaded, N archived and N archived fault file(s), … MiB freed, now … MiB` 출력"이다. device_log 앱 로그를 보는 경로(예: `journalctl -b | grep -oE "Over the 3482 MiB watermark.*"`)는 [확인 필요]이다.
  - [누락] 삭제 제외: Expected에 "`/edge/log/toupload/device_log`, 현재 기록 중인 csv, `/edge/log/eol` 파일은 삭제되지 않음"을 추가한다.
  - [누락] 상시 로그 중단·재개(SRS 테스트 절차 3·4):
    - "삭제 제외 경로의 Dummy로 삭제 후에도 3.5 GiB 초과 유지 > 상시 로그·fault 로그 기록 확인" 스텝을 추가한다. Expected: "`periodic log rows stop until it is back under` 출력, 상시 로그 행 추가 중단, fault 로그는 계속 기록".
    - "Dummy 삭제로 3.5 GiB 이하 > 상시 로그 기록 확인" 스텝을 추가한다. Expected: "`periodic log rows resume` 출력, 상시 로그 행 추가 재개".
    - 초과 상태를 유지하는 방법(toupload/eol 중 어디에 Dummy를 둘지, toupload에 둘 경우 네트워크 차단 필요 여부)은 [확인 필요]이다.
- TC에만 있는 내용 (유지 권장): 100MiB 단위 Dummy 생성 방식, Data "모니터링 자료 참고".
- 참고: SRS에 "사용량 측정 불가 시 삭제·중단 안 함" 예외가 명시돼 있으나 Happy case가 아니므로 제안하지 않음.

## AGSRS-512 [SRS][SID0204] 다수의 로그 업로드 (구형, 완료)
- 연결 TC: G2T-1464
- REQ 커버리지: `/edge/log/toupload/device_log/{log_type}` 내 다수 파일 ⚠️ G2T-1464 #1 (경로 미기재) / Azure `/{log_type}/{YYYY}/{MM}/` 경로에 모든 파일 업로드 ⚠️ G2T-1464 #1 (경로·확인 방법 미기재)

### G2T-1464 [AC GEN2][Log][Cloud upload and deletion] 다수의 로그 업로드 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] 스텝 #1 Action에 경로와 개수를 넣는다: "`/edge/log/toupload/device_log/<log_type>/` 에 .csv.xz/.meta N쌍 이동 후 파일 개수 확인 (`ls … | wc -l`)".
  - [구체화] 스텝 #1 Expected에 "Azure Blob Storage `/<log_type>/<YYYY>/<MM>/` 경로에 이동한 N개 파일이 모두 존재"를 추가한다. Blob 조회 방법(Portal/Storage Explorer 등)은 [확인 필요]이다.
  - [구체화] Expected에 "업로드 완료 후 toupload 폴더에서 해당 파일이 사라짐"을 보조로 추가한다(AGSRS-509 기대 결과). 삭제되는지 `/edge/log/uploaded/device_log/` 로 이동하는지는 AGSRS-509 항목과 같이 [확인 필요]이다.
  - [확인 필요] 업로드 개수 제한과의 관계: `logcount.json`의 perDayRoot(기본 10, AGSRS-542)가 toupload에 직접 옮긴 파일에도 적용되는지 SRS에 없다. "다수"가 한도를 넘으면 archive로 빠질 수 있으므로 N을 한도 이내로 할지 확인이 필요하다.
  - Data "실제 테스트 진행 후 보완 예정"이 아직 남아 있다.
- TC에만 있는 내용 (유지 권장): 없음.

## AGSRS-536 [SRS][SID0204] 네트워크 끊김 시 미업로드 (구형, 완료)
- 연결 TC: G2T-2373
- REQ 커버리지: 네트워크 차단 상태 로그 생성 ✅ G2T-2373 #1 / 업로드 미시도 + `archive/{log_type}` 누적 ✅ G2T-2373 #1

### G2T-2373 [AC GEN2][Log][Cloud Upload and Deletion] 네트워크 끊김 시 미업로드 — 판정: 양호
- 근거: SRS 절차(차단 → 로그 생성 → 업로드 미시도·archive 누적)와 기대 결과 경로 `/edge/log/device_log/archive/{log_type}`가 Expected에 그대로 들어 있다.

---

## AGSRS-532 [SRS][SID0201] 로그 데이터 필드 정확성 (구형, 완료)
- 연결 TC: G2T-2319
- REQ 커버리지: xz 파일 열어 Column 확인 ⚠️ G2T-2319 #1 (파일 여는 방법 미기재) / Device ID, Timestamp, logItem 데이터 모두 존재 ✅ G2T-2319 #1 / "Column에 해당하는 데이터가 **채워져야**" ⚠️ (필드 존재만 확인)

### G2T-2319 [AC GEN2][Log][External Device Log Data Collection] 로그 데이터 필드 정확성 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] 스텝 #1 Action에 대상과 방법을 넣는다: "`/edge/log/device_log/<log_type>/` 의 .csv.xz 압축 해제 후 헤더·행 확인". 장비 셸에서 쓸 해제 명령(`xz -dc` 지원 여부)은 [확인 필요]이다.
  - [구체화] Expected에 "각 Column 값이 비어 있지 않음(행 단위)"을 추가한다. SRS 설명이 필드 존재가 아니라 "데이터가 채워져야"이기 때문이다.
- TC에만 있는 내용 (유지 권장): 정책 파일 실제 경로 `/edge/etc/app-config/device_log/rules/logpolicy.json`.

## AGSRS-510 [SRS][SID0201] 모든 로그 타입 수집 (구형, 완료)
- 연결 TC: G2T-2386
- REQ 커버리지: 20개 log type 생성 ✅ G2T-2386 #1 (폴더 목록) / `{log_type}/` 내 `start time_end time_{log_type}_serial` xz·meta 파일명 확인 ❌ / toupload로 파일 이동 ❌

### G2T-2386 [AC GEN2][Log][External Device Log Data Collection] 모든 로그 타입 수집 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [누락] 스텝 #1 뒤에 "각 log type 폴더 내 파일 확인 (`ls /edge/log/device_log/<log_type>/`)"을 추가한다. Expected는 "기록 중인 .csv 또는 `YYYYMMDD_HHMMSS_YYYYMMDD_HHMMSS_<log_type>_<SN>` 형식의 .csv.xz/.meta 존재"로 둔다. 지금 Expected는 폴더 목록만 보므로, 폴더가 비어 있어도 PASS가 될 수 있다.
  - [누락] "생성 시간이 채워진 파일이 `/edge/log/toupload/device_log/<log_type>/` 로 이동" 확인을 추가한다(SRS 절차 3).
  - [확인 필요] Fault 계열(BMS/PCS/PMU/BPU/Advanced_HUB Fault)은 Log Policy TC 기준 "Fault 발생 직후" 생성되고, BMS_LifeCycle은 생성 단위가 30일이다(G2T-2641). 그래서 "20종 모두 파일 생성"을 한 번의 대기로 확인하기 어렵다. 타입별로 확인 기준(폴더·기록 중 csv 존재 vs xz 생성)을 나누는 것을 권장한다.
- TC에만 있는 내용 (유지 권장): 없음(폴더 목록은 SRS와 동일).

## AGSRS-509 [SRS][SID0201] 디바이스 데이터 자동 수집 및 로그 생성 (구형, 완료)
- 연결 TC: G2T-2401 (External device log data collection), G2T-2638, G2T-2639, G2T-2640, G2T-2641, G2T-2642, G2T-2643, G2T-2644, G2T-2645, G2T-2646, G2T-2647, G2T-2648, G2T-2649, G2T-2650, G2T-2651, G2T-2652 (Log Policy)
- REQ 커버리지 (연결 TC 합산):
  - 로그 1주기 대기 후 로컬 로그 생성 ✅ G2T-2401 #1, Log Policy 각 #1·#2
  - `/edge/log/device_log/{log_type}/` xz·meta 파일 확인 ⚠️ (경로·확장자가 명시된 TC 없음. G2T-2645 #1만 `.csv`)
  - `/edge/log/toupload/device_log/{log_type}/` 파일 이동 ✅ G2T-2401 #1
  - Azure 업로드 ⚠️ G2T-2401 #1, Log Policy 각 #4 (Blob 경로·확인 방법 없음)
  - 업로드 후 파일 삭제 ❌
- SRS 측 확인 필요: SRS 509의 "업로드 후 파일 삭제"는 AGSRS-661(2026-10-26)과 맞지 않는다. 661은 `/edge/log/uploaded/device_log`를 사용량 대상이자 1순위 삭제 대상으로 정의한다. 업로드된 파일은 `uploaded` 폴더로 옮겨지는 것으로 보이므로, **SRS 보강이 필요할 수 있다**.
- 커버리지 공백: device_log 20종(AGSRS-510) 중 Log Policy TC가 없는 5종은 Advanced_HUB_Fault, Advanced_HUB_Monitoring, BPU_CAN_Monitoring, PCS_Fault_Monitoring_Converter, PCS_Fault_Monitoring_Inverter이다. 같은 5스텝 구조로 TC를 추가할지 검토하기를 권장한다.
- **Log Policy 공통 보완점 (G2T-2638~2652, 아래 각 TC에 "공통 C1~C4"로 표기)**:
  - C1 [구체화] #1 Expected에 경로와 확장자를 넣는다: "기록 중에는 `/edge/log/device_log/<폴더명>/YYYYMMDD_HHMMSS_YYYYMMDD_HHMMSS_<폴더명>_<SN>.csv`, 생성 시간이 채워지면 `.csv.xz` + `.meta` 로 압축" (AGSRS-510/509/546). 앞의 "1."은 번호 표기로 보이며 실제 파일명에는 들어가지 않을 것으로 보인다.
  - C2 [확인 수단] #2·#3에 "`/edge/etc/app-config/device_log/rules/logpolicy.json` 의 해당 log type `logRowInterval`·`logCreationTime`·`retentionTime`·`fileCount` 값이 TC 기대값과 일치" 확인을 추가한다. TC 값은 PRD 기준이고 장비 정책 파일이 실제 동작 기준이므로(G2T-2368/2370/2387/2389), 서로 어긋나는지 잡아내기 위함이다. 값 추출 명령(`grep -oE`)은 JSON 구조를 봐야 하므로 [확인 필요]이다.
  - C3 [확인 수단] #4 Expected에 "생성 시간 경과 후 `/edge/log/toupload/device_log/<폴더명>/` 이동 → Azure Blob `/<폴더명>/<YYYY>/<MM>/` 에 파일 존재"를 추가한다(AGSRS-509/512).
  - C4 [누락] #4 Expected에 "업로드 완료 후 로컬 toupload에서 파일 제거(삭제 또는 `/edge/log/uploaded/device_log/` 이동 — 위 SRS 측 확인 필요 참조)"를 추가한다.
  - 공통 유지 권장(TC에만 있는 내용): 타입별 행 주기·생성 단위·보관 기간 수치, "첫 부팅 완료 후 / Fault 발생 직후" 생성 조건, "(Offline 지속 시 유실 Data)", 오프라인→온라인 복귀 시 미완성 파일을 이어서 기록하는 동작(#5). SRS 509에는 이 수치가 없으므로 **SRS 반영을 제안한다**(타입별 정책 표).

### G2T-2401 [AC GEN2][Log][External Device Log Data Collection] 디바이스 데이터 자동 수집 및 로그 생성 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [누락] 스텝 #1 Expected 앞에 "`/edge/log/device_log/<log_type>/` 에 .csv.xz + .meta 생성" 확인을 추가한다(SRS 절차 2).
  - [누락] 업로드 후 처리: Expected에 "업로드 완료 후 toupload 폴더에서 파일 제거"를 추가한다. 삭제인지 `uploaded` 이동인지는 위 SRS 측 확인 필요 항목에 따른다.
  - [구체화] "1주기(예: 1일)"는 log type마다 다르다(Fault 3분 ~ Lifecycle 30일). "logCreationTime이 짧은 log type(예: Meter 6시간) 선택 후 1주기 대기"로 쓰면 수행 시간을 줄일 수 있다.
  - [확인 수단] Azure Blob 경로 `/<log_type>/<YYYY>/<MM>/` 명시.
- TC에만 있는 내용 (유지 권장): 없음.

### G2T-2638 [AC GEN2][Log][External device log data collection] BMS Operation 로그 관리 정책 확인 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제): 공통 C1~C4 (폴더명 `BMS_Operation`).
- TC에만 있는 내용 (유지 권장): 행 주기 5분, 생성 단위 1일, 15년/700개.

### G2T-2639 [AC GEN2][Log][External device log data collection] BMS Fault 로그 관리 정책 확인 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - 공통 C1~C4 (폴더명 `BMS_Fault`).
  - [확인 필요] #3 "50년"은 다른 Fault 타입(PCS Fault/PMU Fault/BPU Fault 15년)과 다르다. C2의 `logpolicy.json` retentionTime 값으로 확인할 것을 권장한다. SRS에는 근거가 없다.
- TC에만 있는 내용 (유지 권장): 행 주기 1초, 생성 단위 3분, Fault 발생 직후 생성.

### G2T-2640 [AC GEN2][Log][External device log data collection] BMS Monitoring 로그 관리 정책 확인 — 판정: 확인 필요
- 보완점 (기존 스텝 유지 전제):
  - 공통 C1~C4 (폴더명 `BMS_Monitoring`).
  - [불일치·확인 필요] #3 "6개월 (단 … 700개 초과일 때만 … 삭제)"는 개수 초과일 때만 삭제한다는 뜻(AND)이다. AGSRS-545는 "retentionTime 초과 파일 **모두** 삭제"이고, AGSRS-511은 개수 초과 시 별도로 삭제한다(OR). 근거: 같은 6개월 정책인 G2T-2647/2649/2650/2652는 "6개월 보관하며, 700개 초과 시 삭제"(OR)로 쓰여 있다. 545/511은 2026-10 최신화를 거쳤다. TC 문구 정정 여부 확인이 필요하다.
- TC에만 있는 내용 (유지 권장): 행 주기 1분, 생성 단위 6시간.

### G2T-2641 [AC GEN2][Log][External device log data collection] BMS Lifecycle 로그 관리 정책 확인 — 판정: 확인 필요
- 보완점 (기존 스텝 유지 전제):
  - 공통 C1~C4 (폴더명 `BMS_LifeCycle`, 대소문자 주의).
  - [불일치·확인 필요] #3 "6개월 (단 … 700개 초과일 때만 … 삭제)"는 G2T-2640과 같은 이유로 AGSRS-545/511과 다르다.
  - [확인 필요] 생성 단위 30일인데 보관 기간이 6개월(retentionTime 15768000초)이다. 실제 `logpolicy.json` 값을 C2로 확인할 것을 권장한다.
- TC에만 있는 내용 (유지 권장): 행 주기 1일, 생성 단위 30일.

### G2T-2642 [AC GEN2][Log][External device log data collection] PCS CAN Monitoring 로그 관리 정책 확인 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - 공통 C1~C4 (폴더명 `PCS_CAN_Monitoring`).
  - [확인 필요] #3 "120개"는 다른 타입(700개)과 G2T-2387 예시(`fileCount: 700`)와 다르다. C2의 fileCount 값으로 확인할 것을 권장한다.
- TC에만 있는 내용 (유지 권장): 행 주기 1분, 생성 단위 1일, 6개월.

### G2T-2643 [AC GEN2][Log][External device log data collection] PCS Fault 로그 관리 정책 확인 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제): 공통 C1~C4 (폴더명 `PCS_Fault`).
- TC에만 있는 내용 (유지 권장): 행 주기 1초, 생성 단위 3분, 15년/700개, Fault 발생 직후 생성.

### G2T-2644 [AC GEN2][Log][External device log data collection] PMU Monitoring 로그 관리 정책 확인 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제): 공통 C1~C4 (폴더명 `PMU_Monitoring`).
- TC에만 있는 내용 (유지 권장): 행 주기 1분, 생성 단위 6시간, 15년/700개.

### G2T-2645 [AC GEN2][Log][External device log data collection] PMU Fault 로그 관리 정책 확인 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제): 공통 C1~C4 (폴더명 `PMU_Fault`). #1은 이미 `.csv`까지 적혀 있으니, 압축 후 `.csv.xz` + `.meta`와 경로만 추가하면 된다.
- TC에만 있는 내용 (유지 권장): 행 주기 1초, 생성 단위 3분, 15년/700개.

### G2T-2646 [AC GEN2][Log][External device log data collection] Meter 로그 관리 정책 확인 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제): 공통 C1~C4 (폴더명 `Meter`).
- TC에만 있는 내용 (유지 권장): 행 주기 15초, 생성 단위 6시간, "부팅 직후" 생성.

### G2T-2647 [AC GEN2][Log][External device log data collection] MI Monitoring 로그 관리 정책 확인 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제): 공통 C1~C4 (폴더명 `MI_Monitoring`).
- TC에만 있는 내용 (유지 권장): 행 주기 15분, 생성 단위 1일, 6개월/700개.

### G2T-2648 [AC GEN2][Log][External device log data collection] MI Device Info 로그 관리 정책 확인 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - 공통 C1~C4 (폴더명 `MI_Device_Info`).
  - [확인 필요] #2 Expected(행 주기 1분, 생성 단위 1일)만 빨간색으로 표시돼 있다. 값이 미확정이거나 변경된 것으로 보이므로, C2의 `logpolicy.json` 값으로 확정할 것을 권장한다.
- TC에만 있는 내용 (유지 권장): 6개월/700개.

### G2T-2649 [AC GEN2][Log][External device log data collection] EMSP Maintenance 로그 관리 정책 확인 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제): 공통 C1~C4 (폴더명 `EMSP_Maintenance`).
- TC에만 있는 내용 (유지 권장): 행 주기 1시간, 생성 단위 1일, 6개월/700개.

### G2T-2650 [AC GEN2][Log][External device log data collection] EMSP Installation 로그 관리 정책 확인 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제): 공통 C1~C4 (폴더명 `EMSP_Installation`).
- TC에만 있는 내용 (유지 권장): 행 주기 1분, 생성 단위 1일, 6개월/700개.

### G2T-2651 [AC GEN2][Log][External device log data collection] BPU Fault 로그 관리 정책 확인 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제): 공통 C1~C4 (폴더명 `BPU_Fault`).
- TC에만 있는 내용 (유지 권장): 행 주기 1초, 생성 단위 3분, 15년/700개, Fault 발생 직후 생성.

### G2T-2652 [AC GEN2][Log][External device log data collection] C Box Monitoring 로그 관리 정책 확인 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제): 공통 C1~C4 (폴더명 `C_Box_Monitoring`).
- TC에만 있는 내용 (유지 권장): 행 주기 15초, 생성 단위 6시간, 6개월/700개.

---

## AGSRS-534 [SRS][SID0202] 로그 생성 주기 정확성 (구형, 완료)
- 연결 TC: G2T-2368
- REQ 커버리지: 파일명 start time_end time 비교 ✅ G2T-2368 #1 / logCreationTime ±5% 이내 ✅ G2T-2368 #1

### G2T-2368 [AC GEN2][Log][File Creation & Naming] 로그 생성 주기 정확성 — 판정: 양호
- 근거: SRS 절차·수용 기준(±5%, logCreationTime)이 Expected에 그대로 있고, 정책 파일의 실제 경로도 적혀 있다.

## AGSRS-535 [SRS][SID0202] 파일명 중복 없음 (구형, 완료)
- 연결 TC: G2T-2369
- REQ 커버리지: 여러 로그 파일 생성 ⚠️ G2T-2369 #1 ("임의의 로그 파일", 복수 생성 조건 미기재) / csv.xz 파일명 중복 없음 ✅ G2T-2369 #1

### G2T-2369 [AC GEN2][Log][File Creation & Naming] 파일명 중복 확인 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] 스텝 #1 Action: "동일 log type의 .csv.xz가 여러 개 생성된 상태(device_log / archive / toupload)에서 파일명 비교"로 바꿔 SRS의 "여러 로그 파일 생성" 조건을 명시한다.
  - [확인 수단] 비교 명령 예: `ls /edge/log/device_log/<log_type>/ /edge/log/device_log/archive/<log_type>/ /edge/log/toupload/device_log/<log_type>/ | grep -oE '^[0-9_]+_.*\.csv\.xz$' | sort | uniq -d`. Expected는 "출력 없음(중복 0건)"이다.
- TC에만 있는 내용 (유지 권장): 없음.

## AGSRS-533 [SRS][SID0201] 로그 데이터 순서 무결성 (구형, 완료)
- 연결 TC: G2T-2370
- REQ 커버리지: csv Row 데이터 확인 ✅ G2T-2370 #1 / logRowInterval 간격에 맞게 저장 ✅ G2T-2370 #1

### G2T-2370 [AC GEN2][Log][External device log data collection] 로그 데이터 순서 무결성 — 판정: 양호
- 근거: SRS 기대 결과(logRowInterval 간격)를 정책 파일 경로와 함께 확인한다. TC에만 있는 허용 오차 "±5% 이내"는 유지할 것을 권장하며, SRS 반영도 제안한다.

## AGSRS-546 [SRS][SID0202] 재부팅 후 로깅 재개 (구형, 완료)
- 연결 TC: G2T-2391
- REQ 커버리지: End Time 미경과 시 동일 파일 로깅 재개 ✅ G2T-2391 #1 / End Time 경과 시 **기존 파일 압축** 및 새 파일 생성 ⚠️ G2T-2391 #1 (새 파일 생성만, 압축 미확인)

### G2T-2391 [AC GEN2][Log][File Creation & Naming] 재부팅 후 로깅 재개 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [누락] Expected의 "End Time이 지난 경우 새로운 파일 생성"에 "기존 파일은 .csv.xz + .meta 로 압축"을 덧붙인다(SRS 절차 3).
  - [구체화] Action에 경로를 넣는다: "`/edge/log/device_log/<log_type>/` 기록 중 .csv 파일명의 End Time 확인". Expected에는 "재부팅 후 같은 파일 마지막 행 Timestamp가 재부팅 이후 시각으로 계속 추가됨 (`tail -3 <파일>`)"을 넣는다.
  - [구체화] End Time 경과 케이스는 한 스텝 안에 섞여 있다. 남은 시간이 짧은 log type(예: Fault 3분 단위 또는 End Time 직전 시점)에서 재부팅해 확인한다는 내용을 별도 문구로 적을 것을 권장한다.
- TC에만 있는 내용 (유지 권장): 없음.

---

## AGSRS-517 [SRS][SID1301] Generate the Error Code (구형, 완료)
- 연결 TC: G2T-1456, G2T-1457
- 비교 근거: SRS 본문은 "MQTT로 받은 fault 값을 Error Code 문서 규칙에 맞게 변환해 MQTT로 전달" 한 문장뿐이다. 실제 테스트 방법과 PASS 기준(로그 / DB / 클라우드 3곳)은 SRS 코멘트(Nahyun Kim, 2026-06-11)에 있으므로 이를 함께 비교 기준으로 썼다.
- REQ 커버리지: fault → Error Code 변환(발생) ✅ G2T-1456 #1 / 해제 ✅ G2T-1456 #2 (해제 주입 명령 없음) / DB 저장 ✅ G2T-1456 #3 / MQTT 전달: ReportFaultNoti 즉시 ✅ G2T-1457 #1, 해제 시 flag:0 ❌, ReportCommonAlarm 60초 주기 ✅ G2T-1457 #2

### G2T-1456 [AC GEN2][Diagnosis][Diagnostic Monitor] Generate the Error Code — 판정: 확인 필요
- 보완점 (기존 스텝 유지 전제):
  - [불일치·확인 필요] 주입 토픽: TC는 `emsp/diag_monitor/device_manager/noti/telemetry`, SRS 코멘트는 `emsp/diag_monitor/energy_link/noti/telemetry`이다. 근거: TC #3 예시 출력의 타임스탬프(2026-06-12)가 코멘트(2026-06-11)보다 뒤라서, TC 토픽이 실측으로 확인된 것일 수 있다. 반대로 SRS에는 반영되지 않았으므로 어느 쪽이 현행인지 개발 확인이 필요하다. TC 쪽이 맞다면 **SRS 보강이 필요할 수 있다**.
  - [누락] 스텝 #2 Action에 해제 주입 명령을 넣는다: `mosquitto_pub -h 127.0.0.1 -t '<스텝 #1과 같은 토픽>' -m '[{"metricPath":"qcells_ess_g4/read/P01_PCS_Error_Status_01/Grid_Fault_Flag0","value":0}]'`. 이 명령은 SRS 코멘트의 "fault 해제 주입"에서 가져왔다.
  - [구체화] 스텝 #1·#2 Expected에 판정 기준을 추가한다: "code 문자열이 Error Code 문서와 접미사(F/W/A)까지 일치하고, serial = pcs1_sn". 스텝 #2 예시의 고정 SN(`34262111542BC30044`)은 #1처럼 `<해당 장비 SN>`으로 맞출 것을 권장한다.
  - [구체화] 스텝 #3 Expected를 예시 출력 대신 SRS 코멘트의 PASS 기준으로 구체화한다. 기준은 "최신 스냅샷 fault_list에 `{"serialNumber":"<SN>","code":"[G01001F]"}` 존재(신규 발생 시 대괄호 포함, 이후 스냅샷은 대괄호 없음) / 해제 후 스냅샷에는 해당 코드 없음 / 히스토리 최대 10개"이다.
  - [구체화] 사전 조건을 추가한다: "device_info에 product_serial_number, pcs_sn 등록". 로그에 `[W][DI] Serial number not available` 가 보이면 사전 조건을 충족하지 못한 것이다(SRS 코멘트). G2T-1457 Data에는 이미 이 조건이 있다.
  - [구체화] 실제 PCS가 같은 metricPath를 주기적으로 보내고 있으면 주입 값이 덮어써질 수 있다(SRS 코멘트 주의 사항). Data에 "PCS telemetry 주기 고려"를 적을 것을 권장한다.
- TC에만 있는 내용 (유지 권장): `-h 127.0.0.1` 지정, sqlite3 미포함 빌드용 db_manager API 조회 명령, 실측 예시 출력.
- 참고: 스텝 #3의 `sqlite3 /edge/db/edge_storage.db …`는 실험실 규칙 형식 `docker exec -it ac_system_gen2 sqlite3 /edge/db/edge_storage.db "SELECT value FROM device_info WHERE key='fault_history';"`과 다르다. fault flag 주입은 SoC·측정값 주입이 아니고 SRS 코멘트의 방법 B와 같으므로 규칙 위반이 아니다.

### G2T-1457 [AC GEN2][Diagnosis][Diagnostic Monitor] Error Code Cloud 전송 — 판정: 확인 필요
- 보완점 (기존 스텝 유지 전제):
  - [불일치·확인 필요] 세션 2의 주입 토픽(`…/device_manager/noti/telemetry`)이 SRS 코멘트(`…/energy_link/noti/telemetry`)와 다르다. G2T-1456 항목과 같은 이유이다.
  - [누락] 스텝 #1 앞에 IoT Hub 연결 사전 확인을 추가한다. Action은 `journalctl -b | grep "Cloud uplink"`, Expected는 "`[W][DI] Cloud uplink not ready (target='', ready=false); dropping D2C` 가 없음"이다. 근거는 SRS 코멘트로, 미연결 중 발생한 fault 알림은 재전송되지 않는다.
  - [누락] 스텝 #2 뒤에 해제 스텝을 추가한다. Action은 "세션 2에서 value 0 주입", Expected는 "세션 1에 `message_type=ReportFaultNoti`, flag:0 출력, 이후 ReportCommonAlarm data[]에서 해당 code 제외"이다. 마지막 조건은 [확인 필요]이다.
  - [확인 수단] 스텝 #2는 `journalctl -f`로 본다. SRS 코멘트는 세션 1의 `mosquitto_sub -t 'emsp/+/diag_monitor/req/send_d2c_message' -v`에서 60초마다 ReportCommonAlarm을 확인하므로, 이를 보조 확인으로 추가할 것을 권장한다.
  - Data "실제 테스트 후 보완 예정"이 아직 남아 있다.
- TC에만 있는 내용 (유지 권장): Error Code 문서 버전 매칭 안내 링크, pcs1_sn 사전 조건.

---

## AGSRS-513 [SRS][SID0205] 네트워크 복구 시 업로드 재개 (구형, 완료)
- 연결 TC: G2T-1448
- REQ 커버리지: 로컬 누적·차단 상태 ✅ G2T-1448 #1 / 복구 시 archive 파일 업로드 재시도 ✅ G2T-1448 #2 / Azure `/{log_type}/{YYYY}/{MM}/` 결과 확인 ❌

### G2T-1448 [AC GEN2][Log][Handling Network Disruption] 네트워크 복구 시 업로드 재개 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] 스텝 #2 Expected "로그 파일을 전송해야 함"을 "`/edge/log/device_log/archive/<log_type>/` 파일이 toupload를 거쳐 Azure Blob `/<log_type>/<YYYY>/<MM>/` 에 업로드되고 archive에서 제거됨"으로 바꾼다.
  - [확인 필요] 재개 시점: SRS 513은 "복구 시 자동 업로드 재개"이고, AGSRS-540·544는 archive 파일을 "다음 업로드 시기 / 자정에 perDayArchive 한도 내"에서 다시 시도한다고 쓴다. 복구 직후인지 다음 자정인지 SRS끼리 표현이 달라 Expected에 시점·개수 한도를 적기 어렵다. 개발 확인 후 "복구 후 <시점>에 perDayArchive 개수만큼 업로드"로 구체화할 것을 권장한다.
- TC에만 있는 내용 (유지 권장): 스텝 #1 Data의 "1일 로그 전송 제한 및 오프라인 로그 등" 누적 원인 예시.

## AGSRS-537 [SRS][SID0205] 네트워크 중단 시 업로드 동작 (구형, 완료)
- 연결 TC: G2T-2382
- REQ 커버리지: toupload 이동 → 네트워크 차단 ✅ G2T-2382 #1 / 10회 재시도 ✅ G2T-2382 #1 / archive 이동 ✅ G2T-2382 #1

### G2T-2382 [AC GEN2][Log][Handling Network Disruption] 네트워크 중단 시 업로드 동작 — 판정: 양호
- 근거: SRS 절차 순서(이동 → 차단 → 10회 재시도 → `archive/{log_type}` 이동)와 수치가 Expected에 그대로 있다. 재시도 횟수를 어디서 확인하는지는 SRS에도 없다.

## AGSRS-539 [SRS][SID0205] 재부팅 후 업로드 재개 (구형, 완료)
- 연결 TC: G2T-2383
- REQ 커버리지: toupload 파일 존재 ✅ G2T-2383 #1 / 재부팅 → 네트워크 연결 ⚠️ G2T-2383 #1 (네트워크 조건 미기재) / 업로드 재시도·Azure `/{log_type}/{YYYY}/{MM}/` 확인 ⚠️ G2T-2383 #1 (경로 미기재)

### G2T-2383 [AC GEN2][Log][Handling Network Disruption] 재부팅 후 업로드 재개 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [확인 필요] 순서: SRS는 "재부팅 → 네트워크 연결 → 업로드 재시도" 순서이다. TC처럼 네트워크가 연결된 상태에서 toupload로 옮기면 재부팅 전에 이미 업로드될 수 있다. 그렇다고 차단 상태로 두면 AGSRS-537처럼 10회 재시도 후 archive로 빠질 수 있다. toupload에 파일을 유지한 채 재부팅하는 방법(예: 이동 직후 바로 재부팅, 또는 차단 → 재부팅 → 연결)을 정해 Action에 적을 것을 권장한다.
  - [구체화] Expected의 "EMS 로그 및 Azure Blob Storage 확인"을 "Azure Blob `/<log_type>/<YYYY>/<MM>/` 에 해당 파일 존재, `/edge/log/toupload/device_log/<log_type>/` 에서 제거"로 구체화한다. EMS 로그 문구는 [확인 필요]이다.
- TC에만 있는 내용 (유지 권장): EMS 로그 확인.

## AGSRS-540 [SRS][SID0205] 로컬 파일 업로드 재시도 (구형, 완료)
- 연결 TC: G2T-2399
- REQ 커버리지: perDayRoot 0 / perDayArchive ≥ 0 설정으로 archive 이동 ❌ / archive → toupload 이동 ❌ / Azure 업로드 확인 ✅ G2T-2399 #1

### G2T-2399 [AC GEN2][Log][Handling Network Disruption] 로컬 파일 업로드 재시도 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [누락] 스텝 #1 앞에 사전 설정을 추가한다: "`/edge/etc/app-config/device_log/rules/logcount.json` 에서 대상 log type `perDayRoot` 0, `perDayArchive` 1 이상으로 설정 > 로그 생성 > `/edge/log/device_log/archive/<log_type>/` 이동 확인". SRS 절차 3·4가 근거이며, 설정 방식은 G2T-1447과 같다.
  - [누락] 스텝 #1 Expected에 SRS 기대 결과 "archive 폴더에서 `/edge/log/toupload/device_log/<log_type>/` 로 파일 이동"을 추가한다.
  - [구체화] "다음 전송 주기"는 AGSRS-544에 따르면 자정이다. "장비 시간 23:50 변경(Web HMI > Service > Time > NTP Disable) 후 자정 경과까지 대기"로 적으면 수행 시간이 짧아진다.
  - [구체화] Azure Blob 경로 `/<log_type>/<YYYY>/<MM>/` 명시.
- TC에만 있는 내용 (유지 권장): 없음.

---

## AGSRS-516 [SRS][SID0208] EOL 로그 생성 (구형, 완료)
- 연결 TC: G2T-1450
- REQ 커버리지: EOL Mode ON → 대기 → OFF ✅ G2T-1450 #1·#2 (방식 다름) / `eol_1min.csv` 1분 행 ✅ G2T-1450 #3 / `eol_1sec.csv` 1초 행 ✅ G2T-1450 #3 / `eol_10min.csv` 10분 행 ❌ (TC에서 제외)

### G2T-1450 [AC GEN2][Log][Mass Production Feature] EOL 로그 생성 — 판정: 확인 필요
- 보완점 (기존 스텝 유지 전제):
  - [불일치·확인 필요] 생성 파일: SRS는 10min/1min/1sec 3종, TC는 1min/1sec 2종이다. 근거: SRS 코멘트(정한슬, 2026-07-29)에 "EOL 로그 1초, 1분 파일만 생성하게 변경 확인, EOL 전체 과정 10분 미만"이 있으므로 **TC가 최신**이다. SRS 본문은 갱신되지 않았으므로 **SRS 보강이 필요할 수 있다**.
  - [불일치·확인 필요] ON/OFF 방식: SRS는 IPC(`emsp/log_collector/test_client/req/set_factory_eol_mode`, `{"factory_eol_mode": true}`), TC는 웹 API(`/api/factory/mode/eol`, `{"onoff": true}`)이다. 근거: 웹 API 명령은 SRS 코멘트(Yeonsoo Chung, 2026-06-11)에서 공유된 것이므로 TC 방식은 유지한다. SRS에는 웹 API를 병기하도록 보강할 것을 제안한다.
  - [확인 수단] 스텝 #3 Expected에 행 주기 확인 방법을 보조로 추가한다: "`tail -3 /edge/log/eol/eol_1sec.csv`, `tail -3 /edge/log/eol/eol_1min.csv` 의 Timestamp 간격이 각각 1초/1분".
- TC에만 있는 내용 (유지 권장): Authorization Bearer 헤더, 20분 이상 대기.

## AGSRS-549 [SRS][SID0208] EOL 로그 추출 (구형, 완료 — 2026-11-30 보강)
- 연결 TC: G2T-2372
- REQ 커버리지: 웹 API 호출 ✅ G2T-2372 #2 / `/edge/log/eol/` 전체 tar 다운로드 ✅ G2T-2372 #2 / 보드 임시 tar 전송 후 삭제·원본 유지 ⚠️ G2T-2372 #2 (확인 방법 없음) / PASS: tar 안에 CSV 전부 포함 ⚠️ G2T-2372 #3 (Action 칸에 기재) / 호출 로그 ⚠️ G2T-2372 #3 (Action 칸에 기재, Expected는 모호)

### G2T-2372 [AC GEN2][Log][Mass Production Feature] EOL 로그 추출 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] 스텝 #3은 PASS 기준과 로그 문구가 Action 칸에 있고, Expected는 "호출 시 로그가 확인 된다"뿐이다. 다음을 추가한다.
    - Action: "PC에서 `tar -tf eol.tar` 로 목록 확인 + 보드에서 `ls /edge/log/eol/` 확인 + 호출 로그 확인"
    - Expected: "tar 목록에 `/edge/log/eol/` CSV 전부 포함 / 보드 원본 그대로 / 로그 `[FactoryLogService.createTarArchive] Tar archive created: /tmp/eol_<시각>.tar` 출력"
    - 로그를 보는 경로(journalctl 등)는 [확인 필요]이다.
  - [확인 수단] 스텝 #2 Expected의 "임시 파일 전송 후 삭제"를 확인하는 방법을 추가한다: 보드에서 `ls /tmp/eol_*.tar` 결과 없음.
- TC에만 있는 내용 (유지 권장): 없음(SRS 보강 내용과 동일하게 반영돼 있음).

---

## AGSRS-515 [SRS][SID0207] 웹 강제 업로드 (구형, 완료)
- 연결 TC: G2T-1451
- REQ 커버리지: root 폴더 기록 중 csv 확인 ❌ / 강제 업로드 IPC 전송 ⚠️ G2T-1451 #1 ("Hub Stub 이용", 명령 미기재) / xz·meta 생성 ❌ / toupload 이동 ❌ / Azure `/{log_type}/{YYYY}/{MM}/` 확인 ⚠️ G2T-1451 #1 (경로 미기재) / 기록 중 파일 즉시 업로드 ⚠️

### G2T-1451 [AC GEN2][Log][System Monitoring & Reporting] 웹 강제 업로드 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [누락] 스텝 #1 앞에 사전 확인을 추가한다: "`/edge/log/device_log/<log_type>/` 에 현재 기록 중인 .csv 존재 확인(파일명 End Time이 미래)".
  - [누락] 스텝 #1 Expected 앞에 "기록 중 csv가 End Time 전에 .csv.xz + .meta 로 압축되어 `/edge/log/toupload/device_log/<log_type>/` 로 이동"을 추가한다(SRS 절차 3·4).
  - [구체화] Expected "Azure Blob Storage로 … 업로드"에 Device Log 경로 `/<log_type>/<YYYY>/<MM>/` 를 명시하고 "요청 즉시(다음 생성 주기를 기다리지 않음)"를 추가한다.
  - [확인 필요] 강제 업로드 IPC 토픽·페이로드가 SRS에 없다. Data "추후 보완 예정"이 남아 있으므로 개발 확인 후 Action에 명령을 넣을 것을 권장한다.
- TC에만 있는 내용 (유지 권장): EMS System Log 동시 업로드. SRS 코멘트(Hyunje Sung, 2026-06-11)에 "하나의 IPC → Device Log, System Log 2개 app으로 전달"이라는 근거가 있다. SRS 본문은 device_log만 기술하므로 System Log를 **SRS에 반영할 것을 제안한다**.

---

## AGSRS-514 [SRS][SID0206] 1일 root 폴더 업로드 제한 (구형, 완료)
- 연결 TC: G2T-1447
- REQ 커버리지: perDayRoot 0 변경 ✅ G2T-1447 #1 / 로그 생성 → archive 이동 ✅ G2T-1447 #2 / 23:50 perDayRoot 초기화 ✅ G2T-1447 #3

### G2T-1447 [AC GEN2][Log][Upload With Data Traffic Calculation] 1일 root 폴더 업로드 제한 — 판정: 양호
- 근거: SRS 절차 4개가 스텝 #1~#3에 모두 있고, Expected에 경로(`archive/로그 명`)와 초기화 값(0 → 10)이 구체적으로 적혀 있다. TC에만 있는 NTP Disable 후 시간 변경 방법은 유지할 것을 권장한다.

## AGSRS-541 [SRS][SID0206] 재부팅 후 업로드 설정 파일 유지 (구형, 완료)
- 연결 TC: G2T-2362
- REQ 커버리지: 재부팅 ✅ G2T-2362 #2 / perDayRoot·perDayArchive 유지 ✅ G2T-2362 #2

### G2T-2362 [AC GEN2][Log][Upload With Data Traffic Calculation] 재부팅 후 업로드 설정 파일 유지 — 판정: 양호
- 근거: SRS 절차와 기대 결과(두 값 유지)가 그대로 있다. 스텝 #1에서 값을 먼저 바꿔 두므로 기본값으로 복원되는 경우도 구분할 수 있다.

## AGSRS-543 [SRS][SID0206] 1일별 archieve 폴더 업로드 제한 (구형, 완료)
- 연결 TC: G2T-2364
- REQ 커버리지: perDayRoot·perDayArchive 0 변경 ✅ G2T-2364 #1 / 로그 생성 → archive 이동 ✅ G2T-2364 #2 / archive 미업로드 ✅ G2T-2364 #2

### G2T-2364 [AC GEN2][Log][Upload With Data Traffic Calculation] 1일별 archieve 폴더 업로드 제한 — 판정: 양호
- 근거: SRS 절차 4개와 기대 결과(업로드 미시도)가 경로와 함께 Expected에 있다.

## AGSRS-544 [SRS][SID0206] 자정에 로컬 파일 업로드 재시도 (구형, 완료)
- 연결 TC: G2T-2366
- REQ 커버리지: 23:50 시간 변경 ✅ G2T-2366 #1 / perDayArchive 한도 내 archive 파일 재시도 ⚠️ G2T-2366 #1 (Data에만 기재, 한도 검증 없음) / archive → toupload 이동 후 재시도 ✅ G2T-2366 #1

### G2T-2366 [AC GEN2][Log][Upload With Data Traffic Calculation] 자정에 로컬 파일 업로드 재시도 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] 한도 검증을 넣는다. Action은 "archive/<log_type> 파일 수를 `logcount.json` perDayArchive 값보다 많게 준비"이다. Expected에는 "자정에 perDayArchive 개수만큼만 toupload로 이동, 나머지는 archive에 남음"을 추가한다. SRS 절차의 "perDayArchive 갯수 한도에서"가 근거이다.
  - [구체화] 시간 변경 방법을 G2T-1447과 맞춘다: "Web HMI > Service > Time > NTP : Disable 후 23:50 변경".
  - [확인 수단] 이동 전후로 `ls /edge/log/device_log/archive/<log_type>/ | wc -l`, `ls /edge/log/toupload/device_log/<log_type>/ | wc -l` 를 실행하고, Azure Blob `/<log_type>/<YYYY>/<MM>/` 도 확인한다.
- TC에만 있는 내용 (유지 권장): 없음.

## AGSRS-542 [SRS][SID0206] 한 달 후 로그 카운트 초기화 (구형, 완료)
- 연결 TC: G2T-2379
- REQ 커버리지: 월말 23:49 설정 ✅ G2T-2379 #2 (날짜 예시만 다름: SRS 2027-03-31, TC 2026-10-31) / 다음 달 초 logcount.json 초기화(defaultPerDay 10, perDayArchive 0, perDayRoot 10) ✅ G2T-2379 #2

### G2T-2379 [AC GEN2][Log][Upload With Data Traffic Calculation] 한 달 후 로그 카운트 초기화 — 판정: 보완 권장
- 보완점 (기존 스텝 유지 전제):
  - [구체화] 판정 기준을 분명히 한다. AGSRS-514에 따르면 perDayRoot는 **매일 23:50**에도 10으로 초기화되므로(G2T-1447 #3), Expected의 `perDayRoot: 10`만으로는 월 초기화와 일 초기화를 구분할 수 없다. Expected에 "월 초기화의 판정은 `defaultPerDay` 0 → 10, `perDayArchive` 1 → 0 변화로 한다"를 덧붙일 것을 권장한다. 일 초기화 때 이 두 값도 바뀌는지는 SRS에 없으므로 [확인 필요]이다.
  - [구체화] 스텝 #2의 시간 변경 방법을 G2T-1447과 맞춘다: "NTP : Disable 후 변경".
- TC에만 있는 내용 (유지 권장): 스텝 #1에서 세 값을 비기본값으로 바꿔 두어 변화를 관찰하는 사전 설정. 구체적 날짜 예시(2026-10-31 23:49 → 11-01).
