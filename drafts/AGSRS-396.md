# AGSRS-396 System Stability Validation Feature

| 항목 | 값 |
|---|---|
| SRS | AGSRS-396 [SRS][SID0909] System Stability Validation Feature |
| Epic | AGSRS-209 [SysRS][SID0909] System Stability |
| Feature | AGSRS-200 [SID0900]Performance and Stability |
| Test Case 필드 | Required |
| 기존 연결 TC | 없음 |
| 상태 | 검토 중 |

> 사람이 직접 시험하는 흐름: 터미널 1에 `[Health]` 로그를 띄워 두고, 터미널 2에서 계산값 확인 → CPU 부하 → 메모리 점유 순서로 시험한다. 조작·확인 모두 SRS 테스트 방법의 명령어를 그대로 쓴다 (Web HMI에 점검 실행 항목 없음, SRS 범위 참고).
> Happy case만 작성. SRS 내용 2번(CAN, RS-485, LAN 포트 이상 진단)은 테스트 방법이 없어 TC 스텝에서 제외하고 SRS 보강 요청으로 올렸다.
> 보강 요청이 있어 업로드하지 않는다 (대전제). 초안은 SRS 테스트 방법 1~3번 기준이다.
> 같은 항목·같은 등급 경보는 1시간 동안 재출력되지 않으므로 반복 시험은 1시간 뒤 또는 sys_manager 재시작 후 한다.

## TC 1

| 항목 | 값 |
|---|---|
| 제목 | [AC GEN2][Performance and Stability][System Stability] System Stability Validation Feature |
| 검증 REQ | SRS 테스트 방법 1~3 (REQ ID 없음) |
| Level1 Category | Performance and Stability |
| Gen2 Project | ALL |
| Priority | Low |
| Priority 근거 | CPU·메모리 이상 진단은 로그 경고만 남기는 기능, 동작 안 해도 서비스 이용에 큰 지장 없음 |
| G2T | G2T-2859 |

| # | Action | Data | Expected Result |
|---|---|---|---|
| 1 | PC 브라우저에서 Web HMI에 로그인하고 `Service > System`에서 `SSH (Port 22)`를 Enable한다 (R11 이상) | | |
| 2 | Web HMI `Service > Log Level`에서 system_manager 로그 레벨을 INFO로 설정한다 | | |
| 3 | 터미널 1을 열고 장비에 SSH로 접속한다 | | |
| 4 | Health 로그를 띄운다: `journalctl -u docker-loader -f \| grep '\[Health\]'` | | |
| 5 | 터미널 2를 열고 장비에 SSH로 접속한다 | | |
| 6 | 로그를 띄운 채 10분 기다린다 | | 터미널 1에 `[Health] metrics:` 줄이 5분(300초) 간격으로 출력되고 `resource:cpu_usage`, `resource:memory_usage`가 포함되는지 확인한다 |
| 7 | 터미널 2에서 load average를 확인한다: `uptime` | | |
| 8 | 터미널 2에서 CPU 코어 수를 확인한다: `nproc` | | 1분 load average ÷ 코어 수 × 100(최대 100)이 터미널 1 `resource:cpu_usage` 값과 비슷한지 확인한다 |
| 9 | 터미널 2에서 메모리 정보를 확인한다: `grep -E 'MemTotal\|MemAvailable' /proc/meminfo` | | (MemTotal − MemAvailable) ÷ MemTotal × 100이 터미널 1 `resource:memory_usage` 값과 비슷한지 확인한다 |
| 10 | 터미널 2에서 코어 수만큼 CPU 부하를 건다: `for i in $(seq $(nproc)); do yes > /dev/null & done` | | |
| 11 | 2분 이상 기다린다 | | 다음 점검 시 터미널 1에 `[Health] WARNING resource:cpu_usage - CPU usage is high (value=…)`(80% 이상) 또는 `[Health] CRITICAL resource:cpu_usage - CPU usage is critically high (value=…)`(95% 이상)가 출력되는지 확인한다 |
| 12 | 터미널 2에서 CPU 부하를 끈다: `pkill yes` | | |
| 13 | 다음 점검(최대 5분)을 기다린다 | | 터미널 1에 등급이 내려간 `resource:cpu_usage` 경보가 한 번 더 출력되는지 확인한다 |
| 14 | 터미널 2에서 /dev/shm 여유를 확인한다: `df -h /dev/shm` | | |
| 15 | 터미널 2에서 메모리 사용률이 85% 이상이 되도록 /dev/shm에 파일을 쓴다: `dd if=/dev/zero of=/dev/shm/fill bs=1M count=<MB>` (`<MB>`는 `free -m`의 free 값과 스텝 9의 MemTotal로 계산) | | |
| 16 | 다음 점검(최대 5분)을 기다린다 | | 터미널 1에 `[Health] WARNING resource:memory_usage - Memory usage is high (value=…)`(85% 이상) 또는 `CRITICAL … Memory usage is critically high`(95% 이상)가 출력되는지 확인한다 |
| 17 | 터미널 2에서 시험 파일을 지운다: `rm /dev/shm/fill` | | |
| 18 | 터미널 1에서 `Ctrl+C`로 로그를 종료한다 | | |

## SRS 보강 요청

| TC | 규칙 | 부족한 내용 | 필요한 보강 |
|---|---|---|---|
| TC 1 | 대전제 (내용) | SRS 내용 2번 "CAN, RS-485, LAN 포트의 이상 여부를 진단하는 기능"에 대한 테스트 방법(사전 조건·명령어·PASS 기준)이 없어 Action/Expected Result를 쓸 수 없음 | 포트별 이상 진단 시험 방법 추가, 구현이 없으면 SRS 내용 수정 |
| TC 1 | 6번 (스텝) 명령어 출처 | 메모리 85% 점유 방법이 /dev/shm 상한에 걸리면 "메모리 점유 도구"라고만 되어 있고 도구·명령어가 없음 | 대체 메모리 점유 명령어 명시 |
| TC 1 | 대전제 (필드) | 상위 Epic AGSRS-209의 `Test Case` 필드가 `Not Available`이라 SRS(`Required`)와 불일치 | Epic 필드 정리 여부 확인 (TC 생성에는 영향 없음) |

## 기존 TC 비교

- 연결된 TC 없음. 폴더 `/Gen2 - Embedded/Performance and Stability/System Stability` 조회 결과 사람 작성 TC 없음 (G2T 검색 기준).
- Log Level 경로(`Service > Log Level`)·SSH Enable 경로는 G2T-2858 초안을 따랐다 (규칙 6-1).
