# Xray API Key 발급 및 등록 방법

Xray Cloud API Key는 **Jira 관리자만 발급**할 수 있다. 관리자가 발급하되, 키는 **실제 사용할 사용자 계정에 할당**한다.

## 1. 발급 (Jira 관리자가 수행)

1. Jira(`my.desk.qcells.com`) 오른쪽 위 **⚙ 설정** → **Apps**
2. 왼쪽 메뉴를 아래로 스크롤 → **XRAY** 섹션 → **API Keys**
3. **Create API Key** 클릭
4. **User** 항목에서 키를 사용할 사용자(요청자 본인 계정)를 검색해 선택
   - 관리자 본인 계정이 아니라 **요청자 계정**을 선택해야 한다.
   - 키는 선택된 사용자의 Jira 권한으로 동작하고, 생성 이력도 그 사용자로 남는다.
5. **Generate** 클릭
6. 표시되는 **Client ID**, **Client Secret**을 바로 복사
   - Secret은 다시 볼 수 없을 수 있으니 즉시 복사한다.
7. 두 값을 요청자에게 **안전한 경로**(사내 메신저 DM 등)로 전달
   - 이메일 본문, 공개 채널, 이슈 댓글에 붙여넣지 않는다.

> 키 폐기: 같은 **API Keys** 화면에서 해당 키를 삭제하면 즉시 무효화된다.

### 관리자 요청 문구 예시
> 안녕하세요. G2T 프로젝트에 Xray TC를 API로 업로드하려고 합니다.
> Jira 설정 → Apps → XRAY → API Keys에서 **제 계정으로 지정해** Xray API Key(Client ID / Client Secret)를 발급해 주실 수 있을까요?

## 2. 사용자 측 사전 조건
- 본인 계정에 **G2T 프로젝트 이슈 생성 권한**이 있어야 한다 (G2T에서 Xray Test를 직접 만들 수 있으면 OK).

## 3. GitHub Secret 등록 (요청자가 수행)
1. repo **Settings** → 왼쪽 **Secrets and variables** → **Agents**
   (Actions 페이지가 아님. Agents 메뉴가 없으면 **Environments** → `copilot` → Environment secrets)
2. **New secret**으로 두 개 등록
   - `XRAY_CLIENT_ID` = Client ID
   - `XRAY_CLIENT_SECRET` = Client Secret
3. 채팅·코드·커밋에는 절대 붙여넣지 않는다.

## 4. 방화벽 허용 (요청자가 수행)
1. repo **Settings** → 왼쪽 **Code, planning, and automation** 아래 **Copilot** 펼치기 → **Internet access**
2. **Copilot in the cloud** 섹션의 **Custom allowlist** 클릭
3. `xray.cloud.getxray.app` 입력 → **Add rule** → **Save changes**

## 5. 확인
- repo 상단 **Agents** 탭에서 **이 repo를 지정한 새 세션**을 시작한 뒤 인증 테스트를 요청한다 (`/api/v2/authenticate` 호출 성공 여부만 확인, 토큰은 출력하지 않음).
- Secret·방화벽 설정은 세션 시작 시에만 적용된다. repo 없이 시작한 세션에는 적용되지 않는다.
