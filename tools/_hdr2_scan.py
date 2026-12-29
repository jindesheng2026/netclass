import os, re, sqlite3, collections
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
RE = re.compile(r'页\s*20\d\d\s*[-–—~至]\s*20\d\d\s*学年[^\n]{0,45}?(?:学生版|解析版|教师版)[）)]?')
hit = collections.Counter(); rows = []; vols = set()
for q in c.execute("SELECT q.id, q.resource_id, q.stem, q.answer, q.analysis, r.subject FROM questions q JOIN resources r ON r.id=q.resource_id"):
    for fld in ("stem","answer","analysis"):
        v = q[fld] or ""
        n = len(RE.findall(v))
        if n:
            hit[fld] += n; rows.append((q["id"], q["resource_id"], fld, n, v)); vols.add(q["resource_id"])
print("字段数", len(rows), "题", len({r[0] for r in rows}), "卷", len(vols), "次数", dict(hit))
import json
json.dump([{"qid":r[0],"rid":r[1],"field":r[2],"n":r[3],"sample":RE.search(r[4]).group(0)} for r in rows[:300]], open(r"data\_hdr2_scan.json","w",encoding="utf-8"), ensure_ascii=False)
for r in rows[:6]:
    print("---", r[0], r[1], r[2], RE.search(r[4]).group(0)[:60])
