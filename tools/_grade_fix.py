# -*- coding: utf-8 -*-
"""年级回填：只改「库里值 = 旧 infer 结果」且「新旧 infer 不同」的卷
用法：python _grade_fix.py [--write]
"""
import os, re, sys, json, datetime, importlib.util, sqlite3, collections
os.chdir(r"E:\jin\netclass")
sys.path.insert(0, r"E:\jin\netclass")
WRITE = "--write" in sys.argv

import catalog as newcat

def load_old():
    spec = importlib.util.spec_from_file_location("oldcat", r"data\backup\catalog_before_gradefix_20261208.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m
oldcat = load_old()

def parts_of(path):
    p = re.sub(r"^[A-Za-z]:", "", path or "")
    return [x for x in re.split(r"[\\/]", p) if x]

c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
rows = c.execute("SELECT id, name, path, stage, grade, subject, question_count FROM resources").fetchall()
print("总卷", len(rows))
changes, skipped = [], collections.Counter()
for r in rows:
    parts = parts_of(r["path"])
    name = r["name"] or os.path.basename(r["path"] or "")
    try:
        o = oldcat.infer(parts, name)
        n = newcat.infer(parts, name)
    except Exception as e:
        skipped["推断异常"] += 1; continue
    og, ng = o[1], n[1]
    os_, ns = o[0], n[0]
    if og == ng and os_ == ns:
        skipped["无变化"] += 1; continue
    cur = (r["grade"] or "").strip()
    if cur != og:
        skipped["库值与旧推断本就不符"] += 1; continue
    changes.append({"rid": r["id"], "name": name, "path": r["path"],
                    "old_stage": r["stage"], "old_grade": cur,
                    "new_stage": ns, "new_grade": ng, "q": r["question_count"]})
print("拟改", len(changes), "卷", dict(skipped))
cc = collections.Counter((x["old_grade"], x["new_grade"]) for x in changes)
for k, n in cc.most_common(12):
    print("  %s → %s : %d 卷" % (k[0], k[1], n))
tot_q = sum(x["q"] or 0 for x in changes)
print("涉及题数", tot_q)
json.dump(changes, open(r"data\_grade_fix.json", "w", encoding="utf-8"), ensure_ascii=False)
for x in changes[:8]:
    print("\n[%s] %s→%s | %s" % (x["rid"], x["old_grade"], x["new_grade"], x["name"][:50]))
if WRITE and changes:
    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    json.dump(changes, open(r"data\backup\年级回填_%s.json" % ts, "w", encoding="utf-8"), ensure_ascii=False)
    with c:
        for x in changes:
            c.execute("UPDATE resources SET stage=?, grade=? WHERE id=?", (x["new_stage"], x["new_grade"], x["rid"]))
    print("写库", len(changes), "备份 年级回填_%s.json" % ts)
