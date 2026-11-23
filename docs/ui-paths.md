# 조작 경로 사전

SRS에는 없지만 실제 시험에서 쓰는 조작 경로. TC 작성 규칙 6-1의 근거 3번.
리뷰에서 조작 경로를 지적받거나 사람이 쓴 TC에서 새 경로를 찾으면 추가한다.

| 설정 키 / 기능 | 조작 경로 | 선택 값 | 출처 |
|---|---|---|---|
| `EMS_Energy_Policy` (Energy Policy) | Web HMI `Configuration > Basic power control > Energy Policy` | Standby(0), Self Consumption(1), Manual Charge(3), Manual Discharge(4), Time of Use(5), Charge from Solar(6), Charge from Solar and Grid(7). 그 외 값(2, 8 등)은 UI에서 고를 수 없어 `mosquitto_pub`로 넣는다 | G2T-2748 |

## WebHMI 설정 항목 수집 (사용자 PC에서 실행)

WebHMI는 사내망 장비라 클라우드 세션에서는 접근할 수 없다. **사용자 PC의 Copilot CLI**에서 수집한다.

1. 준비 (PC, 처음 한 번)
   - `npm install -g @github/copilot` → 레포 클론 → 레포 폴더에서 `copilot` 실행
   - 브라우저 도구(Playwright MCP) 추가: CLI에서 `/mcp add` → 이름 `playwright`, 명령 `npx @playwright/mcp@latest`
2. 요청 예: "WebHMI `http://<장비 IP>` 들어가서 설정 메뉴 전부 수집해서 docs/ui-paths.md에 적어줘"
3. 수집 규칙
   - **읽기만 한다.** 설정 값을 바꾸거나 저장·적용·재부팅 버튼을 누르지 않는다.
   - 로그인 ID·비밀번호, 장비 IP·시리얼은 파일에 적거나 커밋하지 않는다.
   - 메뉴를 끝까지 펼쳐 **화면 경로 / 항목 이름 / 입력 형태(선택·숫자·토글) / 선택지·범위 / 대응 설정 키(알면)**를 적는다.
   - 결과는 아래 **WebHMI 설정 항목** 표에 넣고 commit·push한다.

## WebHMI 설정 항목

**이 표에 있는 항목은 TC에서 WebHMI 페이지에서 설정을 변경해 본다** (규칙 6-1 근거 3). UI에서 고를 수 없는 값만 `mosquitto_pub`·API로 넣는다.

| 화면 경로 | 항목 | 입력 형태 | 선택지·범위 | 설정 키 |
|---|---|---|---|---|
| `Configuration > Basic power control` | Energy Policy | 선택 | Standby(0), Self Consumption(1), Manual Charge(3), Manual Discharge(4), Time of Use(5), Charge from Solar(6), Charge from Solar and Grid(7) | `EMS_Energy_Policy` |
