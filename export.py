#!/usr/bin/env python3
"""G2T Xray Test Repository 폴더(하위 폴더 포함)의 TC를 Excel(xlsx) 1개 파일로 export한다.

  python3 export.py                                   # /Gen2 - Embedded → exports/Gen2 - Embedded_<날짜>.xlsx
  python3 export.py "/Gen2 - Embedded(AI Generated)"  # 다른 폴더
  python3 export.py -o out.xlsx                       # 출력 파일 지정

시트
  Summary : TC·스텝 건수, Gen2 Project·Priority 분포, Xray 폴더 계층(직접 TC / 하위 포함 TC, 중분류는 그룹으로 접기/펼치기)
  TC List : Key(Jira 링크) / Summary / Action / Data / Expected Result / Gen2 Project / System / Priority /
            대분류/중분류(Summary의 2·3번째 [..]). 스텝 1개 = 1행, Action·Data·Expected Result 외 열은 TC 단위로 병합.
            TC 순서는 Xray 폴더 순서.
읽기 전용 (Jira/Xray에 쓰지 않음). 환경변수 XRAY_CLIENT_ID, XRAY_CLIENT_SECRET 필요. 의존성: openpyxl.
"""
import argparse
import datetime
import json
import re
from collections import Counter
from pathlib import Path

from openpyxl import Workbook
from openpyxl.formatting.rule import DataBarRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from upload import ROOT, Xray

PAGE = 100
FIELDS = ["key", "summary", "priority", "customfield_13867"]
QUERY = """query($p:String!,$path:String!,$s:Int!,$l:Int!,$f:[String]){
 getTests(projectId:$p, folder:{path:$path, includeDescendants:true}, limit:$l, start:$s){
  total results{ folder{path} jira(fields:$f) steps{ action data result } } } }"""

FONT = "맑은 고딕"
INK, VIOLET, TEAL, BAND, GRAY, MUTED = "343A40", "7048E8", "12B886", "F8F5FF", "868E96", "ADB5BD"
THIN, LINE = Side(style="thin", color="DEE2E6"), Side(style="medium", color="B197FC")
# 카드: (제목 배경, 값 배경, 값 글자)
CARDS = [("FF6B6B", "FFF0F0", "E03131"), ("FCC419", "FFF9DB", "E67700"),
         ("20C997", "E6FCF5", "087F5B"), ("339AF0", "E7F5FF", "1864AB")]
# 대분류 색 (배경, 글자) — 순서대로 돌려 씀
CATS = [("FFE3E3", "E03131"), ("FFF3BF", "E67700"), ("D3F9D8", "2B8A3E"), ("D0EBFF", "1971C2"),
        ("E5DBFF", "6741D9"), ("FFE8CC", "D9480F"), ("C3FAE8", "0C8599"), ("FFDEEB", "C2255C")]


def font(size=10, bold=False, color="000000", **kw):
    return Font(name=FONT, size=size, bold=bold, color=color, **kw)


def fill(color):
    return PatternFill("solid", fgColor=color)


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
def tc_sheet(wb, tests, cfg, cat_color):
    ws = wb.create_sheet("TC List")
    header = ["Key", "Summary", "Action", "Data", "Expected Result", "Gen2 Project", "System", "Priority",
              "대분류 / 중분류"]
    widths = [12, 50, 55, 28, 55, 12, 11, 10, 40]
    ws.append(header)
    ws.row_dimensions[1].height = 28
    for i, (c, w) in enumerate(zip(ws[1], widths), 1):
        c.font, c.fill = font(10, True, "FFFFFF"), fill(VIOLET if i <= 5 else TEAL)
        c.alignment = Alignment(horizontal="center", vertical="center")
        c.border = Border(left=Side(style="thin", color="FFFFFF"), right=Side(style="thin", color="FFFFFF"))
        ws.column_dimensions[get_column_letter(i)].width = w

    row = 2
    for n, t in enumerate(tests):
        j = t["jira"]
        steps = t.get("steps") or [{}]
        tags = re.findall(r"\[([^\]]*)\]", re.match(r"^(\[[^\]]*\]\s*)*", j.get("summary") or "").group(0))
        head = {1: j["key"], 2: j.get("summary"), 6: opt(j.get(cfg["gen2_project_field"])),
                7: opt(j.get("customfield_13867")), 8: opt(j.get("priority")), 9: " / ".join(tags[1:3])}
        first, last = row, row + len(steps) - 1
        bg = fill(BAND) if n % 2 else None
        parts = ((t.get("folder") or {}).get("path") or "").split("/")
        cat = cat_color.get(parts[2]) if len(parts) > 2 else None
        for k, s in enumerate(steps):
            vals = {3: s.get("action") or "", 4: s.get("data") or "", 5: s.get("result") or ""}
            for col in range(1, 10):
                c = ws.cell(row, col, head.get(col) if k == 0 else vals.get(col))
                c.font = font(color=INK)
                c.alignment = Alignment(wrap_text=True, vertical="center" if col in head else "top",
                                        horizontal="center" if col in (1, 6, 7, 8) else "left")
                c.border = Border(left=THIN, right=THIN, top=THIN, bottom=LINE if row == last else THIN)
                if bg:
                    c.fill = bg
                if col == 9 and cat:
                    c.fill, c.font = fill(cat[0]), font(10, True, cat[1])
            row += 1
        key = ws.cell(first, 1)
        key.hyperlink = f"https://{cfg['jira_site']}/browse/{j['key']}"
        key.font = font(10, True, "1C7ED6", underline="single")
        if last > first:
            for col in head:
                ws.merge_cells(start_row=first, start_column=col, end_row=last, end_column=col)

    ws.freeze_panes = "C2"
    ws.auto_filter.ref = f"A1:I{row - 1}"
    ws.sheet_view.zoomScale = 90
    ws.print_title_rows = "1:1"
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = 1, 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    return row - 2


# ---------- Summary ----------
def summary_sheet(wb, folder, tests, tree, n_rows, cfg, cat_color):
    ws = wb.create_sheet("Summary", 0)
    ws.sheet_view.showGridLines = False
    for col, w in zip("ABCDEFGH", [2, 46, 12, 14, 30, 3, 18, 10]):
        ws.column_dimensions[col].width = w

    ws["B2"] = f"{folder.strip('/')} TC Export"
    ws["B2"].font = font(20, True, VIOLET)
    ws["B3"] = (f"G2T Xray Test Repository  ·  {folder}  ·  "
                f"{datetime.datetime.now():%Y-%m-%d %H:%M} 기준")
    ws["B3"].font = font(10, color=GRAY)
    ws.row_dimensions[2].height = 30

    n_steps = sum(len(t.get("steps") or []) for t in tests)
    no_step = sum(1 for t in tests if not t.get("steps"))
    l1 = [r for r in tree if r[0] == 1]
    l2 = [r for r in tree if r[0] == 2]
    cards = [("전체 TC", len(tests)), ("전체 스텝", n_steps), ("대분류 폴더", len(l1)),
             ("중분류 폴더", f"{sum(1 for r in l2 if r[4])} / {len(l2)}")]
    spots = [("B", "B"), ("C", "D"), ("E", "E"), ("G", "H")]
    for (a, b), (label, value), (c1, c2, c3) in zip(spots, cards, CARDS):
        ws.merge_cells(f"{a}5:{b}5")
        ws.merge_cells(f"{a}6:{b}6")
        ws[f"{a}5"], ws[f"{a}6"] = label, value
        ws[f"{a}5"].font, ws[f"{a}6"].font = font(10, True, "FFFFFF"), font(22, True, c3)
        for r, bg in ((5, c1), (6, c2)):
            for c in ws[f"{a}{r}:{b}{r}"][0]:
                c.fill = fill(bg)
                c.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[5].height, ws.row_dimensions[6].height = 20, 36
    ws["B7"] = (f"중분류 폴더: TC가 있는 폴더 / 전체 폴더  ·  스텝 없는 TC {no_step}건  ·  "
                f"TC List 시트 {n_rows}행")
    ws["B7"].font = font(9, color=GRAY)

    # 분포 표
    def dist(top, left, title, counter, color, tint):
        ws[f"{left}{top}"] = title
        ws[f"{left}{top}"].font = font(12, True, color)
        cols = [left, chr(ord(left) + 1)]
        for c, h in zip(cols, ("값", "TC")):
            cell = ws[f"{c}{top + 1}"]
            cell.value, cell.font, cell.fill = h, font(10, True, "FFFFFF"), fill(color)
            cell.alignment = Alignment(horizontal="center")
        r = top + 2
        for k, v in counter.most_common():
            ws[f"{cols[0]}{r}"], ws[f"{cols[1]}{r}"] = k or "(없음)", v
            for c in cols:
                ws[f"{c}{r}"].font = font(color=INK)
                ws[f"{c}{r}"].border = Border(bottom=THIN)
                if (r - top) % 2:
                    ws[f"{c}{r}"].fill = fill(tint)
            ws[f"{cols[1]}{r}"].alignment = Alignment(horizontal="center")
            r += 1
        return r

    g2 = Counter(opt(t["jira"].get(cfg["gen2_project_field"])) for t in tests)
    pr = Counter(opt(t["jira"].get("priority")) for t in tests)
    end = max(dist(9, "B", "Gen2 Project", g2, "F06595", "FFF0F6"),
              dist(9, "G", "Priority", pr, "FF922B", "FFF4E6"))

    # 폴더 계층
    top = end + 1
    ws[f"B{top}"] = "폴더 계층 (Xray Test Repository)"
    ws[f"B{top}"].font = font(12, True, VIOLET)
    hdr = top + 1
    for c, h in zip("BCDE", ("폴더", "직접 TC", "하위 포함 TC", "비율")):
        cell = ws[f"{c}{hdr}"]
        cell.value, cell.font, cell.fill = h, font(10, True, "FFFFFF"), fill(TEAL)
        cell.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[hdr].height = 22
    cat = None
    total = tree[0][4] or 1
    r = hdr + 1
    for i, (depth, name, _, direct, sub) in enumerate(tree):
        is_last = depth == 2 and (i + 1 == len(tree) or tree[i + 1][0] < 2)
        label = name if depth == 0 else ("▸ " + name if depth == 1 else ("└ " if is_last else "├ ") + name)
        ws[f"B{r}"], ws[f"C{r}"], ws[f"D{r}"], ws[f"E{r}"] = label, direct, sub, sub / total
        empty = sub == 0
        if depth == 1:
            cat = cat_color[name]
        if depth == 0:
            style = (font(11, True, "FFFFFF"), fill(VIOLET))
        elif depth == 1:
            style = (font(10, True, MUTED if empty else cat[1]), fill("F1F3F5" if empty else cat[0]))
        else:
            style = (font(10, color=MUTED if empty else INK), None)
        for c in "BCDE":
            cell = ws[f"{c}{r}"]
            cell.font = style[0]
            if style[1]:
                cell.fill = style[1]
            cell.border = Border(bottom=THIN)
            cell.alignment = Alignment(horizontal="left" if c == "B" else "center", vertical="center",
                                       indent=[0, 0, 2][depth] if c == "B" else 0)
        ws[f"E{r}"].number_format = "0.0%"
        if depth == 2:
            ws.row_dimensions[r].outlineLevel = 1
        r += 1
    ws.conditional_formatting.add(f"E{hdr + 2}:E{r - 1}",
                                  DataBarRule(start_type="num", start_value=0, end_type="num", end_value=1,
                                              color="FF8787"))
    ws[f"B{r + 1}"] = "직접 TC: 그 폴더에 바로 있는 TC  ·  하위 포함 TC: 하위 폴더까지 합친 TC (Xray 화면의 괄호 숫자)"
    ws[f"B{r + 1}"].font = font(9, color=GRAY)
    ws.sheet_properties.outlinePr.summaryBelow = False
    ws.freeze_panes = f"A{hdr + 1}"
    ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = 1, 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True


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
    cat_color = {r[1]: CATS[i % len(CATS)] for i, r in enumerate(r for r in tree if r[0] == 1)}
    n_rows = tc_sheet(wb, tests, cfg, cat_color)
    summary_sheet(wb, args.folder, tests, tree, n_rows, cfg, cat_color)
    wb.active = 0

    out = Path(args.output) if args.output else (
        ROOT / "exports" / f"{args.folder.strip('/').replace('/', '_')}_{datetime.date.today():%Y%m%d}.xlsx")
    out.parent.mkdir(parents=True, exist_ok=True)
    wb.save(out)
    print(f"완료: TC {len(tests)}건, {n_rows}행 → {out}")


if __name__ == "__main__":
    main()
