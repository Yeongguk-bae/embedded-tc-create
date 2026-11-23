#!/usr/bin/env python3
"""G2T Xray Test Repository 폴더(하위 폴더 포함)의 TC를 Excel(xlsx) 1개 파일로 export한다.

  python3 export.py                                   # /Gen2 - Embedded → exports/Gen2 - Embedded_<날짜>.xlsx
  python3 export.py "/Gen2 - Embedded(AI Generated)"  # 다른 폴더
  python3 export.py -o out.xlsx                       # 출력 파일 지정

시트 1개: Key(Jira 링크) / Summary / Action / Data / Expected Result / Gen2 Project / System / Priority /
대분류/중분류(Summary의 2·3번째 [..]). 스텝 1개 = 1행. Action·Data·Expected Result 외 열은 TC 단위로 셀 병합. 읽기 전용 (Jira/Xray에 쓰지 않음).
환경변수 XRAY_CLIENT_ID, XRAY_CLIENT_SECRET 필요. 의존성: openpyxl.
"""
import argparse
import datetime
import json
import re
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from upload import ROOT, Xray

PAGE = 100
FIELDS = ["key", "summary", "priority", "customfield_13867"]
QUERY = """query($p:String!,$path:String!,$s:Int!,$l:Int!,$f:[String]){
 getTests(projectId:$p, folder:{path:$path, includeDescendants:true}, limit:$l, start:$s){
  total results{ folder{path} jira(fields:$f) steps{ action data result } } } }"""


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


def sheet(wb, title, header, rows, widths):
    ws = wb.create_sheet(title)
    ws.append(header)
    for r in rows:
        ws.append(r)
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    for c in ws[1]:
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor="305496")
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    return ws


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder", nargs="?", default="/Gen2 - Embedded", help="Xray 폴더 경로 (기본: /Gen2 - Embedded)")
    ap.add_argument("-o", "--output", help="출력 xlsx 경로 (기본: exports/<폴더명>_<YYYYMMDD>.xlsx)")
    args = ap.parse_args()

    cfg = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
    pid = cfg["tc_project"]["id"]
    print(f"{args.folder} 조회 중...")
    tests = fetch(Xray(), pid, args.folder, cfg)
    tests.sort(key=lambda t: (t["folder"]["path"] if t.get("folder") else "", int(t["jira"]["key"].split("-")[1])))

    rows, spans = [], []
    for t in tests:
        j = t["jira"]
        steps = t.get("steps") or [{}]
        tags = re.findall(r"\[([^\]]*)\]", re.match(r"^(\[[^\]]*\]\s*)*", j.get("summary") or "").group(0))
        info = [opt(j.get(cfg["gen2_project_field"])), opt(j.get("customfield_13867")), opt(j.get("priority")),
                " / ".join(tags[1:3])]
        spans.append((len(rows) + 2, len(rows) + len(steps) + 1))
        for n, s in enumerate(steps):
            rows.append([j["key"] if n == 0 else "", j.get("summary") if n == 0 else "",
                         s.get("action") or "", s.get("data") or "", s.get("result") or ""] +
                        (info if n == 0 else [""] * len(info)))

    wb = Workbook()
    wb.remove(wb.active)
    ws = sheet(wb, "Tests", ["Key", "Summary", "Action", "Data", "Expected Result", "Gen2 Project", "System", "Priority",
                              "대분류/중분류"], rows, [11, 60, 60, 30, 60, 12, 11, 9, 45])
    for first, _ in spans:
        c = ws[f"A{first}"]
        c.hyperlink = f"https://{cfg['jira_site']}/browse/{c.value}"
        c.font = Font(color="0563C1", underline="single")
    for first, last in spans:
        if last > first:
            for col in "ABFGHI":
                ws.merge_cells(f"{col}{first}:{col}{last}")

    out = Path(args.output) if args.output else (
        ROOT / "exports" / f"{args.folder.strip('/').replace('/', '_')}_{datetime.date.today():%Y%m%d}.xlsx")
    out.parent.mkdir(parents=True, exist_ok=True)
    wb.save(out)
    print(f"완료: TC {len(tests)}건, {len(rows)}행 → {out}")


if __name__ == "__main__":
    main()
