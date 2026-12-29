# -*- coding: utf-8 -*-
"""审计：用 catalog.infer 的新逻辑（stage_guess）对全库重判，与库里 stage/grade 比差异（只读）"""
import os, re, sys, json, sqlite3, collections
os.chdir(r"E:\jin\netclass")
sys.path.insert(0, r"E:\jin\netclass")
import stage_guess
from catalog import infer

c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
diff_stage = collections.Counter()
rows_s, rows_g = [], []
tot = 0
for r in c.execute("SELECT id, name, path, stage, grade FROM resources"):
    tot += 1
    parts = [p for p in re.split(r"[\\/]", r["path"] or "") if p]
    stage, grade = infer(parts, r["name"] or "")[:2]
    if stage and stage != (r["stage"] or ""):
        key = "%s -> %s" % (r["stage"] or "空", stage)
        diff_stage[key] += 1
        if len(rows_s) < 5000:
            rows_s.append({"rid": r["id"], "name": r["name"], "old_stage": r["stage"], "old_grade": r["grade"],
                           "new_stage": stage, "new_grade": grade, "why": stage_guess.judge(r["name"] or "", parts)["why"],
                           "path": r["path"]})
    if grade and grade != (r["grade"] or ""):
        if len(rows_g) < 3000:
            rows_g.append({"rid": r["id"], "name": r["name"], "old_stage": r["stage"], "old_grade": r["grade"],
                           "new_stage": stage, "new_grade": grade})

print("总卷", tot)
print("\n== stage 会变 %d 卷 ==" % len(rows_s))
for k, v in diff_stage.most_common(20):
    print("  %-24s %d" % (k, v))
print("\n== grade 会变 %d 卷（前 8 条）==" % len(rows_g))
for x in rows_g[:8]:
    print("  #%-6d %-44s 库=%s/%s 新=%s/%s" % (x["rid"], (x["name"] or "")[:42], x["old_stage"], x["old_grade"], x["new_stage"], x["new_grade"]))
json.dump({"stage": rows_s, "grade": rows_g}, open(r"data\_stage_audit.json", "w", encoding="utf-8"), ensure_ascii=False)
print("-> data\\_stage_audit.json")

print("\n== 全部 stage 会变的卷 ==")
for x in rows_s:
    print("  #%-6d 库=%s/%s 新=%s/%s (%s) | %s" % (x["rid"], x["old_stage"], x["old_grade"], x["new_stage"], x["new_grade"], x["why"], (x["name"] or "")[:50]))
