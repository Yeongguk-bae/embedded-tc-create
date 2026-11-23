#!/usr/bin/env python3
"""G2T Xray Test Repository 폴더(하위 폴더 포함)의 TC를 Excel(xlsx) 1개 파일로 export한다.

  python3 export.py                                   # /Gen2 - Embedded → exports/Gen2 - Embedded_<날짜>.xlsx
  python3 export.py "/Gen2 - Embedded(AI Generated)"  # 다른 폴더
  python3 export.py -o out.xlsx                       # 출력 파일 지정

시트: Tests(TC 1건 = 1행), Steps(스텝 1개 = 1행). 읽기 전용 (Jira/Xray에 쓰지 않음).
환경변수 XRAY_CLIENT_ID, XRAY_CLIENT_SECRET 필요. 의존성: openpyxl.
"""
import argparse
import datetime
import json
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from upload import ROOT, Xray

PAGE = 100
FIELDS = ["key", "summary", "status", "labels", "priority", "assignee", "reporter", "created", "updated",
          "description", "issuelinks"]
QUERY = """query($p:String!,$path:String!,$s:Int!,$l:Int!,$f:[String]){
 getTests(projectId:$p, folder:{path:$path, includeDescendants:true}, limit:$l, start:$s){
  total results{ testType{name} folder{path} jira(fields:$f)
   steps{ action data result attachments{filename} }
   preconditions(limit:20){ results{ jira(fields:["key"]) } } } } }"""


def opt(v):
    if isinstance(v, dict):
        return v.get("value") or v.get("name") or v.get("displayName") or ""
    if isinstance(v, list):
        return ", ".join(opt(x) for x in v)
    return "" if v is None else str(v)


def links(issuelinks):
    out = []
    for l in issuelinks or []:
        t = l["type"]
        if "outwardIssue" in l:
            out.append(f'{t["outward"]} {l["outwardIssue"]["key"]}')
        elif "inwardIssue" in l:
            out.append(f'{t["inward"]} {l["inwardIssue"]["key"]}')
    return "\n".join(out)


def fetch(x, project_id, path, cfg):
    fields = FIELDS + [cfg["level1_field"], cfg["gen2_project_field"], cfg["device_required_field"],
                       *[k for k in cfg["fixed_fields"] if k.startswith("customfield_")]]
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

    rows, steps = [], []
    for t in tests:
        j = t["jira"]
        folder = t["folder"]["path"] if t.get("folder") else ""
        pre = ", ".join(p["jira"]["key"] for p in (t.get("preconditions") or {}).get("results") or [])
        rows.append([j["key"], j.get("summary"), folder, opt(t.get("testType")), opt(j.get("status")),
                     opt(j.get(cfg["level1_field"])), opt(j.get(cfg["gen2_project_field"])),
                     opt(j.get(cfg["device_required_field"])), opt(j.get("customfield_13867")),
                     opt(j.get("customfield_14101")), ", ".join(j.get("labels") or []), opt(j.get("priority")),
                     links(j.get("issuelinks")), pre, len(t.get("steps") or []), opt(j.get("assignee")),
                     opt(j.get("reporter")), (j.get("created") or "")[:10], (j.get("updated") or "")[:10],
                     j.get("description") or ""])
        for n, s in enumerate(t.get("steps") or [], 1):
            att = ", ".join(a["filename"] for a in s.get("attachments") or [])
            steps.append([j["key"], j.get("summary"), folder, n, s.get("action") or "", s.get("data") or "",
                          s.get("result") or "", att])

    wb = Workbook()
    wb.remove(wb.active)
    sheet(wb, "Tests",
          ["Key", "Summary", "Folder", "Test Type", "Status", "Level1 Category", "Gen2 Project", "Device Required",
           "System", "TC Owner", "Labels", "Priority", "Links", "Preconditions", "Steps", "Assignee", "Reporter",
           "Created", "Updated", "Description"],
          rows, [11, 60, 45, 10, 12, 22, 12, 10, 11, 11, 14, 9, 24, 14, 7, 14, 14, 11, 11, 50])
    sheet(wb, "Steps", ["Key", "Summary", "Folder", "#", "Action", "Data", "Expected Result", "Attachments"],
          steps, [11, 45, 35, 5, 60, 25, 60, 20])

    out = Path(args.output) if args.output else (
        ROOT / "exports" / f"{args.folder.strip('/').replace('/', '_')}_{datetime.date.today():%Y%m%d}.xlsx")
    out.parent.mkdir(parents=True, exist_ok=True)
    wb.save(out)
    print(f"완료: TC {len(rows)}건, 스텝 {len(steps)}개 → {out}")


if __name__ == "__main__":
    main()
