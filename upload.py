#!/usr/bin/env python3
"""drafts/<SRS키>.md (또는 개발 티켓 기반 drafts/<개발 티켓 키>.md) 초안을 G2T Xray Test로 업로드한다.

  python3 upload.py                      # dry: 검사 + 생성될 내용 출력 (쓰기 없음)
  python3 upload.py --create --limit 1   # 1건만 생성
  python3 upload.py --create             # 남은 건 모두 생성
  python3 upload.py drafts/AGSRS-685.md  # 특정 초안만
  python3 upload.py --review [--create]  # 검토용: '검토 대기' 초안을 SRS 링크 없이 올림
  python3 upload.py --sync [--create] drafts/AGSRS-679.md  # 이미 올린 TC(G2T 키 있음)의 스텝을 초안으로 교체

대상: 상태가 '승인'(--review면 '검토 대기')이고 G2T 칸이 빈 TC. 생성 후 초안에 G2T 키를 기록한다.
--review: [확인 필요]/[추론]/[첨부 필요]가 있어도 올리고, 모든 TC 제목 끝에 review_suffix('(AI TC 검토중)')를 붙인다.
          SRS·개발 티켓 링크는 걸지 않고(검토 통과 후 연결), 이미 연결된 TC가 있어도 막지 않는다.
설명(description)에는 AI 생성 표시(config ai_marker)와 'SRS 보강 요청' 표(TC 열이 있으면 그 TC만)를 넣는다. --sync는 설명을 바꾸지 못하므로 MCP로 갱신.
환경변수 XRAY_CLIENT_ID, XRAY_CLIENT_SECRET 필요 (dry도 중복 확인을 위해 인증한다).
"""
import argparse
import base64
import json
import mimetypes
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
XRAY = "https://xray.cloud.getxray.app/api/v2"
MARKERS = ("[확인 필요]", "[첨부 필요]")
STEP_HEADER = ["#", "Action", "Data", "Expected Result"]
REQUEST_COLS = ["규칙", "부족한 내용", "필요한 보강"]  # 'SRS 보강 요청' 표 → TC 설명(description). 선택 열 'TC'로 대상 TC 지정


# ---------- 초안 파싱 ----------
def split_row(line):
    cells = re.split(r"(?<!\\)\|", line.strip())[1:-1]
    return [c.strip().replace("\\|", "|") for c in cells]


def read_tables(lines):
    """연속된 표 줄을 묶어 [(시작 줄 번호, 헤더, 행 목록)]으로 반환."""
    tables, i = [], 0
    while i < len(lines):
        if lines[i].lstrip().startswith("|") and i + 1 < len(lines) and re.match(r"^\s*\|[\s:|-]+\|\s*$", lines[i + 1]):
            header, rows, j = split_row(lines[i]), [], i + 2
            while j < len(lines) and lines[j].lstrip().startswith("|"):
                rows.append((j, split_row(lines[j])))
                j += 1
            tables.append((i, header, rows))
            i = j
        else:
            i += 1
    return tables


def norm(title):
    return re.sub(r"\s+", " ", title or "").strip().lower()


def strip_tags(title):
    return re.sub(r"^(\[[^\]]*\]\s*)+", "", title).strip()


def parse_ref(value):
    m = re.match(r"^\s*([A-Z][A-Z0-9]+-\d+)(?:\s+(.*))?$", value or "")
    return (m.group(1), (m.group(2) or "").strip()) if m else (None, (value or "").strip())


def parse_draft(path):
    lines = path.read_text(encoding="utf-8").splitlines()
    sections, cur = {"_head": []}, "_head"
    for n, line in enumerate(lines):
        m = re.match(r"^##\s+(.*)$", line)
        if m:
            cur = m.group(1).strip()
            sections[cur] = []
        sections[cur].append(n)

    def section_tables(name):
        idx = sections[name]
        sub = [lines[k] for k in idx]
        return [(idx[s], h, [(idx[r], c) for r, c in rows]) for s, h, rows in read_tables(sub)]

    meta, meta_lines = {}, {}
    for _, header, rows in section_tables("_head"):
        if header[:2] == ["항목", "값"]:
            for ln, c in rows:
                meta[c[0]] = c[1] if len(c) > 1 else ""
                meta_lines[c[0]] = ln
    tcs = []
    for name in sections:
        if not re.match(r"^TC\s*\d+", name):
            continue
        tc = {"name": name, "fields": {}, "field_lines": {}, "steps": [], "text": "\n".join(lines[k] for k in sections[name])}
        for _, header, rows in section_tables(name):
            if header[:2] == ["항목", "값"]:
                for ln, c in rows:
                    tc["fields"][c[0]] = c[1] if len(c) > 1 else ""
                    tc["field_lines"][c[0]] = ln
            elif header == STEP_HEADER:
                for _, c in rows:
                    extra = len(c) > 4
                    c = (c + ["", "", "", ""])[:4]
                    tc["steps"].append({"no": c[0], "action": c[1], "data": c[2], "result": c[3], "extra_cells": extra})
        tcs.append(tc)
    requests = []
    if "SRS 보강 요청" in sections:
        for _, header, rows in section_tables("SRS 보강 요청"):
            for _, c in rows:
                row = dict(zip(header, c))
                if any(row.get(h) for h in REQUEST_COLS):
                    requests.append(row)
    return {"path": path, "lines": lines, "meta": meta, "meta_lines": meta_lines, "tcs": tcs, "requests": requests}


def request_description(draft, tc):
    """'SRS 보강 요청' 표 중 이 TC에 해당하는 행(TC 열이 비었거나 TC 번호 포함)을 Jira wiki 설명으로 만든다."""
    no = re.sub(r"\D", "", tc["name"])
    rows = [r for r in draft.get("requests", [])
            if not r.get("TC") or no in re.findall(r"\d+", r["TC"])]
    if not rows:
        return ""
    srs = draft["meta"].get("SRS") or draft["meta"].get("개발 티켓") or ""
    out = [f"h3. SRS 보강 요청 ({parse_ref(srs)[0] or srs})", "||" + "||".join(REQUEST_COLS) + "||"]
    out += ["|" + "|".join(wiki(r.get(h, "")).replace("|", "\\|") or " " for h in REQUEST_COLS) + "|" for r in rows]
    return "\n".join(out)


# ---------- 규칙 검사 ----------
def wiki(text):
    """초안 셀 → Jira wiki: `명령어` → {{명령어}}, <br> → 줄바꿈."""
    text = re.sub(r"\s*<br\s*/?>\s*", "\n", text or "")
    return re.sub(r"`([^`]+)`", lambda m: "{{" + m.group(1).replace("{", "\\{").replace("}", "\\}") + "}}", text)


def step_text(text):
    """초안 스텝 셀 → Xray 스텝: 끝의 `: `명령어``는 설명 아래 {noformat} 블록(복사해 바로 실행), 나머지 백틱은 일반 텍스트."""
    text = re.sub(r"\s*<br\s*/?>\s*", "\n", text or "")
    m = re.search(r":\s*`([^`]+)`\s*$", text)
    cmd = m.group(1) if m else None
    if m:
        text = text[:m.start()].rstrip()
    text = re.sub(r"`([^`]+)`", r"\1", text)
    return f"{text}\n\n{{noformat}}{cmd}{{noformat}}" if cmd else text


def attachments_of(draft, srs_key, step, errors):
    files = re.findall(r"`([^`]+)`", step["data"])
    out = []
    for f in files:
        p = ROOT / "drafts" / "attachments" / (srs_key or draft["path"].stem) / f
        if not p.is_file():
            errors.append(f"스텝 {step['no']}: 첨부 파일 없음 {p.relative_to(ROOT)}")
            continue
        out.append({"filename": f, "mimeType": mimetypes.guess_type(f)[0] or "text/plain",
                    "data": base64.b64encode(p.read_bytes()).decode()})
    return out


def check_dev(meta, title, cat, cfg, errors):
    """개발 티켓 기반 임시 TC (SKILL.md 10번): [AC GEN2][<티켓 키>][NEW] Summary, Level1 Category 비움."""
    dev_key, _ = parse_ref(meta.get("개발 티켓"))
    if not dev_key:
        errors.append(f"개발 티켓 키 형식 오류: {meta.get('개발 티켓')!r} (10. 개발 티켓)")
    elif dev_key.startswith(cfg["srs_project"]["key"] + "-"):
        errors.append(f"{dev_key}는 SRS → 'SRS' 항목으로 작성 (10. 개발 티켓)")
    m = re.match(r"^(\[[^\]]+\])\[([^\]]+)\]\[([^\]]+)\]\s+(\S.*)$", title)
    if not m:
        errors.append(f"제목 형식 오류: {title!r} → {cfg['title_prefix']}[<개발 티켓 키>][NEW] Summary (10. 개발 티켓)")
    else:
        if m.group(1) != cfg["title_prefix"]:
            errors.append(f"제목 접두 {m.group(1)!r} ≠ {cfg['title_prefix']!r}")
        if dev_key and m.group(2) != dev_key:
            errors.append(f"제목 티켓 키 {m.group(2)!r} ≠ 개발 티켓 {dev_key!r}")
        if m.group(3) != "NEW":
            errors.append(f"제목 세 번째 태그 {m.group(3)!r} ≠ 'NEW'")
    if cat:
        errors.append(f"개발 티켓 TC는 Level1 Category를 비움 (현재 {cat!r}, 10. 개발 티켓)")
    return dev_key


def build(draft, tc, cfg, review=False):
    """TC 1건의 업로드 payload를 만들고 규칙 위반을 errors로 반환."""
    errors, meta, f = [], draft["meta"], tc["fields"]
    if "개발 티켓" in meta:
        dev_key = check_dev(meta, f.get("제목", ""), f.get("Level1 Category", ""), cfg, errors)
        return build_common(draft, tc, cfg, errors, None, dev_key, cfg["xray_folder"], review)
    srs_key, srs_title = parse_ref(meta.get("SRS"))
    _, epic_title = parse_ref(meta.get("Epic"))
    _, feat_title = parse_ref(meta.get("Feature"))
    feature, epic = strip_tags(feat_title), strip_tags(epic_title)
    exempt = feature in cfg["srs_exempt_features"] or epic in cfg["srs_exempt_epics"]

    if not exempt:
        if not (srs_key and srs_key.startswith(cfg["srs_project"]["key"] + "-")):
            errors.append(f"SRS 키 형식 오류: {meta.get('SRS')!r} (4. SRS 연결)")
        if not epic or not feature:
            errors.append("상위 Epic/Feature 없음 → SRS 보강 요청 (4. SRS 연결)")

    title = f.get("제목", "")
    m = re.match(r"^(\[[^\]]+\])\[([^\]]+)\]\[([^\]]+)\]\s+(\S.*)$", title)
    if not m:
        errors.append(f"제목 형식 오류: {title!r} (2. 제목)")
    else:
        if m.group(1) != cfg["title_prefix"]:
            errors.append(f"제목 접두 {m.group(1)!r} ≠ {cfg['title_prefix']!r}")
        if feature and m.group(2) != cfg["feature_alias"].get(feature, feature):
            errors.append(f"제목 대분류 {m.group(2)!r} ≠ Feature {cfg['feature_alias'].get(feature, feature)!r}")
        if epic and m.group(3) != epic:
            errors.append(f"제목 중분류 {m.group(3)!r} ≠ Epic {epic!r}")

    cat = f.get("Level1 Category", "")
    expected_cat = feature or (strip_tags(m.group(2)) if m else "")
    if exempt and m:
        expected_cat = next((k for k, v in cfg["feature_alias"].items() if v == m.group(2)), m.group(2))
    if cat != expected_cat:
        errors.append(f"Level1 Category {cat!r} ≠ Feature {expected_cat!r} (3. Jira 필드)")
    if cat == "Intergration":
        errors.append("Intergration은 자동 생성에서 사용하지 않음 (3. Jira 필드)")
    elif cat not in cfg["level1"]:
        errors.append(f"Level1 Category {cat!r}가 config.json level1에 없음 → 보강 요청")
    folder = cfg["xray_folder"]
    if m:
        top = next((k for k, v in cfg["feature_alias"].items() if v == m.group(2)), m.group(2))
        folder += f"/{top} (AI)/{m.group(3).replace('/', ' & ')} (AI)"
    return build_common(draft, tc, cfg, errors, None if exempt else srs_key, None, folder, review)


def build_common(draft, tc, cfg, errors, srs_key, dev_key, folder, review=False):
    """규칙 공통 검사(Gen2 Project·스텝) + payload. srs_key/dev_key 중 하나로 링크한다 (둘 다 없으면 SRS 연결 예외)."""
    f, title, cat = tc["fields"], tc["fields"].get("제목", ""), tc["fields"].get("Level1 Category", "")
    if review:
        title += cfg["review_suffix"]
    else:
        for m in MARKERS:
            if m in tc["text"]:
                errors.append(f"{m} 표시가 남아 있음")
    gp = f.get("Gen2 Project") or cfg["defaults"]["gen2_project"]
    if gp not in cfg["gen2_project"]:
        errors.append(f"Gen2 Project {gp!r} 값 오류 ({'/'.join(cfg['gen2_project'])})")
    pr = f.get("Priority", "")
    if pr not in cfg["priority"]:
        errors.append(f"Priority {pr!r} 값 오류 ({'/'.join(cfg['priority'])}, 3. Jira 필드)")
    elif not f.get("Priority 근거"):
        errors.append("Priority 근거 비어 있음 (3. Jira 필드)")

    if not tc["steps"]:
        errors.append("스텝 표 없음 (6. 스텝)")
    steps = []
    for s in tc["steps"]:
        if not s["action"]:
            errors.append(f"스텝 {s['no']}: Action 비어 있음 (6. 스텝)")
        if s.get("extra_cells"):
            errors.append(f"스텝 {s['no']}: 칸이 4개보다 많음 — 셀 안 `|`를 `\\|`로 이스케이프 (정규식 `(a|b)` 포함, 6. 스텝)")
        step = {"action": step_text(s["action"]), "data": step_text(s["data"]), "result": step_text(s["result"])}
        att = attachments_of(draft, srs_key or dev_key, s, errors)
        if att:
            step["attachments"] = att
        steps.append(step)

    fields = dict(cfg["fixed_fields"])
    fields.update({
        "summary": title,
        "project": {"key": cfg["tc_project"]["key"]},
        cfg["gen2_project_field"]: {"id": cfg["gen2_project"].get(gp, "")},
    })
    if pr in cfg["priority"]:
        fields["priority"] = {"name": pr}
    if cat:
        fields[cfg["level1_field"]] = {"id": cfg["level1"].get(cat, "")}
    req = request_description(draft, tc)
    src = parse_ref(draft["meta"].get("SRS") or draft["meta"].get("개발 티켓") or "")[0]
    marker = f"*{cfg['ai_marker']}* (embedded-tc-xray, 출처 {src or '-'}, 초안 drafts/{os.path.basename(draft['path'])})"
    fields["description"] = marker + ("\n\n" + req if req else "")
    link = None
    if srs_key:
        link = {"key": srs_key, **cfg["srs_link_type"]}
    elif dev_key:
        link = {"key": dev_key, **cfg["dev_link_type"]}
        fields["labels"] = fields.get("labels", []) + [cfg["srs_pending_label"]]
    if review:
        link = None
    jira = {"fields": fields}
    if link:
        jira["update"] = {"issuelinks": [{"add": {"type": {"name": link["name"]}, "outwardIssue": {"key": link["key"]}}}]}
    return {"srs": srs_key, "dev": dev_key, "link": link, "title": title, "jira": jira, "steps": steps, "folder": folder,
            "summary": {"Level1": cat or "(비움)", "Gen2 Project": gp, "Priority": pr or "(없음)", "Labels": ",".join(fields.get("labels", [])),
                        "설명": f"AI 표시 + 보강 요청 {req.count(chr(10)) - 1}건" if req else "AI 표시"}}, errors


# ---------- Xray ----------
class Xray:
    def __init__(self):
        cid, sec = os.environ.get("XRAY_CLIENT_ID"), os.environ.get("XRAY_CLIENT_SECRET")
        if not cid or not sec:
            sys.exit("XRAY_CLIENT_ID / XRAY_CLIENT_SECRET 환경변수가 없습니다.")
        self.token = self._post("/authenticate", {"client_id": cid, "client_secret": sec})

    def _post(self, path, body, token=None):
        headers = {"Content-Type": "application/json"}
        if token:
            headers["Authorization"] = "Bearer " + token
        req = urllib.request.Request(XRAY + path, json.dumps(body).encode(), headers)
        try:
            return json.loads(urllib.request.urlopen(req, timeout=60).read())
        except urllib.error.HTTPError as e:
            sys.exit(f"Xray {path} HTTP {e.code}: {e.read().decode()[:500]}")

    def gql(self, query, variables=None):
        r = self._post("/graphql", {"query": query, "variables": variables or {}}, self.token)
        if r.get("errors"):
            raise RuntimeError(json.dumps(r["errors"], ensure_ascii=False)[:800])
        return r["data"]

    def tests(self, jql, fields=("key", "summary")):
        out, start = [], 0
        q = "query($j:String!,$s:Int!,$f:[String]){getTests(jql:$j,limit:100,start:$s){total results{jira(fields:$f)}}}"
        while True:
            d = self.gql(q, {"j": jql, "s": start, "f": list(fields)})["getTests"]
            out += [r["jira"] for r in d["results"]]
            start += 100
            if start >= d["total"]:
                return out

    def folder_exists(self, project_id, path):
        parent = path.rsplit("/", 1)[0] or "/"
        try:
            d = self.gql("query($p:String!,$path:String!){getFolder(projectId:$p,path:$path){folders}}",
                         {"p": project_id, "path": parent})
        except RuntimeError as e:
            if "doesn't exist" in str(e):  # 상위 폴더도 없으면 하위도 없음
                return False
            raise
        return path in [f["path"] for f in (d["getFolder"] or {}).get("folders") or []]

    def create_folder(self, project_id, path):
        self.gql("mutation($p:String!,$path:String!){createFolder(projectId:$p,path:$path){folder{path} warnings}}",
                 {"p": project_id, "path": path})

    def create_test(self, payload, folder):
        q = ("mutation($s:[CreateStepInput],$f:String,$j:JSON!){createTest(testType:{name:\"Manual\"},"
             "steps:$s,folderPath:$f,jira:$j){test{issueId jira(fields:[\"key\"])} warnings}}")
        d = self.gql(q, {"s": payload["steps"], "f": folder, "j": payload["jira"]})["createTest"]
        return d["test"]["jira"]["key"], d.get("warnings") or []

    def replace_steps(self, issue_id, steps):
        self.gql("mutation($i:String!){removeAllTestSteps(issueId:$i)}", {"i": issue_id})
        for st in steps:
            self.gql("mutation($i:String!,$s:CreateStepInput!){addTestStep(issueId:$i,step:$s){id}}", {"i": issue_id, "s": st})


def sync(paths, cfg, apply):
    """G2T 키가 있는 TC의 스텝을 초안 내용으로 교체한다. 상태 '검토 중' 초안은 검토용 제목(review_suffix, 이전 접미사 포함)으로 비교한다."""
    x, n = Xray(), 0
    for p in paths:
        d = parse_draft(p)
        review = d["meta"].get("상태", "") in ("검토 대기", "검토 중")
        for tc in d["tcs"]:
            key = tc["fields"].get("G2T")
            if not key:
                continue
            payload, _ = build(d, tc, cfg, review)
            r = x.gql('query($j:String!){getTests(jql:$j,limit:1){results{issueId steps{id} jira(fields:["summary"])}}}',
                      {"j": f"key = {key}"})["getTests"]["results"]
            if not r:
                print(f"✗ {key} 없음")
                continue
            t = r[0]
            ok = {payload["title"]}
            if review:  # 검토 중인 TC는 마커가 없어져도 접미사(현재·이전)가 붙은 제목을 인정
                base = payload["title"].removesuffix(cfg["review_suffix"])
                ok |= {base + sfx for sfx in [cfg["review_suffix"], *cfg.get("review_suffix_legacy", [])]}
            note = "" if t["jira"]["summary"] in ok else f" | ⚠ 제목 다름 → MCP로 '{payload['title']}' 변경 필요"
            if payload["jira"]["fields"].get("description"):
                note += " | 설명(AI 표시·보강 요청)은 MCP editJiraIssue로 갱신"
            print(f"{'✓' if apply else '•'} {key}: 스텝 {len(t['steps'])} → {len(payload['steps'])}{note}")
            if apply:
                x.replace_steps(t["issueId"], payload["steps"])
            n += 1
    print(f"\n{'교체' if apply else 'DRY 교체 대상'} {n}건")


# ---------- 초안 갱신 ----------
def set_cell(draft, line_no, value):
    cells = split_row(draft["lines"][line_no])
    cells[1] = value
    draft["lines"][line_no] = "| " + " | ".join(c.replace("|", "\\|") for c in cells) + " |"
    draft["path"].write_text("\n".join(draft["lines"]) + "\n", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("drafts", nargs="*", help="초안 파일 (기본: drafts/*.md, _로 시작하는 파일 제외)")
    ap.add_argument("--create", action="store_true", help="실제 생성 (없으면 dry)")
    ap.add_argument("--limit", type=int, default=0, help="생성 최대 건수 (0 = 제한 없음)")
    ap.add_argument("--review", action="store_true", help="검토용 업로드 ('검토 대기' 초안, 링크 없음, 제목에 (AI TC 검토중))")
    ap.add_argument("--sync", action="store_true", help="이미 올린 TC의 스텝을 초안으로 교체 (--create로 실행)")
    args = ap.parse_args()
    want = "검토 대기" if args.review else "승인"

    cfg = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
    paths = [Path(p) for p in args.drafts] or sorted(p for p in (ROOT / "drafts").glob("*.md") if not p.name.startswith("_"))
    pid = cfg["tc_project"]["id"]
    if args.sync:
        return sync(paths, cfg, args.create)

    queue, blocked = [], 0
    for p in paths:
        d = parse_draft(p)
        status = d["meta"].get("상태", "")
        for tc in d["tcs"]:
            if tc["fields"].get("G2T"):
                continue
            label = f"{p.name} / {tc['name']}"
            if status != want:
                print(f"- 건너뜀 {label}: 상태 '{status}' ('{want}'만 업로드)")
                continue
            payload, errors = build(d, tc, cfg, args.review)
            if errors:
                blocked += 1
                print(f"✗ 차단 {label}: {payload['title']}")
                for e in errors:
                    print(f"    - {e}")
                continue
            queue.append((d, tc, payload, label))

    if not queue:
        print(f"\n업로드 대상 없음 (차단 {blocked}건).")
        return 1 if blocked else 0

    x = Xray()
    existing = {norm(t["summary"]): t["key"] for t in x.tests(f"project = {cfg['tc_project']['key']} AND cf[13867] = {cfg['fixed_fields']['customfield_13867']['id']}")}
    ready = []
    for d, tc, payload, label in queue:
        own = {t.get("fields", {}).get("G2T") for t in d["tcs"]}
        dup = []
        if norm(payload["title"]) in existing:
            dup.append(f"같은 제목 TC 있음: {existing[norm(payload['title'])]}")
        if payload["srs"]:
            linked = [t["key"] for t in x.tests(f'project = {cfg["tc_project"]["key"]} AND issue in linkedIssues("{payload["srs"]}", "{cfg["srs_link_type"]["inward"]}")')]
            linked = [k for k in linked if k not in own]
            if linked and args.review:
                print(f"  ℹ {label}: {payload['srs']}에 이미 연결된 TC {', '.join(linked)} (검토용이라 링크 없이 진행)")
            elif linked:
                dup.append(f"{payload['srs']}에 이미 연결된 TC: {', '.join(linked)} (5. 중복 방지)")
        if dup:
            blocked += 1
            print(f"✗ 중복 {label}: {payload['title']}")
            for e in dup:
                print(f"    - {e}")
            continue
        ready.append((d, tc, payload, label))

    if args.limit:
        ready = ready[: args.limit]
    missing = []  # 없는 폴더 (상위부터)
    for path in dict.fromkeys(p["folder"] for _, _, p, _ in ready):
        parts = path.split("/")
        for i in range(2, len(parts) + 1):
            sub = "/".join(parts[:i])
            if sub not in missing and not x.folder_exists(pid, sub):
                missing.append(sub)
        print(f"\n폴더 {path}: {'없음 → 생성 예정' if path in missing else '있음'}")
    print(f"{'생성' if args.create else 'DRY'} 대상 {len(ready)}건 (차단 {blocked}건)\n")
    for d, tc, payload, label in ready:
        print(f"• {label}: {payload['title']}")
        ref = f"개발 티켓 {payload['dev']} ({(payload['link'] or {}).get('name', '링크 없음')})" if payload["dev"] else f"SRS {payload['srs'] or '연결 예외'}"
        ref += " | 링크 안 함 (검토 통과 후)" if args.review else ""
        print(f"    {ref} | " + " | ".join(f"{k} {v}" for k, v in payload["summary"].items())
              + f" | 스텝 {len(payload['steps'])}")
        if not args.create:
            for i, s in enumerate(payload["steps"], 1):
                att = f" [첨부 {', '.join(a['filename'] for a in s.get('attachments', []))}]" if s.get("attachments") else ""
                print(f"      {i}. {s['action']!r} / {s['data']!r}{att} / {s['result']!r}")

    if not args.create:
        print("\nDRY 완료. 생성하려면 --create --limit 1")
        return 0

    for path in missing:
        x.create_folder(pid, path)
        print(f"폴더 생성: {path}")
    failed = 0
    for d, tc, payload, label in ready:
        dropped = []
        try:
            while True:
                try:
                    key, warnings = x.create_test(payload, payload["folder"])
                    break
                except RuntimeError as e:
                    f = next((k for k in ("reporter", "description") if k in str(e).lower()
                              and k in payload["jira"]["fields"]), None)
                    if not f:
                        raise
                    print(f"  ⚠ {f} 지정 거부 → {f} 없이 재시도: {e}")
                    payload["jira"]["fields"].pop(f)
                    dropped.append(f)
        except RuntimeError as e:
            failed += 1
            print(f"✗ 생성 실패 {label}: {e}")
            continue
        if "G2T" in tc["field_lines"]:
            set_cell(d, tc["field_lines"]["G2T"], key)
        tc["fields"]["G2T"] = key
        note = ""
        if payload["link"]:
            lk = payload["link"]
            ok = x.tests(f'key = {key} AND issue in linkedIssues("{lk["key"]}", "{lk["inward"]}")')
            note = " | 링크 OK" if ok else f" | ⚠ {lk['key']} {lk['name']} 링크 없음 → MCP로 연결 필요"
        rep = cfg["fixed_fields"].get("reporter", {}).get("accountId")
        if rep and not x.tests(f"key = {key} AND reporter = {rep}"):
            note += f" | ⚠ 보고자가 {cfg['reporter_name']}이 아님 → MCP로 변경 필요"
        if "description" in dropped:
            note += " | ⚠ 설명(AI 표시·보강 요청) 미반영 → MCP editJiraIssue로 추가 필요"
        print(f"✓ {key} {payload['title']}{note}" + (f" | warnings {warnings}" if warnings else ""))
        if all(t["fields"].get("G2T") for t in d["tcs"]) and "상태" in d["meta_lines"]:
            set_cell(d, d["meta_lines"]["상태"], "검토 중" if args.review else "업로드 완료")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
