#!/usr/bin/env python3
"""G2T Xray Test Repository 폴더(하위 폴더 포함)의 TC를 Excel(xlsx) 1개 파일로 export한다.

  python3 export.py                                   # /Gen2 - Embedded → exports/Gen2 - Embedded_<날짜>.xlsx
  python3 export.py "/Gen2 - Embedded(AI Generated)"  # 다른 폴더
  python3 export.py -o out.xlsx                       # 출력 파일 지정

시트
  Summary : TC 건수, Gen2 Project·Priority 분포, 대분류 폴더별 TC 수(하위 폴더 포함)
  TC List : Key(Jira 링크) / Summary / Action / Data / Expected Result / Gen2 Project / System / Priority /
            대분류/중분류(Summary의 2·3번째 [..]) /
            연결된 SRS(Test 링크 AGSRS, 첫 키로 하이퍼링크 / Sanity Check·Long Term·Intergration Test 폴더는 '(SRS 불필요)' / 그 외 없으면 빈칸). 스텝 1개 = 1행, Action·Data·Expected Result 외 열은 TC 단위로 병합.
            TC 순서는 Xray 폴더 순서.
  Priority 규칙 : Priority 기준표 (마지막 시트)
읽기 전용 (Jira/Xray에 쓰지 않음). 환경변수 XRAY_CLIENT_ID, XRAY_CLIENT_SECRET 필요. 의존성: openpyxl.
"""
import argparse
import datetime
import json
import re
from collections import Counter
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from upload import ROOT, Xray

PAGE = 100
FIELDS = ["key", "summary", "priority", "customfield_13867", "issuelinks", "status"]
WIP_STATUS = {"해야 할 일", "진행 중", "To Do", "In Progress"}  # TC 작성 중
WIP_FILL = "FFE699"
SRS_EXEMPT_FOLDERS = {"Sanity Check", "Long Term", "Intergration Test"}  # SKILL.md 4번: SRS Epic 없는 중분류 + 통합 테스트
QUERY = """query($p:String!,$path:String!,$s:Int!,$l:Int!,$f:[String]){
 getTests(projectId:$p, folder:{path:$path, includeDescendants:true}, limit:$l, start:$s){
  total results{ folder{path} jira(fields:$f) steps{ action data result } } } }"""

FONT = "맑은 고딕"
# 단색 테마(연한 녹색): HEAD = 두 시트 공통 헤더 배경, MAIN = 제목·강조 글자, TINT = 강조 행 배경
INK, MAIN, HEAD, TINT, GRAY = "343A40", "2B8A3E", "C3E6CB", "EBFBEE", "868E96"
THIN, LINE = Side(style="thin", color="D9D9D9"), Side(style="medium", color="595959")


def font(size=10, bold=False, color="000000", **kw):
    return Font(name=FONT, size=size, bold=bold, color=color, **kw)


def fill(color):
    return PatternFill("solid", fgColor=color)


LINE_PT, PAD_PT, MAX_PT = 14.5, 6, 409  # 맑은 고딕 10pt 한 줄 높이, 위아래 여백, Excel 최대 행 높이


def text_lines(text, width):
    """열 너비(width)에서 줄바꿈될 때의 줄 수를 넉넉하게 추정 (한글 등 전각 문자는 2칸)."""
    usable = max(width - 2, 1)
    n = 0
    for para in str(text or "").split("\n"):
        w = sum(2 if ord(ch) > 0x2E80 else 1.1 for ch in para)
        n += max(1, -(-int(w) // int(usable)))
    return n


def lines_pt(n):
    return n * LINE_PT + PAD_PT


def opt(v):
    if isinstance(v, dict):
        return v.get("value") or v.get("name") or v.get("displayName") or ""
    if isinstance(v, list):
        return ", ".join(opt(x) for x in v)
    return "" if v is None else str(v)


def fetch(x, project_id, path, cfg):
    fields = FIELDS + [cfg["gen2_project_field"]]
    out, start = [], 0
    while True:
        d = x.gql(QUERY, {"p": project_id, "path": path, "s": start, "l": PAGE, "f": fields})["getTests"]
        out += d["results"]
        print(f"  {len(out)}/{d['total']}")
        start += PAGE
        if start >= d["total"]:
            return out


def folder_tree(x, project_id, path):
    """[(depth, name, path, 직접 TC, 하위 포함 TC)] — Xray 화면 순서."""
    root = x.gql("query($p:String!,$path:String!){getFolder(projectId:$p,path:$path){name path testsCount folders}}",
                 {"p": project_id, "path": path})["getFolder"]
    out = []

    def walk(n, depth):
        i = len(out)
        out.append([depth, n["name"], n["path"], n.get("testsCount") or 0, 0])
        for c in n.get("folders") or []:
            walk(c, depth + 1)
        out[i][4] = out[i][3] + sum(r[3] for r in out[i + 1:])

    walk(root, 0)
    return out


# ---------- TC List ----------
def tc_sheet(wb, tests, cfg):
    ws = wb.create_sheet("TC List")
    header = ["Key", "Summary", "Action", "Data", "Expected Result", "Gen2 Project", "System", "Priority",
              "대분류 / 중분류", "연결된 SRS"]
    widths = [12, 50, 55, 28, 55, 12, 11, 10, 40, 16]
    ws.append(header)
    ws.row_dimensions[1].height = 28
    for i, (c, w) in enumerate(zip(ws[1], widths), 1):
        c.font, c.fill = font(10, True, INK), fill(HEAD)
        c.alignment = Alignment(horizontal="center", vertical="center")
        c.border = Border(left=THIN, right=THIN, top=THIN, bottom=LINE)
        ws.column_dimensions[get_column_letter(i)].width = w

    row = 2
    for t in tests:
        j = t["jira"]
        steps = t.get("steps") or [{}]
        tags = re.findall(r"\[([^\]]*)\]", re.match(r"^(\[[^\]]*\]\s*)*", j.get("summary") or "").group(0))
        srs = [l["outwardIssue"]["key"] for l in j.get("issuelinks") or []
               if l["type"]["name"] == "Test" and (l.get("outwardIssue") or {}).get("key", "").startswith("AGSRS-")]
        exempt = SRS_EXEMPT_FOLDERS & set(((t.get("folder") or {}).get("path") or "").split("/"))
        head = {1: j["key"], 2: j.get("summary"), 6: opt(j.get(cfg["gen2_project_field"])),
                7: opt(j.get("customfield_13867")), 8: opt(j.get("priority")), 9: " / ".join(tags[1:3]), 10: "\n".join(srs) or ("(SRS 불필요)" if exempt else "")}
        first, last = row, row + len(steps) - 1
        wip = opt(j.get("status")) in WIP_STATUS
        heights = []
        for k, s in enumerate(steps):
            vals = {3: s.get("action") or "", 4: s.get("data") or "", 5: s.get("result") or ""}
            heights.append(max(text_lines(v, widths[col - 1]) for col, v in vals.items()))
            for col in range(1, 11):
                c = ws.cell(row, col, (head[col] if k == 0 else None) if col in head else vals[col])
                c.font = font(color=INK)
                if wip:
                    c.fill = fill(WIP_FILL)
                c.alignment = Alignment(wrap_text=True, vertical="center" if col in head else "top",
                                        horizontal="center" if col in (1, 6, 7, 8, 10) else "left")
                c.border = Border(left=THIN, right=THIN, top=THIN, bottom=LINE if row == last or (k == 0 and col in head) else THIN)
            row += 1
        # 병합 셀(Summary 등)은 TC 전체 높이 안에 들어가야 함 → 모자라면 마지막 스텝 행을 늘림
        need = max(text_lines(v, widths[col - 1]) for col, v in head.items())
        heights = [lines_pt(h) for h in heights]
        heights[-1] += max(0, lines_pt(need) - sum(heights))
        for i, h in enumerate(heights):
            ws.row_dimensions[first + i].height = min(h, MAX_PT)
        key = ws.cell(first, 1)
        key.hyperlink = f"https://{cfg['jira_site']}/browse/{j['key']}"
        key.font = font(10, color="0563C1", underline="single")
        if srs:
            cell = ws.cell(first, 10)
            cell.hyperlink = f"https://{cfg['jira_site']}/browse/{srs[0]}"
            cell.font = font(10, color="0563C1", underline="single")
        if last > first:
            for col in head:
                ws.merge_cells(start_row=first, start_column=col, end_row=last, end_column=col)

    ws.freeze_panes = "C2"
    ws.auto_filter.ref = f"A1:J{row - 1}"
    ws.sheet_view.zoomScale = 90
    ws.print_title_rows = "1:1"
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = 1, 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    return row - 2


# ---------- Summary ----------
def header_cells(ws, cells, labels):
    for c, h in zip(cells, labels):
        cell = ws[c]
        cell.value, cell.font, cell.fill = h, font(10, True, INK), fill(HEAD)
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = Border(left=THIN, right=THIN, top=THIN, bottom=LINE)
        ws.row_dimensions[cell.row].height = 22


def body_row(ws, cells, values, bold=False, bg=None):
    for i, (c, v) in enumerate(zip(cells, values)):
        cell = ws[c]
        cell.value, cell.font, cell.border = v, font(10, bold, INK), Border(bottom=THIN)
        cell.alignment = Alignment(horizontal="left" if i == 0 else "center", vertical="center")
        if bg:
            cell.fill = fill(bg)
        ws.row_dimensions[cell.row].height = 20


def summary_sheet(wb, folder, tests, tree, cfg):
    ws = wb.create_sheet("Summary", 0)
    ws.sheet_view.showGridLines = False
    for col, w in zip("ABCDEFG", [2, 62, 12, 3, 18, 12, 3]):
        ws.column_dimensions[col].width = w

    ws["B2"] = f"{folder.strip('/')} TC Export"
    ws["B2"].font = font(18, True, MAIN)
    ws["B3"] = f"G2T Xray Test Repository  ·  {folder}  ·  {datetime.datetime.now():%Y-%m-%d %H:%M} 기준"
    ws["B3"].font = font(10, color=GRAY)
    ws.row_dimensions[2].height, ws.row_dimensions[3].height = 32, 18

    l1 = [r for r in tree if r[0] == 1]
    for (a, b), (label, value) in zip([("B", "B"), ("C", "F")], [("전체 TC", len(tests)), ("대분류 폴더", len(l1))]):
        ws.merge_cells(f"{a}5:{b}5")
        ws.merge_cells(f"{a}6:{b}6")
        ws[f"{a}5"], ws[f"{a}6"] = label, value
        ws[f"{a}5"].font, ws[f"{a}6"].font = font(10, True, INK), font(20, True, MAIN)
        for r, bg in ((5, HEAD), (6, TINT)):
            for c in ws[f"{a}{r}:{b}{r}"][0]:
                c.fill = fill(bg)
                c.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[5].height, ws.row_dimensions[6].height = 22, 38

    # 분포
    def dist(top, left, title, counter):
        right = chr(ord(left) + 1)
        ws[f"{left}{top}"] = title
        ws[f"{left}{top}"].font = font(11, True, MAIN)
        header_cells(ws, [f"{left}{top + 1}", f"{right}{top + 1}"], ("값", "TC"))
        r = top + 2
        for k, v in counter.most_common():
            body_row(ws, [f"{left}{r}", f"{right}{r}"], (k or "(없음)", v))
            r += 1
        return r

    g2 = Counter(opt(t["jira"].get(cfg["gen2_project_field"])) for t in tests)
    pr = Counter(opt(t["jira"].get("priority")) for t in tests)
    end = max(dist(8, "B", "Gen2 Project", g2), dist(8, "E", "Priority", pr))

    # 폴더 계층: 대분류(최상위 하위 폴더)별 TC 수 (하위 폴더 포함)
    top = end + 1
    ws[f"B{top}"] = "폴더별 TC (대분류, 하위 폴더 포함)"
    ws[f"B{top}"].font = font(11, True, MAIN)
    header_cells(ws, [f"B{top + 1}", f"C{top + 1}"], ("폴더", "TC"))
    root = tree[0]
    r = top + 2
    body_row(ws, [f"B{r}", f"C{r}"], (root[1], root[4]), bold=True, bg=TINT)
    for _, name, _, _, sub in l1:
        r += 1
        body_row(ws, [f"B{r}", f"C{r}"], ("    " + name, sub))
    if root[3]:
        r += 1
        body_row(ws, [f"B{r}", f"C{r}"], ("    미분류", root[3]))
    ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = 1, 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True


# ---------- Priority 규칙 ----------
# SKILL.md 3번 기준표와 같은 내용 (전사 도메인 기준). 기준을 바꾸면 SKILL.md와 함께 고친다.
PRIORITY_RULES = [
    ("Highest", "시스템 또는 핵심 서비스 불가 상태 유발 / 모든 사용자에게 즉시 영향 / 회피·우회 불가"),
    ("High", "주요 기능 오류 / 우회 경로 존재하나 불편함 큼"),
    ("Medium", "주요 기능 아닌 일반 기능 오류 / 제한된 상황에서만 영향"),
    ("Low", "기능이 동작 안 해도 서비스 이용에 큰 지장 없음"),
]
PRIORITY_RULES_EXTRA = [
    ("SRS 링크 없음·범위 불명확 (통합·Sanity·장기 테스트)", "Medium"),
    ("WebHMI·진단·제어, 초기화·리셋·설정 변경·Nameplate·커미셔닝", "Medium"),
    ("펌웨어 업데이트·복구 (브릭 가능성 포함)", "High"),
    ("LED 표시", "Low"),
    ("보안: 업데이트 무결성·서명", "High"),
    ("보안: 부팅·저장, 통신·인증(JWT, TLS), 로그인, SSH (엔지니어 전용)", "Medium"),
    ("보안: 방화벽·Web 방어(Injection, XSS 등)", "일반 기준으로 판단"),
    ("보안: X.509·EST 인증서", "Medium"),
    ("VPP Dispatch, ESS 운전모드·출력 제한, Pre-PTO, Cellular, CAN Driver", "Medium"),
    ("Azure IoT Hub 연동 지원 (G2T-109)", "Highest"),
]
PRIORITY_NOTE = "판단 대상: 이 TC가 검증하는 기능이 실패하면 어떻게 되나. 같은 SRS에서 나온 TC라도 검증 범위가 다르면 다를 수 있다."


def rules_sheet(wb):
    ws = wb.create_sheet("Priority 규칙")
    ws.sheet_view.showGridLines = False
    for col, w in zip("ABC", [2, 14, 90]):
        ws.column_dimensions[col].width = w
    ws["B2"] = "Priority 규칙"
    ws["B2"].font = font(18, True, MAIN)
    ws["B3"] = PRIORITY_NOTE
    ws["B3"].font = font(10, color=GRAY)
    header_cells(ws, ["B5", "C5"], ("Priority", "기준"))
    for i, (name, desc) in enumerate(PRIORITY_RULES, 6):
        body_row(ws, [f"B{i}", f"C{i}"], (name, desc))
        ws[f"C{i}"].alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
        ws[f"B{i}"].alignment = Alignment(horizontal="center", vertical="center")
    top = 6 + len(PRIORITY_RULES) + 1
    ws[f"B{top}"] = "Embedded 보충 기준"
    ws[f"B{top}"].font = font(11, True, MAIN)
    header_cells(ws, [f"B{top + 1}", f"C{top + 1}"], ("Priority", "대상"))
    for i, (desc, name) in enumerate(PRIORITY_RULES_EXTRA, top + 2):
        body_row(ws, [f"B{i}", f"C{i}"], (name, desc))
        ws[f"C{i}"].alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
        ws[f"B{i}"].alignment = Alignment(horizontal="center", vertical="center")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder", nargs="?", default="/Gen2 - Embedded", help="Xray 폴더 경로 (기본: /Gen2 - Embedded)")
    ap.add_argument("-o", "--output", help="출력 xlsx 경로 (기본: exports/<폴더명>_<YYYYMMDD>.xlsx)")
    args = ap.parse_args()

    cfg = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
    pid = cfg["tc_project"]["id"]
    x = Xray()
    print(f"{args.folder} 조회 중...")
    tree = folder_tree(x, pid, args.folder)
    tests = fetch(x, pid, args.folder, cfg)
    if tree[0][4] != len(tests):
        print(f"⚠ 폴더 합계 {tree[0][4]}건 ≠ 조회 {len(tests)}건")
    order = {r[2]: i for i, r in enumerate(tree)}
    order[args.folder] = len(tree)  # 최상위 폴더에 바로 있는 TC는 맨 뒤 (Xray 화면과 같음)
    tests.sort(key=lambda t: (order.get((t.get("folder") or {}).get("path"), len(tree) + 1),
                              int(t["jira"]["key"].split("-")[1])))

    wb = Workbook()
    wb.remove(wb.active)
    n_rows = tc_sheet(wb, tests, cfg)
    summary_sheet(wb, args.folder, tests, tree, cfg)
    rules_sheet(wb)
    wb.active = 0

    out = Path(args.output) if args.output else (
        ROOT / "exports" / f"{args.folder.strip('/').replace('/', '_')}_{datetime.date.today():%Y%m%d}.xlsx")
    out.parent.mkdir(parents=True, exist_ok=True)
    wb.save(out)
    print(f"완료: TC {len(tests)}건, {n_rows}행 → {out}")


if __name__ == "__main__":
    main()
