# embedded-tc-create

SRS를 기반으로 Embedded 테스트케이스(TC)를 생성하고 Jira Xray에 import하는 스킬/도구 모음.

## 흐름
SRS → TC 초안(drafts/) → 사용자 검토·승인 → Xray 업로드 → 결과 보고

## 구조
| 경로 | 내용 |
|------|------|
| `.github/skills/embedded-tc-xray/SKILL.md` | 스킬 정의 (계속 다듬는 중) |
| `drafts/` | SRS별 TC 초안 (`<SRS키>.md`, 템플릿 `_TEMPLATE.md`), 개발 티켓 기반 임시 TC 초안 (`<개발 티켓 키>.md`, 템플릿 `_TEMPLATE_DEV.md`) |
| `upload.py` | 승인된 초안 → G2T Xray Test 업로드 (dry → `--create --limit 1` → `--create`). `--review`: 검토 대기 초안을 링크 없이 제목 `(AI TC 검토중)`으로 업로드. `--sync`: 올린 TC 스텝을 초안으로 교체 |
| `export.py` | Xray 폴더(하위 포함) TC → xlsx export (`python3 export.py ["/폴더"]`, Summary 시트(TC 수·분포·대분류별 TC) + TC List 시트: 열 Key(링크)·Summary·Action·Data·Expected Result·Gen2 Project·System·Priority·대분류/중분류 (Action·Data·Expected Result 외 TC별 병합), 읽기 전용, openpyxl 필요) |
| `exports/` | export 결과 xlsx |
| `config.json` | Jira/Xray 필드 ID·옵션·업로드 폴더 |
| `docs/` | 참고 문서 |
| `docs/tc-content-audit/` | 기존 사람 TC ↔ 연결 SRS 내용 점검 보고서 (2026-12-04, 읽기 전용, `README.md`에 요약, xlsx·docx 포함) |

## 사전 준비
- Atlassian MCP 연결 (Jira: `my.desk.qcells.com`)
- 환경변수 `XRAY_CLIENT_ID`, `XRAY_CLIENT_SECRET` (Xray Cloud API Key) — 출력/커밋 금지. 발급 방법: [docs/xray-api-key.md](docs/xray-api-key.md)
