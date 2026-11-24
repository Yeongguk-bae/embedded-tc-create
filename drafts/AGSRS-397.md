# AGSRS-397 Storage Device Validation Feature

| 항목 | 값 |
|---|---|
| SRS | AGSRS-397 [SRS][SID0910] Storage Device Validation Feature |
| Epic | AGSRS-210 [SysRS][SID0910] Storage Device Reliability |
| Feature | AGSRS-200 [SID0900]Performance and Stability |
| Test Case 필드 | Required |
| 기존 연결 TC | 없음 |
| 상태 | 업로드 완료 |

> 사람이 직접 시험하는 흐름: 터미널 1에 `[Health]` 로그를 띄워 두고 수명 값 → 경보 없음 → 쓰기량 경고 순서로 본다. 터미널 2는 명령 입력용.
> Happy case만 작성: 정상 보드(life_time 0x07 이하, pre_eol_info 0x01)에서 수명 경보가 없는 것을 확인한다. 수명 기준을 넘은 보드의 경보는 일부러 만들 수 없어 제외 (SRS 2번 참고).
> 2026-11-24 검토 통과 → G2T-2858을 `/Gen2 - Embedded/Performance and Stability/Storage Device Reliability`로 옮기고 AGSRS-397에 `Test` 링크 연결 (`Performance and Stability` SRS 연결 예외 삭제). G2T-2858 `TC_READY FOR EXECUTION`, AGSRS-397 `완료`·`Test Case = Ready`·코멘트.
> 쓰기량 진단(스텝 11~14)은 MPU R11.00.xx 이상, 수명 점검(스텝 4~10)은 R06.00.07 이상.

## TC 1

| 항목 | 값 |
|---|---|
| 제목 | [AC GEN2][Performance and Stability][Storage Device Reliability] Storage Device Validation Feature |
| 검증 REQ | SRS 테스트 방법 1~3 (REQ ID 없음) |
| Level1 Category | Performance and Stability |
| Gen2 Project | ALL |
| Priority | Low |
| Priority 근거 | eMMC 수명·쓰기량 진단은 로그 경고만 남기는 기능, 동작 안 해도 서비스 이용에 큰 지장 없음 |
| G2T | G2T-2858 |

| # | Action | Data | Expected Result |
|---|---|---|---|
| 1 | PC 브라우저에서 Web HMI에 로그인하고 `Service > System`에서 `SSH (Port 22)`를 Enable한다 (R11 이상) | | |
| 2 | Web HMI `Service > Log Level`에서 system_manager 로그 레벨을 INFO로 설정한다 | | |
| 3 | 터미널 1을 열고 장비에 SSH로 접속한다 | | |
| 4 | eMMC 장치 종류를 확인한다: `cat /sys/block/mmcblk2/device/type` | | `MMC`가 출력되는지 확인한다 |
| 5 | eMMC 수명 추정값을 읽고 기록한다: `cat /sys/block/mmcblk2/device/life_time` | | `0x01 0x01`처럼 두 값이 출력되는지 확인한다 |
| 6 | eMMC 예비 블록 상태를 읽고 기록한다: `cat /sys/block/mmcblk2/device/pre_eol_info` | | `0x01`처럼 한 값이 출력되는지 확인한다 |
| 7 | 기동 때 로그를 확인한다: `journalctl -u docker-loader -b --no-pager \| grep '\[Health\]'` | | `eMMC sysfs path discovered` 로그가 있고 `eMMC sysfs path not found` 로그는 없는지 확인한다 |
| 8 | 실시간 로그를 띄운다: `journalctl -u docker-loader -f \| grep '\[Health\]'` | | |
| 9 | 로그를 띄운 채 10분 기다린다 | | `[Health] metrics:` 줄에 `storage:emmc_life_a`, `storage:emmc_life_b`, `storage:emmc_pre_eol`이 5분 간격으로 출력되는지 확인한다<br>값이 스텝 5·6에서 읽은 값의 환산값과 같은지 확인한다 (life_time `0xN` → `N×10`, 예: `0x01` → `10.0` / pre_eol_info `0x0N` → `N.0`, 예: `0x01` → `1.0`) |
| 10 | 같은 로그에서 수명 경보를 확인한다 | | `storage:emmc_life_a`, `storage:emmc_life_b`, `storage:emmc_pre_eol`의 `[Health] WARNING`·`[Health] CRITICAL` 로그가 출력되지 않는지 확인한다<br>쓰기량 metrics 줄이 약 60초 간격으로 출력되고 `storage:emmc_write_excessive=false`인지 확인한다 |
| 11 | 터미널 2를 열고 장비에 SSH로 접속한 뒤 여유 공간을 확인한다: `df -h /edge/log` | | `Avail`이 300M 이상인지 확인한다 |
| 12 | 터미널 2에서 약 280 MiB를 쓴다: `dd if=/dev/zero of=/edge/log/emmc_write_test.bin bs=1M count=280 conv=fsync` | | |
| 13 | 2분 기다린 뒤 터미널 1 로그를 확인한다 | | `storage:emmc_write_delta_mb`에 약 280 MB가 반영되는지 확인한다 (샘플 경계에 걸치면 두 샘플에 나뉨)<br>`storage:emmc_write_window_sum_mb`가 274를 넘고 `storage:emmc_write_excessive=true`, `[Health] WARNING storage:emmc_write_excessive - hourly write I/O above 274.00 MB` 로그가 출력되는지 확인한다 |
| 14 | 터미널 2에서 시험 파일을 지운다: `rm /edge/log/emmc_write_test.bin` | | |
| 15 | 터미널 1에서 `Ctrl+C`로 로그를 종료한다 | | |

## SRS 보강 요청

| TC | 규칙 | 부족한 내용 | 필요한 보강 |
|---|---|---|---|

## 기존 TC 비교

- 연결된 TC 없음. 같은 기능의 사람 작성 TC: G2T-2416 `[AC GEN2][Unified Edge Platform][Host Service] eMMC Health 모니터링` (폴더 `/Gen2 - Embedded/Unified Edge Platform/Host Service`, AGSRS-303에 `Test` 링크)
  - G2T-2416은 쓰기량 진단(SRS 3번)만 스크립트(`test_emmcc_write_health_ewp2541.sh`)로 확인한다. 수명 점검·이상 진단(SRS 1·2번)은 없음.
  - 내 TC는 스크립트 없이 SRS 명령(`dd`)으로 같은 쓰기량 경고를 본다. Log Level 설정 경로(`Service > Log Level`)는 G2T-2416을 따랐다 (규칙 6-1).
